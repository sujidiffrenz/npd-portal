from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text
import datetime
from app.database.database import Base

class EANMaster(Base):
    __tablename__ = "ean_master"
    id = Column(Integer, primary_key=True, index=True)
    ean_code = Column(String(100), unique=True, index=True)
    description = Column(String(255))
    uom = Column(String(50), nullable=True)
    brand = Column(String(100), nullable=True)
    status = Column(Boolean, default=True)
    synced_at = Column(DateTime, default=datetime.datetime.utcnow)

class PMMaster(Base):
    __tablename__ = "pm_master"
    id = Column(Integer, primary_key=True, index=True)
    pm_code = Column(String(100), unique=True, index=True)
    description = Column(String(255))
    uom = Column(String(50), nullable=True)
    pm_type = Column(String(100), nullable=True)
    status = Column(Boolean, default=True)
    synced_at = Column(DateTime, default=datetime.datetime.utcnow)

class RMMaster(Base):
    __tablename__ = "rm_master"
    id = Column(Integer, primary_key=True, index=True)
    rm_code = Column(String(100), unique=True, index=True)
    description = Column(String(255))
    uom = Column(String(50), nullable=True)
    category = Column(String(100), nullable=True)
    status = Column(Boolean, default=True)
    synced_at = Column(DateTime, default=datetime.datetime.utcnow)

class SyncLog(Base):
    __tablename__ = "sync_logs"
    id = Column(Integer, primary_key=True, index=True)
    table_name = Column(String(100))
    status = Column(String(50))
    inserted = Column(Integer, default=0)
    updated = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)
    synced_at = Column(DateTime, default=datetime.datetime.utcnow)

class MasterDeleteLog(Base):
    __tablename__ = "master_delete_logs"
    id = Column(Integer, primary_key=True, index=True)
    table_name = Column(String(100))
    record_id = Column(Integer)
    record_code = Column(String(100), nullable=True)
    deleted_at = Column(DateTime, default=datetime.datetime.utcnow)
    deleted_by = Column(Integer, nullable=True)
    all_data = Column(Text, nullable=True) # JSON store of deleted data
