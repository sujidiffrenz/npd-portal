from typing import Optional
from pydantic import BaseModel
from datetime import datetime

class EANMasterResponse(BaseModel):
    id: int
    ean_code: str
    description: Optional[str] = None
    uom: Optional[str] = None
    brand: Optional[str] = None
    status: bool
    synced_at: datetime

    class Config:
        from_attributes = True

class PMMasterResponse(BaseModel):
    id: int
    pm_code: str
    description: Optional[str] = None
    uom: Optional[str] = None
    pm_type: Optional[str] = None
    status: bool
    synced_at: datetime

    class Config:
        from_attributes = True

class RMMasterResponse(BaseModel):
    id: int
    rm_code: str
    description: Optional[str] = None
    uom: Optional[str] = None
    category: Optional[str] = None
    status: bool
    synced_at: datetime

    class Config:
        from_attributes = True

class SyncLogResponse(BaseModel):
    id: int
    table_name: str
    status: str
    inserted: int
    updated: int
    error_message: Optional[str] = None
    synced_at: datetime

    class Config:
        from_attributes = True

class SyncResultResponse(BaseModel):
    ean: Optional[dict] = None
    pm: Optional[dict] = None
    rm: Optional[dict] = None
    message: str = "Sync complete"
