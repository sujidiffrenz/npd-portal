from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import Optional
from datetime import datetime, timedelta
from app.database.database import get_db
from app.models.workflow_model import ConceptBrief, ConceptStep, StepAssignment
from app.schemas.workflow_schema import ConceptBriefCreate, ConceptBriefUpdate, ConceptBriefResponse, ConceptBriefStatusUpdate
from app.dependencies import get_current_user
from app.models.user_model import User

router = APIRouter(prefix="/concepts", tags=["Concept Brief"])

@router.post("/", response_model=ConceptBriefResponse)
def create_concept(concept_in: ConceptBriefCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_concept = ConceptBrief(
        **concept_in.dict(),
        created_by_id=current_user.id
    )
    db.add(db_concept)
    db.commit()
    db.refresh(db_concept)
    return db_concept

@router.get("/", response_model=list[ConceptBriefResponse])
def get_concepts(
    tab: Optional[str] = Query("WIP", description="WIP, PENDING, or REPO"),
    status_filter: Optional[str] = Query("All", description="All, Delayed, or Due Soon"),
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    query = db.query(ConceptBrief)
    is_admin = current_user.role_id == 1
    
    if tab == "PENDING":
        query = query.join(ConceptStep, ConceptStep.concept_id == ConceptBrief.id)\
                     .join(StepAssignment, StepAssignment.concept_step_id == ConceptStep.id)\
                     .filter(ConceptBrief.status == "IN PROGRESS", ConceptStep.status == "IN PROGRESS")
        if not is_admin:
             query = query.filter(
                 StepAssignment.department_id == current_user.department_id,
                 StepAssignment.status == "PENDING"
             )
        else:
             query = query.filter(StepAssignment.status == "PENDING")
             
    elif tab == "REPO":
        query = query.filter(ConceptBrief.status.in_(["APPROVED", "REJECTED"]))
        if not is_admin:
            # In repo, view creations or history (simplified to creations for now)
            query = query.filter(ConceptBrief.created_by_id == current_user.id)
            
    else: # WIP
        query = query.filter(ConceptBrief.status.not_in(["APPROVED", "REJECTED"]))
        if not is_admin:
            query = query.outerjoin(ConceptStep, ConceptStep.concept_id == ConceptBrief.id)\
                         .outerjoin(StepAssignment, StepAssignment.concept_step_id == ConceptStep.id)\
                         .filter(
                             or_(
                                 ConceptBrief.created_by_id == current_user.id,
                                 StepAssignment.department_id == current_user.department_id
                             )
                         )

    # Status Filter logic using ConceptStep SLA expected_completion_date
    if status_filter in ["Delayed", "Due Soon"]:
        if tab == "PENDING":
             pass # ConceptStep is already joined and filtered to "IN PROGRESS" above
        elif tab == "WIP":
             # Need to ensure we only look at the active step for SLA
             query = query.filter(ConceptStep.status == "IN PROGRESS")

        now = datetime.utcnow()
        if status_filter == "Delayed":
             query = query.filter(ConceptStep.expected_completion_date < now)
        elif status_filter == "Due Soon":
             query = query.filter(
                 ConceptStep.expected_completion_date >= now,
                 ConceptStep.expected_completion_date <= now + timedelta(days=3)
             )

    # Group by id to prevent duplicates built from joins
    return query.group_by(ConceptBrief.id).all()

@router.get("/{id}", response_model=ConceptBriefResponse)
def get_concept(id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    concept = db.query(ConceptBrief).filter(ConceptBrief.id == id).first()
    if not concept:
        raise HTTPException(status_code=404, detail="Concept not found")
    return concept

@router.put("/{id}", response_model=ConceptBriefResponse)
def update_concept(id: int, concept_in: ConceptBriefUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    concept = db.query(ConceptBrief).filter(ConceptBrief.id == id).first()
    if not concept:
        raise HTTPException(status_code=404, detail="Concept not found")
        
    update_data = concept_in.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(concept, key, value)
        
    db.commit()
    db.refresh(concept)
    return concept

@router.delete("/{id}")
def delete_concept(id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    concept = db.query(ConceptBrief).filter(ConceptBrief.id == id).first()
    if not concept:
        raise HTTPException(status_code=404, detail="Concept not found")
        
    db.delete(concept)
    db.commit()
    return {"success": True, "message": "Concept deleted"}
