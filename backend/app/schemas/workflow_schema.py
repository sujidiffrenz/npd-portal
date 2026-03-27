from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime

class ConceptBriefBase(BaseModel):
    create_type: str
    name: str
    description: Optional[str] = None
    brand_id: int
    category_id: int
    target_group_id: int
    rd_brief: Optional[str] = None
    pdd_brief: Optional[str] = None
    mfg_brief: Optional[str] = None
    file_path: Optional[str] = None
    file_id: Optional[int] = None
    current_step_id: Optional[int] = None

class ConceptBriefCreate(ConceptBriefBase):
    pass

class ConceptBriefUpdate(BaseModel):
    create_type: Optional[str] = None
    name: Optional[str] = None
    description: Optional[str] = None
    brand_id: Optional[int] = None
    category_id: Optional[int] = None
    target_group_id: Optional[int] = None
    rd_brief: Optional[str] = None
    pdd_brief: Optional[str] = None
    mfg_brief: Optional[str] = None
    file_path: Optional[str] = None
    file_id: Optional[int] = None

class ConceptBriefStatusUpdate(BaseModel):
    status: str

class ConceptBriefResponse(ConceptBriefBase):
    id: int
    status: str
    created_by_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class WorkflowStepBase(BaseModel):
    step_name: str
    step_order: int
    is_parallel: Optional[bool] = False

class WorkflowStepCreate(WorkflowStepBase):
    department_ids: List[int]

class WorkflowStepResponse(WorkflowStepBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

class WorkflowActionRequest(BaseModel):
    action: str
    remarks: Optional[str] = None
    pushback_step_id: Optional[int] = None # Used when action is PUSHBACK

class WorkflowStatusResponse(BaseModel):
    concept_id: int
    current_step_id: Optional[int]
    current_step_name: Optional[str]
    status: str

class PendingUserResponse(BaseModel):
    user_id: int
    username: str
    email: str
    department_id: int
    step_assignment_id: int

class WorkflowLogResponse(BaseModel):
    id: int
    concept_id: int
    step_id: int
    user_id: int
    action: str
    from_step: Optional[int]
    to_step: Optional[int]
    remarks: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True
