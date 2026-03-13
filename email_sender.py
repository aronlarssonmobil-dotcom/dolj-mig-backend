import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import date
from models import Site, User


SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASS = os.getenv("SMTP_PASS", "")
FROM_EMAIL = os.getenv("FROM_EMAIL", SMTP_USER)


def generate_gdpr_email(site: Site, user: User) -> str:
    """Generate a proper GDPR Article 17 removal request email in Swedish."""
    today = date.today().strftime("%Y-%m-%d")

    return f"""Till {site.name},
Datum: {today}

BEGÄRAN OM RADERING ENLIGT ARTIKEL 17 GDPR (RÄTTEN ATT BLI GLÖMD)

Jag, {user.name} (personnummer: {user.personnummer}), begär härmed att ni omedelbart raderar alla personuppgifter som rör mig från er tjänst {site.domain} och alla tillhörande databaser och system.

Denna begäran görs med stöd av:
- Artikel 17 i Europaparlamentets och rådets förordning (EU) 2016/679 (GDPR) — Rätten till radering
- Dataskyddsförordningen (GDPR) som är direkt tillämplig i Sverige

Jag begär radering av följande uppgifter (men ej begränsat till):
- Fullständigt namn
- Adress och bostadsort
- Telefonnummer
- Personnummer eller delar därav
- Inkomst- och förmögenhetsuppgifter
- Alla övriga uppgifter kopplade till min person

Ni är skyldiga att:
1. Bekräfta mottagandet av denna begäran utan onödigt dröjsmål
2. Vidta åtgärder och radera uppgifterna inom 30 dagar från mottagandet (Artikel 12.3 GDPR)
3. Informera mig om åtgärderna som vidtagits

Om ni anser att det finns rättslig grund att behålla uppgifterna ber jag er att omedelbart meddela mig skriftligen med en tydlig rättslig motivering.

Om jag inte erhåller bekräftelse inom 30 dagar förbehåller jag mig rätten att inge klagomål till Integritetsskyddsmyndigheten (IMY) och vidta ytterligare rättsliga åtgärder.

Med vänliga hälsningar,
{user.name}
Personnummer: {user.personnummer}
{f"E-post: {user.email}" if user.email else ""}

---
Denna begäran har skickats i enlighet med GDPR Artikel 17 och utgör en formell rättslig begäran.
"""


def send_removal_request(site: Site, user: User, dry_run: bool = False) -> dict:
    """
    Send a GDPR removal request email to a site.
    Returns dict with success, message_id, error.
    """
    subject = f"GDPR Begäran om radering - Artikel 17 - {user.name}"
    body = generate_gdpr_email(site, user)

    if dry_run:
        return {
            "success": True,
            "dry_run": True,
            "to": site.removal_email,
            "subject": subject,
            "body": body,
        }

    if not SMTP_USER or not SMTP_PASS:
        return {
            "success": False,
            "error": "SMTP credentials not configured. Set SMTP_USER and SMTP_PASS env vars.",
        }

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = FROM_EMAIL
        msg["To"] = site.removal_email
        msg["Reply-To"] = user.email or FROM_EMAIL

        msg.attach(MIMEText(body, "plain", "utf-8"))

        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.ehlo()
            server.starttls()
            server.login(SMTP_USER, SMTP_PASS)
            server.sendmail(FROM_EMAIL, [site.removal_email], msg.as_string())

        return {
            "success": True,
            "to": site.removal_email,
            "subject": subject,
        }

    except smtplib.SMTPException as e:
        return {"success": False, "error": str(e)}
    except Exception as e:
        return {"success": False, "error": f"Unexpected error: {str(e)}"}
