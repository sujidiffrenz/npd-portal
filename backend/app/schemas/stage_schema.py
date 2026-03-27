from typing import Optional
from pydantic import BaseModel
from datetime import datetime

class StageBase(BaseModel):
    concept_id: int
    user_id: Optional[int] = None
    file_id: Optional[int] = None

class StageCreate(StageBase):
    pass

class StageUpdate(BaseModel):
    user_id: Optional[int] = None
    file_id: Optional[int] = None

class StageResponse(StageBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    deleted_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# 1. Packaging & Product Format
class PackagingAndProductFormatCreate(StageCreate):
    packaging_type_id: Optional[int] = None
    form_of_product_id: Optional[int] = None
    material_type_id: Optional[int] = None

class PackagingAndProductFormatUpdate(StageUpdate):
    packaging_type_id: Optional[int] = None
    form_of_product_id: Optional[int] = None
    material_type_id: Optional[int] = None
    status: Optional[str] = None

class PackagingAndProductFormatResponse(StageResponse):
    packaging_type_id: Optional[int]
    form_of_product_id: Optional[int]
    material_type_id: Optional[int]
    status: str

# 2. Legal Compliance
class LegalComplianceCreate(StageCreate):
    regulatory_compliance_verified_status: Optional[str] = None
    special_claims_verified_status: Optional[str] = None
    remarks: Optional[str] = None

class LegalComplianceUpdate(StageUpdate):
    regulatory_compliance_verified_status: Optional[str] = None
    special_claims_verified_status: Optional[str] = None
    remarks: Optional[str] = None

class LegalComplianceResponse(StageResponse):
    regulatory_compliance_verified_status: Optional[str]
    special_claims_verified_status: Optional[str]
    remarks: Optional[str]

# 3. Claim Validation
class ClaimValidationCreate(StageCreate):
    claim_validation_status: Optional[bool] = False
    remarks: Optional[str] = None

class ClaimValidationUpdate(StageUpdate):
    claim_validation_status: Optional[bool] = None
    remarks: Optional[str] = None

class ClaimValidationResponse(StageResponse):
    claim_validation_status: bool
    remarks: Optional[str]

# 4. Material Selection
class MaterialSelectionCreate(StageCreate):
    material_type_id: Optional[int] = None
    material_selection_status: Optional[bool] = False

class MaterialSelectionUpdate(StageUpdate):
    material_type_id: Optional[int] = None
    material_selection_status: Optional[bool] = None

class MaterialSelectionResponse(StageResponse):
    material_type_id: Optional[int]
    material_selection_status: bool

# 5. R&D Formulation
class RndFormulationCreate(StageCreate):
    rndformulationstatus: Optional[bool] = False

class RndFormulationUpdate(StageUpdate):
    rndformulationstatus: Optional[bool] = None

class RndFormulationResponse(StageResponse):
    rndformulationstatus: bool

# 6. PDD Formulation
class PDDFormulationCreate(StageCreate):
    pddformulationstatus: Optional[bool] = False

class PDDFormulationUpdate(StageUpdate):
    pddformulationstatus: Optional[bool] = None

class PDDFormulationResponse(StageResponse):
    pddformulationstatus: bool

# 7. Stability Testing
class StabilityTestingCreate(StageCreate):
    stabilityteststatus: Optional[bool] = False

class StabilityTestingUpdate(StageUpdate):
    stabilityteststatus: Optional[bool] = None

class StabilityTestingResponse(StageResponse):
    stabilityteststatus: bool

# 8. Transit Trial
class TransitTrialCreate(StageCreate):
    transit_trial_done: Optional[bool] = False

class TransitTrialUpdate(StageUpdate):
    transit_trial_done: Optional[bool] = None

class TransitTrialResponse(StageResponse):
    transit_trial_done: bool

# 9. Trial Mold
class TrialMoldCreate(StageCreate):
    trial_mold_done: Optional[bool] = False

class TrialMoldUpdate(StageUpdate):
    trial_mold_done: Optional[bool] = None

class TrialMoldResponse(StageResponse):
    trial_mold_done: bool

# 10. Artwork Initiation
class ArtworkInitiationCreate(StageCreate):
    artwork_name: Optional[str] = None
    artwork_description: Optional[str] = None
    artwork_pending_status: Optional[bool] = False
    artwork_initiation_status: Optional[bool] = False

class ArtworkInitiationUpdate(StageUpdate):
    artwork_name: Optional[str] = None
    artwork_description: Optional[str] = None
    artwork_pending_status: Optional[bool] = None
    artwork_initiation_status: Optional[bool] = None

class ArtworkInitiationResponse(StageResponse):
    artwork_name: Optional[str]
    artwork_description: Optional[str]
    artwork_pending_status: bool
    artwork_initiation_status: bool

# 11. Plant Trial
class PlantTrialCreate(StageCreate):
    plant_id: Optional[int] = None
    plant_trial_done: Optional[bool] = False
    cut_status: Optional[bool] = False

class PlantTrialUpdate(StageUpdate):
    plant_id: Optional[int] = None
    plant_trial_done: Optional[bool] = None
    cut_status: Optional[bool] = None

class PlantTrialResponse(StageResponse):
    plant_id: Optional[int]
    plant_trial_done: bool
    cut_status: bool
