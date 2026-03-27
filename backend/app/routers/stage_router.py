from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Type, Any
from app.database.database import get_db
from app.dependencies import get_current_user
from app.models.user_model import User
from datetime import datetime

from app.models.stage_model import (
    PackagingAndProductFormat, LegalCompliance, ClaimValidation, MaterialSelection,
    RndFormulation, PDDFormulation, StabilityTesting, TransitTrial, TrialMold,
    ArtworkInitiation, PlantTrial
)
from app.schemas.stage_schema import (
    PackagingAndProductFormatCreate, PackagingAndProductFormatUpdate, PackagingAndProductFormatResponse,
    LegalComplianceCreate, LegalComplianceUpdate, LegalComplianceResponse,
    ClaimValidationCreate, ClaimValidationUpdate, ClaimValidationResponse,
    MaterialSelectionCreate, MaterialSelectionUpdate, MaterialSelectionResponse,
    RndFormulationCreate, RndFormulationUpdate, RndFormulationResponse,
    PDDFormulationCreate, PDDFormulationUpdate, PDDFormulationResponse,
    StabilityTestingCreate, StabilityTestingUpdate, StabilityTestingResponse,
    TransitTrialCreate, TransitTrialUpdate, TransitTrialResponse,
    TrialMoldCreate, TrialMoldUpdate, TrialMoldResponse,
    ArtworkInitiationCreate, ArtworkInitiationUpdate, ArtworkInitiationResponse,
    PlantTrialCreate, PlantTrialUpdate, PlantTrialResponse
)

router = APIRouter(prefix="/stages", tags=["NPD Stages"])

def register_stage_crud(
    router: APIRouter,
    path: str,
    model: Type[Any],
    create_schema: Type[Any],
    update_schema: Type[Any],
    response_schema: Type[Any]
):
    @router.post(f"/{path}/", response_model=response_schema)
    def create_entity(obj_in: create_schema, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
        new_obj = model(**obj_in.dict())
        new_obj.user_id = current_user.id
        db.add(new_obj)
        db.commit()
        db.refresh(new_obj)
        return new_obj

    @router.get(f"/{path}/concept/{{concept_id}}", response_model=list[response_schema])
    def get_concept_entities(concept_id: int, db: Session = Depends(get_db)):
        return db.query(model).filter(model.concept_id == concept_id, model.deleted_at == None).all()

    @router.get(f"/{path}/{{id}}", response_model=response_schema)
    def get_entity(id: int, db: Session = Depends(get_db)):
        obj = db.query(model).filter(model.id == id, model.deleted_at == None).first()
        if not obj:
            raise HTTPException(status_code=404, detail="Entity not found")
        return obj

    @router.put(f"/{path}/{{id}}", response_model=response_schema)
    def update_entity(id: int, obj_in: update_schema, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
        obj = db.query(model).filter(model.id == id, model.deleted_at == None).first()
        if not obj:
            raise HTTPException(status_code=404, detail="Entity not found")
        
        update_data = obj_in.dict(exclude_unset=True)
        for key, value in update_data.items():
            setattr(obj, key, value)
            
        obj.updated_at = datetime.utcnow()
        obj.user_id = current_user.id
        db.commit()
        db.refresh(obj)
        return obj

    @router.delete(f"/{path}/{{id}}")
    def delete_entity(id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
        obj = db.query(model).filter(model.id == id).first()
        if not obj:
            raise HTTPException(status_code=404, detail="Entity not found")
        
        obj.deleted_at = datetime.utcnow()
        db.commit()
        return {"success": True, "message": "Entity soft deleted"}

STAGE_REGISTRY = [
    ("packaging-product-format", PackagingAndProductFormat, PackagingAndProductFormatCreate, PackagingAndProductFormatUpdate, PackagingAndProductFormatResponse),
    ("legal-compliance", LegalCompliance, LegalComplianceCreate, LegalComplianceUpdate, LegalComplianceResponse),
    ("claim-validation", ClaimValidation, ClaimValidationCreate, ClaimValidationUpdate, ClaimValidationResponse),
    ("material-selection", MaterialSelection, MaterialSelectionCreate, MaterialSelectionUpdate, MaterialSelectionResponse),
    ("rnd-formulation", RndFormulation, RndFormulationCreate, RndFormulationUpdate, RndFormulationResponse),
    ("pdd-formulation", PDDFormulation, PDDFormulationCreate, PDDFormulationUpdate, PDDFormulationResponse),
    ("stability-testing", StabilityTesting, StabilityTestingCreate, StabilityTestingUpdate, StabilityTestingResponse),
    ("transit-trial", TransitTrial, TransitTrialCreate, TransitTrialUpdate, TransitTrialResponse),
    ("trial-mold", TrialMold, TrialMoldCreate, TrialMoldUpdate, TrialMoldResponse),
    ("artwork-initiation", ArtworkInitiation, ArtworkInitiationCreate, ArtworkInitiationUpdate, ArtworkInitiationResponse),
    ("plant-trial", PlantTrial, PlantTrialCreate, PlantTrialUpdate, PlantTrialResponse),
]

for path, model, create_schema, update_schema, response_schema in STAGE_REGISTRY:
    register_stage_crud(router, path, model, create_schema, update_schema, response_schema)
