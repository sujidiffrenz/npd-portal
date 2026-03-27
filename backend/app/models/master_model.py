from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database.database import Base
import datetime

class MasterBase(Base):
    __abstract__ = True
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, index=True)
    name = Column(String(100), index=True)
    status = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

class Department(MasterBase):
    __tablename__ = "departments"

class Role(MasterBase):
    __tablename__ = "roles"

class Brand(MasterBase):
    __tablename__ = "brands"

class UOM(MasterBase):
    __tablename__ = "uoms"

class Category(MasterBase):
    __tablename__ = "categories"
    brand_id = Column(Integer, ForeignKey("brands.id"))
    brand = relationship("Brand")

class TargetGroup(MasterBase):
    __tablename__ = "target_groups"
    brand_id = Column(Integer, ForeignKey("brands.id"))
    category_id = Column(Integer, ForeignKey("categories.id"))
    brand = relationship("Brand")
    category = relationship("Category")

class Zone(MasterBase):
    __tablename__ = "zones"

class Depot(MasterBase):
    __tablename__ = "depots"
    zone_id = Column(Integer, ForeignKey("zones.id"))
    zone = relationship("Zone")

class Plant(MasterBase):
    __tablename__ = "plants"
    plant_type = Column(String(50)) # e.g. "Manufacturing", "3P"

class PackagingType(MasterBase):
    __tablename__ = "packaging_types"

class SKUType(MasterBase):
    __tablename__ = "sku_types"

class SKUSubType(MasterBase):
    __tablename__ = "sku_sub_types"

class SKUPackagingType(MasterBase):
    __tablename__ = "sku_packaging_types"

class FormOfProduct(MasterBase):
    __tablename__ = "form_of_products"

class MaterialType(MasterBase):
    __tablename__ = "material_types"

class MarketType(MasterBase):
    __tablename__ = "market_types"

class FileUploadSection(MasterBase):
    __tablename__ = "file_upload_sections"
