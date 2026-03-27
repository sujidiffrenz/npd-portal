from sqlalchemy.orm import Session
from sqlalchemy import text
from app.database.database import ExternalSessionLocal, SessionLocal
from app.models.sync_model import EANMaster, PMMaster, RMMaster, SyncLog
from app.config import settings
from datetime import datetime

def run_stored_procedure(proc_name: str, external_db: Session) -> list:
    try:
        result = external_db.execute(text(f"CALL {proc_name}()"))
        return [dict(row._mapping) for row in result]
    except Exception as e:
        print(f"Error executing {proc_name}: {e}")
        return None

def sync_ean_data(internal_db: Session, external_db: Session) -> dict:
    data = run_stored_procedure(settings.SP_EAN_NAME, external_db)
    if data is None:
        log = SyncLog(table_name="ean_master", status="FAILED", error_message=f"SP {settings.SP_EAN_NAME} failed")
        internal_db.add(log)
        internal_db.commit()
        return {"status": "FAILED", "inserted": 0, "updated": 0, "error": "SP execution failed"}

    inserted, updated = 0, 0
    for row in data:
        code = row.get('ean_code')
        if not code: continue
        
        existing = internal_db.query(EANMaster).filter(EANMaster.ean_code == code).first()
        if existing:
            existing.description = row.get('description', existing.description)
            existing.uom = row.get('uom', existing.uom)
            existing.brand = row.get('brand', existing.brand)
            existing.synced_at = datetime.utcnow()
            updated += 1
        else:
            new_ean = EANMaster(
                ean_code=code,
                description=row.get('description'),
                uom=row.get('uom'),
                brand=row.get('brand')
            )
            internal_db.add(new_ean)
            inserted += 1

    log = SyncLog(table_name="ean_master", status="SUCCESS", inserted=inserted, updated=updated)
    internal_db.add(log)
    internal_db.commit()
    return {"status": "SUCCESS", "inserted": inserted, "updated": updated}

def sync_pm_data(internal_db: Session, external_db: Session) -> dict:
    data = run_stored_procedure(settings.SP_PM_NAME, external_db)
    if data is None:
        log = SyncLog(table_name="pm_master", status="FAILED", error_message=f"SP {settings.SP_PM_NAME} failed")
        internal_db.add(log)
        internal_db.commit()
        return {"status": "FAILED", "inserted": 0, "updated": 0}

    inserted, updated = 0, 0
    for row in data:
        code = row.get('pm_code')
        if not code: continue
        
        existing = internal_db.query(PMMaster).filter(PMMaster.pm_code == code).first()
        if existing:
            existing.description = row.get('description', existing.description)
            existing.uom = row.get('uom', existing.uom)
            existing.pm_type = row.get('pm_type', existing.pm_type)
            existing.synced_at = datetime.utcnow()
            updated += 1
        else:
            new_pm = PMMaster(
                pm_code=code,
                description=row.get('description'),
                uom=row.get('uom'),
                pm_type=row.get('pm_type')
            )
            internal_db.add(new_pm)
            inserted += 1

    log = SyncLog(table_name="pm_master", status="SUCCESS", inserted=inserted, updated=updated)
    internal_db.add(log)
    internal_db.commit()
    return {"status": "SUCCESS", "inserted": inserted, "updated": updated}

def sync_rm_data(internal_db: Session, external_db: Session) -> dict:
    data = run_stored_procedure(settings.SP_RM_NAME, external_db)
    if data is None:
        log = SyncLog(table_name="rm_master", status="FAILED", error_message=f"SP {settings.SP_RM_NAME} failed")
        internal_db.add(log)
        internal_db.commit()
        return {"status": "FAILED", "inserted": 0, "updated": 0}

    inserted, updated = 0, 0
    for row in data:
        code = row.get('rm_code')
        if not code: continue
        
        existing = internal_db.query(RMMaster).filter(RMMaster.rm_code == code).first()
        if existing:
            existing.description = row.get('description', existing.description)
            existing.uom = row.get('uom', existing.uom)
            existing.category = row.get('category', existing.category)
            existing.synced_at = datetime.utcnow()
            updated += 1
        else:
            new_rm = RMMaster(
                rm_code=code,
                description=row.get('description'),
                uom=row.get('uom'),
                category=row.get('category')
            )
            internal_db.add(new_rm)
            inserted += 1

    log = SyncLog(table_name="rm_master", status="SUCCESS", inserted=inserted, updated=updated)
    internal_db.add(log)
    internal_db.commit()
    return {"status": "SUCCESS", "inserted": inserted, "updated": updated}

def sync_all_data():
    internal_db = SessionLocal()
    external_db = ExternalSessionLocal()
    try:
        res_ean = sync_ean_data(internal_db, external_db)
        res_pm = sync_pm_data(internal_db, external_db)
        res_rm = sync_rm_data(internal_db, external_db)
        return {
            "ean": res_ean,
            "pm": res_pm,
            "rm": res_rm,
            "message": "Full sync complete"
        }
    finally:
        internal_db.close()
        external_db.close()
