from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from enum import Enum


class RemovalStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    FAILED = "failed"
    NOT_FOUND = "not_found"


class User(BaseModel):
    id: str
    name: str
    personnummer: str
    email: Optional[str] = None
    created_at: datetime = datetime.now()


class Site(BaseModel):
    id: str
    name: str
    domain: str
    removal_email: str
    removal_method: str  # "email" | "form"
    difficulty: str      # "easy" | "medium" | "hard"
    days_until_done: int
    notes: Optional[str] = None


class RemovalRequest(BaseModel):
    id: str
    user_id: str
    site_id: str
    status: RemovalStatus = RemovalStatus.PENDING
    sent_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    notes: Optional[str] = None


class BankIDInitResponse(BaseModel):
    session_id: str
    qr_data: str
    auto_start_token: str


class BankIDVerifyRequest(BaseModel):
    session_id: str


class BankIDVerifyResponse(BaseModel):
    access_token: str
    user: User


class ScanResult(BaseModel):
    site: Site
    found: bool
    data_found: Optional[list[str]] = None  # e.g. ["name", "address", "phone"]


class RemovalStatusResponse(BaseModel):
    site: Site
    status: RemovalStatus
    sent_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    estimated_completion: Optional[datetime] = None
