import uuid
import jwt
import os
from datetime import datetime, timedelta
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Optional

from models import User, BankIDInitResponse, BankIDVerifyRequest, BankIDVerifyResponse, RemovalStatus
from sites import SITES, SITES_BY_ID
from email_sender import send_removal_request, generate_gdpr_email
import database as db

app = FastAPI(title="Spårlös API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

JWT_SECRET = os.getenv("JWT_SECRET", "sparlös-dev-secret-change-in-prod")
JWT_ALGORITHM = "HS256"
security = HTTPBearer()

# ── Init DB on startup ──────────────────────────────────────────────────────
@app.on_event("startup")
def startup():
    db.init_db()


# ── Auth helpers ─────────────────────────────────────────────────────────────
def create_token(user_id: str) -> str:
    payload = {
        "sub": user_id,
        "exp": datetime.utcnow() + timedelta(days=30),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    try:
        payload = jwt.decode(credentials.credentials, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user = db.get_user(payload["sub"])
        if not user:
            raise HTTPException(status_code=401, detail="Användaren hittades inte")
        return user
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token har gått ut")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Ogiltig token")


# ── BankID (mock) ─────────────────────────────────────────────────────────────
@app.post("/auth/bankid/init", response_model=BankIDInitResponse)
def bankid_init():
    """
    Initiate BankID authentication.
    In production: call ZignSec/BankID API to get real QR code.
    Returns session_id and QR data for the client to display.
    """
    session_id = str(uuid.uuid4())
    return BankIDInitResponse(
        session_id=session_id,
        qr_data=f"bankid:///?autostarttoken={session_id}&redirect=null",
        auto_start_token=session_id,
    )


class BankIDPollRequest(BaseModel):
    session_id: str
    # In production these come from BankID's collect response
    mock_name: Optional[str] = "Anna Andersson"
    mock_personnummer: Optional[str] = "198501012345"


@app.post("/auth/bankid/verify", response_model=BankIDVerifyResponse)
def bankid_verify(req: BankIDPollRequest):
    """
    Verify BankID completion and return JWT.
    In production: poll BankID collect endpoint until status=complete.
    """
    user_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, req.mock_personnummer or req.session_id))
    name = req.mock_name or "Okänd"
    personnummer = req.mock_personnummer or "000000000000"

    db.upsert_user(user_id, name, personnummer)
    token = create_token(user_id)

    user = User(
        id=user_id,
        name=name,
        personnummer=personnummer,
        created_at=datetime.utcnow(),
    )
    return BankIDVerifyResponse(access_token=token, user=user)


# ── User ──────────────────────────────────────────────────────────────────────
@app.get("/user/profile")
def get_profile(current_user: dict = Depends(get_current_user)):
    return current_user


# ── Scanning ──────────────────────────────────────────────────────────────────
@app.get("/scan/results")
def scan_results(current_user: dict = Depends(get_current_user)):
    """
    Scan all sites for user's personal data.
    In production: use Playwright to check each site.
    Returns mock data for now.
    """
    import random
    results = []
    for site in SITES:
        found = random.choice([True, True, False])  # 2/3 chance of finding data
        results.append({
            "site": site.dict(),
            "found": found,
            "data_found": ["name", "address", "phone"] if found else [],
        })
    return {"results": results, "scanned_at": datetime.utcnow().isoformat()}


# ── Removal ───────────────────────────────────────────────────────────────────
@app.post("/removal/start")
def start_removal(
    dry_run: bool = False,
    current_user: dict = Depends(get_current_user)
):
    """
    Trigger GDPR removal requests to all sites.
    dry_run=true will generate emails but not send them.
    """
    user = User(
        id=current_user["id"],
        name=current_user["name"],
        personnummer=current_user["personnummer"],
        email=current_user.get("email"),
    )

    site_ids = [s.id for s in SITES]
    db.get_or_create_removal_requests(user.id, site_ids)

    results = []
    for site in SITES:
        result = send_removal_request(site, user, dry_run=dry_run)
        status = "in_progress" if result["success"] else "failed"
        db.update_removal_status(user.id, site.id, status, result.get("error"))
        results.append({
            "site_id": site.id,
            "site_name": site.name,
            "success": result["success"],
            "dry_run": dry_run,
            "error": result.get("error"),
        })

    successful = sum(1 for r in results if r["success"])
    return {
        "started": True,
        "total_sites": len(results),
        "successful": successful,
        "failed": len(results) - successful,
        "results": results,
    }


@app.get("/removal/status")
def removal_status(current_user: dict = Depends(get_current_user)):
    """Get removal status per site for the current user."""
    from datetime import timezone
    statuses = db.get_removal_statuses(current_user["id"])

    enriched = []
    for s in statuses:
        site = SITES_BY_ID.get(s["site_id"])
        if not site:
            continue

        estimated = None
        if s.get("sent_at") and s["status"] == "in_progress":
            sent = datetime.fromisoformat(s["sent_at"])
            estimated = (sent + timedelta(days=site.days_until_done)).isoformat()

        enriched.append({
            "site": site.dict(),
            "status": s["status"],
            "sent_at": s.get("sent_at"),
            "completed_at": s.get("completed_at"),
            "estimated_completion": estimated,
            "notes": s.get("notes"),
        })

    return {"statuses": enriched, "user_id": current_user["id"]}


# ── Preview email (dev helper) ─────────────────────────────────────────────────
@app.get("/dev/email-preview/{site_id}")
def preview_email(site_id: str, current_user: dict = Depends(get_current_user)):
    """Preview the GDPR email that would be sent to a specific site."""
    site = SITES_BY_ID.get(site_id)
    if not site:
        raise HTTPException(status_code=404, detail="Sajten hittades inte")

    user = User(
        id=current_user["id"],
        name=current_user["name"],
        personnummer=current_user["personnummer"],
    )
    return {
        "to": site.removal_email,
        "subject": f"GDPR Begäran om radering - Artikel 17 - {user.name}",
        "body": generate_gdpr_email(site, user),
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
