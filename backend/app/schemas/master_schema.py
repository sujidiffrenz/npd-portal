from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime

class MasterBase(BaseModel):
    code: str
    name: str
    status: Optional[bool] = True

class MasterCreate(MasterBase):
    pass

class MasterUpdate(BaseModel):
    code: Optional[str] = None
    name: Optional[str] = None
    status: Optional[bool] = None

class MasterResponse(MasterBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# Extended Schemas
class CategoryCreate(MasterCreate):
    brand_id: int

class CategoryUpdate(MasterUpdate):
    brand_id: Optional[int] = None

class CategoryResponse(MasterResponse):
    brand_id: int

class TargetGroupCreate(MasterCreate):
    brand_id: int
    category_id: int

class TargetGroupUpdate(MasterUpdate):
    brand_id: Optional[int] = None
    category_id: Optional[int] = None

class TargetGroupResponse(MasterResponse):
    brand_id: int
    category_id: int

class DepotCreate(MasterCreate):
    zone_id: int

class DepotUpdate(MasterUpdate):
    zone_id: Optional[int] = None

class DepotResponse(MasterResponse):
    zone_id: int

class PlantCreate(MasterCreate):
    plant_type: str

class PlantUpdate(MasterUpdate):
    plant_type: Optional[str] = None

class PlantResponse(MasterResponse):
    plant_type: str

class DeleteResponse(BaseModel):
    success: bool
    message: str
    type: Optional[str] = None
