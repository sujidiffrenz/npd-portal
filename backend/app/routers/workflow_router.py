from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.database.database import get_db
from app.models.workflow_model import WorkflowStep, StepDepartment, ConceptStep, StepAssignment, WorkflowLog, ConceptBrief
from app.schemas.workflow_schema import WorkflowStepCreate, WorkflowStepResponse, WorkflowActionRequest, WorkflowStatusResponse, WorkflowLogResponse
from pydantic import BaseModel
from app.dependencies import get_current_user
from app.models.user_model import User

router = APIRouter(prefix="/workflow", tags=["Workflow"])

class ReassignRequest(BaseModel):
    department_id: int
    user_id: int | None = None
    remarks: str | None = None

@router.post("/steps/", response_model=WorkflowStepResponse)
def create_workflow_step(step_in: WorkflowStepCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    # Check if order exists
    if db.query(WorkflowStep).filter(WorkflowStep.step_order == step_in.step_order).first():
        raise HTTPException(status_code=400, detail="Step order already exists")
        
    db_step = WorkflowStep(
        step_name=step_in.step_name,
        step_order=step_in.step_order,
        is_parallel=step_in.is_parallel
    )
    db.add(db_step)
    db.commit()
    db.refresh(db_step)
    
    for dept_id in step_in.department_ids:
        db_dept = StepDepartment(step_id=db_step.id, department_id=dept_id)
        db.add(db_dept)
    db.commit()
    
    return db_step

@router.get("/steps/", response_model=list[WorkflowStepResponse])
def get_workflow_steps(db: Session = Depends(get_db)):
    return db.query(WorkflowStep).order_by(WorkflowStep.step_order.asc()).all()

@router.post("/concepts/{id}/start")
def start_concept_workflow(id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    concept = db.query(ConceptBrief).filter(ConceptBrief.id == id).first()
    if not concept:
        raise HTTPException(status_code=404, detail="Concept not found")
    
    if concept.current_step_id:
        raise HTTPException(status_code=400, detail="Workflow already started for this concept")
        
    first_step = db.query(WorkflowStep).order_by(WorkflowStep.step_order.asc()).first()
    if not first_step:
        raise HTTPException(status_code=400, detail="No workflow steps defined")
        
    concept.current_step_id = first_step.id
    concept.status = "IN PROGRESS"
    db.commit()
    
    # Create Concept Step
    exp_date = datetime.utcnow() + timedelta(days=first_step.expected_days or 5)
    c_step = ConceptStep(
        concept_id=concept.id, 
        step_id=first_step.id, 
        status="IN PROGRESS",
        expected_completion_date=exp_date
    )
    db.add(c_step)
    db.commit()
    db.refresh(c_step)
    
    # Assign Departments
    depts = db.query(StepDepartment).filter(StepDepartment.step_id == first_step.id).all()
    for dept in depts:
        assign = StepAssignment(
            concept_step_id=c_step.id,
            department_id=dept.department_id,
            status="PENDING"
        )
        db.add(assign)
        
    # Log Action
    log = WorkflowLog(
        concept_id=concept.id,
        step_id=first_step.id,
        user_id=current_user.id,
        action="START",
        remarks="Workflow initialized",
        to_step=first_step.id
    )
    db.add(log)
    db.commit()
    
    return {"message": "Workflow started successfully", "current_step": first_step.step_name}

@router.post("/concepts/{id}/action")
def perform_action(id: int, action_req: WorkflowActionRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    concept = db.query(ConceptBrief).filter(ConceptBrief.id == id).first()
    if not concept or not concept.current_step_id:
        raise HTTPException(status_code=404, detail="Concept workflow not active")
        
    c_step = db.query(ConceptStep).filter(
        ConceptStep.concept_id == concept.id, 
        ConceptStep.step_id == concept.current_step_id,
        ConceptStep.status == "IN PROGRESS"
    ).first()
    
    if not c_step:
        raise HTTPException(status_code=400, detail="Current step is not in progress")

    # Verify formatting of action
    action = action_req.action.upper()
    valid_actions = ["APPROVE", "REJECT", "PUSHBACK", "HOLD"]
    if action not in valid_actions:
        raise HTTPException(status_code=400, detail="Invalid action")
        
    # Check if user's department is assigned to this step
    assignment = db.query(StepAssignment).filter(
        StepAssignment.concept_step_id == c_step.id,
        StepAssignment.department_id == current_user.department_id
    ).first()
    
    if not assignment and current_user.role_id != 1: # Assuming role 1 is Admin
        raise HTTPException(status_code=403, detail="User is not assigned to this step")

    if assignment:
        assignment.status = action
        assignment.user_id = current_user.id
        assignment.remarks = action_req.remarks
        assignment.updated_at = datetime.utcnow()

    # Log action
    log = WorkflowLog(
        concept_id=concept.id,
        step_id=c_step.step_id,
        user_id=current_user.id,
        action=action,
        from_step=c_step.step_id,
        remarks=action_req.remarks
    )
    db.add(log)

    # Core Action Logic
    if action == "REJECT":
        concept.status = "REJECTED"
        c_step.status = "REJECTED"
        c_step.completed_at = datetime.utcnow()
    elif action == "HOLD":
        concept.status = "ON HOLD"
    elif action == "PUSHBACK":
        target_step_id = action_req.pushback_step_id
        if not target_step_id:
            raise HTTPException(status_code=400, detail="Pushback target step required")
        concept.status = "PUSHBACK"
        c_step.status = "PUSHBACK"
        c_step.completed_at = datetime.utcnow()
        concept.current_step_id = target_step_id
        
        target_step = db.query(WorkflowStep).filter(WorkflowStep.id == target_step_id).first()
        days = target_step.expected_days if target_step and target_step.expected_days else 5

        # Open new concept step
        new_c_step = ConceptStep(
            concept_id=concept.id, 
            step_id=target_step_id, 
            status="IN PROGRESS",
            expected_completion_date=datetime.utcnow() + timedelta(days=days)
        )
        db.add(new_c_step)
        db.commit()
        db.refresh(new_c_step)
        
        depts = db.query(StepDepartment).filter(StepDepartment.step_id == target_step_id).all()
        for dept in depts:
            assign = StepAssignment(concept_step_id=new_c_step.id, department_id=dept.department_id, status="PENDING")
            db.add(assign)
            
    elif action == "APPROVE":
        # Check parallel approvals (all must approve)
        current_step = db.query(WorkflowStep).filter(WorkflowStep.id == c_step.step_id).first()
        all_assignments = db.query(StepAssignment).filter(StepAssignment.concept_step_id == c_step.id).all()
        
        if all(a.status == "APPROVE" for a in all_assignments):
            c_step.status = "COMPLETED"
            c_step.completed_at = datetime.utcnow()
            
            # Move to next step
            next_step = db.query(WorkflowStep).filter(WorkflowStep.step_order > current_step.step_order).order_by(WorkflowStep.step_order.asc()).first()
            if next_step:
                concept.current_step_id = next_step.id
                n_c_step = ConceptStep(
                    concept_id=concept.id, 
                    step_id=next_step.id, 
                    status="IN PROGRESS",
                    expected_completion_date=datetime.utcnow() + timedelta(days=next_step.expected_days or 5)
                )
                db.add(n_c_step)
                db.commit()
                db.refresh(n_c_step)
                
                n_depts = db.query(StepDepartment).filter(StepDepartment.step_id == next_step.id).all()
                for dept in n_depts:
                    n_assign = StepAssignment(concept_step_id=n_c_step.id, department_id=dept.department_id, status="PENDING")
                    db.add(n_assign)
            else:
                # No more steps
                concept.status = "APPROVED"
        else:
            # Partially approved
            concept.status = "IN PROGRESS"

    db.commit()
    return {"message": f"Action {action} performed successfully", "status": concept.status}

@router.get("/concepts/{id}/status", response_model=WorkflowStatusResponse)
def get_workflow_status(id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    concept = db.query(ConceptBrief).filter(ConceptBrief.id == id).first()
    if not concept:
        raise HTTPException(status_code=404, detail="Concept not found")
        
    step_name = None
    if concept.current_step_id:
        step = db.query(WorkflowStep).filter(WorkflowStep.id == concept.current_step_id).first()
        if step:
            step_name = step.step_name
            
    return {
        "concept_id": concept.id,
        "current_step_id": concept.current_step_id,
        "current_step_name": step_name,
        "status": concept.status
    }

@router.put("/concepts/{id}/reassign")
def reassign_workflow_task(id: int, req: ReassignRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role_id != 1:
        raise HTTPException(status_code=403, detail="Only Admins can manually reassign tasks")
        
    concept = db.query(ConceptBrief).filter(ConceptBrief.id == id).first()
    if not concept or not concept.current_step_id:
        raise HTTPException(status_code=404, detail="Concept workflow not active")
        
    c_step = db.query(ConceptStep).filter(
        ConceptStep.concept_id == concept.id, 
        ConceptStep.step_id == concept.current_step_id,
        ConceptStep.status == "IN PROGRESS"
    ).first()
    
    if not c_step:
        raise HTTPException(status_code=400, detail="Current step is not in progress")
        
    # Find active assignment and update it
    assignment = db.query(StepAssignment).filter(
        StepAssignment.concept_step_id == c_step.id,
        StepAssignment.status == "PENDING"
    ).first()
    
    if not assignment:
        raise HTTPException(status_code=400, detail="No pending assignments available for reassignment")
        
    assignment.department_id = req.department_id
    assignment.user_id = req.user_id
    assignment.remarks = req.remarks or f"Reassigned by {current_user.first_name}"
    
    log = WorkflowLog(
        concept_id=concept.id,
        step_id=c_step.step_id,
        user_id=current_user.id,
        action="REASSIGN",
        remarks=f"Reassigned to Dept ID {req.department_id}"
    )
    db.add(log)
    db.commit()
    return {"message": "Task reassigned successfully"}
