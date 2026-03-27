from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.models.sync_model import EANMaster, PMMaster, RMMaster, SyncLog
from app.schemas.sync_schema import EANMasterResponse, PMMasterResponse, RMMasterResponse, SyncLogResponse, SyncResultResponse
from app.services.sync_service import sync_all_data

router = APIRouter(prefix="/sync", tags=["External Data Sync"])

@router.post("/trigger", response_model=SyncResultResponse)
def trigger_sync():
    """Manually trigger the daily EAN, PM, and RM data sync from external database"""
    result = sync_all_data()
    return result

@router.get("/logs", response_model=list[SyncLogResponse])
def get_sync_logs(db: Session = Depends(get_db), limit: int = 50):
    return db.query(SyncLog).order_by(SyncLog.synced_at.desc()).limit(limit).all()

@router.get("/ean", response_model=list[EANMasterResponse])
def get_ean_data(db: Session = Depends(get_db)):
    return db.query(EANMaster).filter(EANMaster.status == True).all()

@router.get("/pm", response_model=list[PMMasterResponse])
def get_pm_data(db: Session = Depends(get_db)):
    return db.query(PMMaster).filter(PMMaster.status == True).all()

@router.get("/rm", response_model=list[RMMasterResponse])
def get_rm_data(db: Session = Depends(get_db)):
    return db.query(RMMaster).filter(RMMaster.status == True).all()
