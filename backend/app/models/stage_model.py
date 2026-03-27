from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text
import datetime
from app.database.database import Base

class StageBase(Base):
    __abstract__ = True
    id = Column(Integer, primary_key=True, index=True)
    concept_id = Column(Integer, ForeignKey("concept_briefs.id"), index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    file_id = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
    deleted_at = Column(DateTime, nullable=True)

class PackagingAndProductFormat(StageBase):
    __tablename__ = "packaging_and_product_formats"
    packaging_type_id = Column(Integer, ForeignKey("packaging_types.id"), nullable=True)
    form_of_product_id = Column(Integer, ForeignKey("form_of_products.id"), nullable=True)
    material_type_id = Column(Integer, ForeignKey("material_types.id"), nullable=True)
    status = Column(String(50), default="active")

class LegalCompliance(StageBase):
    __tablename__ = "legal_compliances"
    regulatory_compliance_verified_status = Column(String(50), nullable=True)
    special_claims_verified_status = Column(String(50), nullable=True)
    remarks = Column(Text, nullable=True)

class ClaimValidation(StageBase):
    __tablename__ = "claim_validations"
    claim_validation_status = Column(Boolean, default=False)
    remarks = Column(Text, nullable=True)

class MaterialSelection(StageBase):
    __tablename__ = "material_selections"
    material_type_id = Column(Integer, ForeignKey("material_types.id"), nullable=True)
    material_selection_status = Column(Boolean, default=False)

class RndFormulation(StageBase):
    __tablename__ = "rnd_formulations"
    rndformulationstatus = Column(Boolean, default=False)

class PDDFormulation(StageBase):
    __tablename__ = "pdd_formulations"
    pddformulationstatus = Column(Boolean, default=False)

class StabilityTesting(StageBase):
    __tablename__ = "stability_testings"
    stabilityteststatus = Column(Boolean, default=False)

class TransitTrial(StageBase):
    __tablename__ = "transit_trials"
    transit_trial_done = Column(Boolean, default=False)

class TrialMold(StageBase):
    __tablename__ = "trial_molds"
    trial_mold_done = Column(Boolean, default=False)

class ArtworkInitiation(StageBase):
    __tablename__ = "artwork_initiations"
    artwork_name = Column(String(200), nullable=True)
    artwork_description = Column(Text, nullable=True)
    artwork_pending_status = Column(Boolean, default=False)
    artwork_initiation_status = Column(Boolean, default=False)

class PlantTrial(StageBase):
    __tablename__ = "plant_trials"
    plant_id = Column(Integer, ForeignKey("plants.id"), nullable=True)
    plant_trial_done = Column(Boolean, default=False)
    cut_status = Column(Boolean, default=False)
