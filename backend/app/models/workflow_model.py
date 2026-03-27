from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
import datetime
from app.database.database import Base

class WorkflowStep(Base):
    __tablename__ = "workflow_steps"
    id = Column(Integer, primary_key=True, index=True)
    step_name = Column(String(100), unique=True, index=True)
    step_order = Column(Integer, unique=True, index=True)
    is_parallel = Column(Boolean, default=False)
    expected_days = Column(Integer, default=5)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
class StepDepartment(Base):
    __tablename__ = "step_departments"
    id = Column(Integer, primary_key=True, index=True)
    step_id = Column(Integer, ForeignKey("workflow_steps.id"))
    department_id = Column(Integer, ForeignKey("departments.id"))
    is_mandatory = Column(Boolean, default=True)
    sequence_order = Column(Integer, nullable=True)
    
class ConceptBrief(Base):
    __tablename__ = "concept_briefs"
    id = Column(Integer, primary_key=True, index=True)
    create_type = Column(String(100))
    name = Column(String(200), index=True)
    description = Column(Text, nullable=True)
    brand_id = Column(Integer, ForeignKey("brands.id"))
    category_id = Column(Integer, ForeignKey("categories.id"))
    target_group_id = Column(Integer, ForeignKey("target_groups.id"))
    rd_brief = Column(Text, nullable=True)
    pdd_brief = Column(Text, nullable=True)
    mfg_brief = Column(Text, nullable=True)
    file_path = Column(String(255), nullable=True)
    file_id = Column(Integer, nullable=True)
    status = Column(String(50), default="PENDING") # PENDING, APPROVED, REJECTED, PUSHBACK
    current_step_id = Column(Integer, ForeignKey("workflow_steps.id"), nullable=True)
    created_by_id = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

class ConceptStep(Base):
    __tablename__ = "concept_steps"
    id = Column(Integer, primary_key=True, index=True)
    concept_id = Column(Integer, ForeignKey("concept_briefs.id"))
    step_id = Column(Integer, ForeignKey("workflow_steps.id"))
    status = Column(String(50), default="PENDING")
    started_at = Column(DateTime, default=datetime.datetime.utcnow)
    expected_completion_date = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)

class StepAssignment(Base):
    __tablename__ = "step_assignments"
    id = Column(Integer, primary_key=True, index=True)
    concept_step_id = Column(Integer, ForeignKey("concept_steps.id"))
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    department_id = Column(Integer, ForeignKey("departments.id"))
    status = Column(String(50), default="PENDING")
    remarks = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

class WorkflowLog(Base):
    __tablename__ = "workflow_logs"
    id = Column(Integer, primary_key=True, index=True)
    concept_id = Column(Integer, ForeignKey("concept_briefs.id"))
    step_id = Column(Integer, ForeignKey("workflow_steps.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    action = Column(String(50)) # APPROVE, REJECT, PUSHBACK, HOLD, SUBMIT
    from_step = Column(Integer, nullable=True)
    to_step = Column(Integer, nullable=True)
    remarks = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
