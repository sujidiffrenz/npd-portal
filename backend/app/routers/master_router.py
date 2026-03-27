from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Type, Any
from app.database.database import get_db

from app.models.master_model import (
    Department, Role, Brand, UOM, Category, TargetGroup, Zone, Depot,
    Plant, PackagingType, SKUType, SKUSubType, SKUPackagingType,
    FormOfProduct, MaterialType, MarketType, FileUploadSection
)
from app.schemas.master_schema import (
    MasterCreate, MasterUpdate, MasterResponse,
    CategoryCreate, CategoryUpdate, CategoryResponse,
    TargetGroupCreate, TargetGroupUpdate, TargetGroupResponse,
    DepotCreate, DepotUpdate, DepotResponse,
    PlantCreate, PlantUpdate, PlantResponse,
    DeleteResponse
)

router = APIRouter(prefix="/master", tags=["Master Data"])

def register_master_crud(
    router: APIRouter,
    path: str,
    model: Type[Any],
    create_schema: Type[Any],
    update_schema: Type[Any],
    response_schema: Type[Any]
):
    @router.post(f"/{path}/", response_model=response_schema)
    def create_entity(obj_in: create_schema, db: Session = Depends(get_db)):
        db_obj = db.query(model).filter(model.code == obj_in.code).first()
        if db_obj:
            raise HTTPException(status_code=400, detail="Entity with this code already exists.")
        new_obj = model(**obj_in.dict())
        db.add(new_obj)
        db.commit()
        db.refresh(new_obj)
        return new_obj

    @router.get(f"/{path}/", response_model=list[response_schema])
    def get_entities(db: Session = Depends(get_db)):
        return db.query(model).filter(model.status == True).all()

    @router.get(f"/{path}/{{id}}", response_model=response_schema)
    def get_entity(id: int, db: Session = Depends(get_db)):
        obj = db.query(model).filter(model.id == id).first()
        if not obj:
            raise HTTPException(status_code=404, detail="Entity not found")
        return obj

    @router.put(f"/{path}/{{id}}", response_model=response_schema)
    def update_entity(id: int, obj_in: update_schema, db: Session = Depends(get_db)):
        obj = db.query(model).filter(model.id == id).first()
        if not obj:
            raise HTTPException(status_code=404, detail="Entity not found")
        
        update_data = obj_in.dict(exclude_unset=True)
        for key, value in update_data.items():
            setattr(obj, key, value)
        
        db.commit()
        db.refresh(obj)
        return obj

    @router.delete(f"/{path}/{{id}}", response_model=DeleteResponse)
    def delete_entity(id: int, db: Session = Depends(get_db)):
        obj = db.query(model).filter(model.id == id).first()
        if not obj:
            raise HTTPException(status_code=404, detail="Entity not found")
        
        obj.status = False
        db.commit()
        return DeleteResponse(success=True, message="Entity soft deleted", type="soft")

# Standard Masters
MASTER_REGISTRY = [
    ("departments", Department, MasterCreate, MasterUpdate, MasterResponse),
    ("roles", Role, MasterCreate, MasterUpdate, MasterResponse),
    ("brands", Brand, MasterCreate, MasterUpdate, MasterResponse),
    ("uoms", UOM, MasterCreate, MasterUpdate, MasterResponse),
    ("zones", Zone, MasterCreate, MasterUpdate, MasterResponse),
    ("packaging-types", PackagingType, MasterCreate, MasterUpdate, MasterResponse),
    ("sku-types", SKUType, MasterCreate, MasterUpdate, MasterResponse),
    ("sku-sub-types", SKUSubType, MasterCreate, MasterUpdate, MasterResponse),
    ("sku-packaging-types", SKUPackagingType, MasterCreate, MasterUpdate, MasterResponse),
    ("form-of-products", FormOfProduct, MasterCreate, MasterUpdate, MasterResponse),
    ("material-types", MaterialType, MasterCreate, MasterUpdate, MasterResponse),
    ("market-types", MarketType, MasterCreate, MasterUpdate, MasterResponse),
    ("file-upload-sections", FileUploadSection, MasterCreate, MasterUpdate, MasterResponse),
    
    # Extended Masters
    ("categories", Category, CategoryCreate, CategoryUpdate, CategoryResponse),
    ("target-groups", TargetGroup, TargetGroupCreate, TargetGroupUpdate, TargetGroupResponse),
    ("depots", Depot, DepotCreate, DepotUpdate, DepotResponse),
    ("plants", Plant, PlantCreate, PlantUpdate, PlantResponse),
]

for path, model, create_schema, update_schema, response_schema in MASTER_REGISTRY:
    register_master_crud(router, path, model, create_schema, update_schema, response_schema)
