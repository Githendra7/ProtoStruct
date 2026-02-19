from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Union
from uuid import UUID
from datetime import datetime
from app.models.workflow_step import StepType, StepStatus

# --- Step Data Models ---

class FunctionComponent(BaseModel):
    id: str
    verb: str
    noun: str
    description: Optional[str] = None

    @validator('verb')
    def validate_verb(cls, v):
        if len(v.split()) > 1:
            raise ValueError('Verb must be a single word is preferred, or very short phrase')
        return v

class DecompositionData(BaseModel):
    functions: List[FunctionComponent]

class MorphologicalOption(BaseModel):
    id: str
    name: str
    description: Optional[str] = None

class MorphologicalRow(BaseModel):
    function_id: str
    function_name: str
    options: List[MorphologicalOption]

class MorphologyData(BaseModel):
    rows: List[MorphologicalRow]

class RiskItem(BaseModel):
    id: str
    category: str # Technical, Cost, etc.
    description: str
    severity: str # Low, Medium, High
    impact: str
    mitigation: Optional[str] = None

class RiskAnalysisData(BaseModel):
    risks: List[RiskItem]

class ReportData(BaseModel):
    overview: str
    decomposition: Optional[DecompositionData] = None
    morphology: Optional[MorphologyData] = None
    risks: Optional[RiskAnalysisData] = None

# --- Workflow Step Schemas ---

class WorkflowStepBase(BaseModel):
    step_type: StepType
    status: StepStatus = StepStatus.PENDING
    data: Optional[Dict] = {} 

class WorkflowStepCreate(WorkflowStepBase):
    project_id: UUID

class WorkflowStepUpdate(BaseModel):
    status: Optional[StepStatus] = None
    data: Optional[Dict] = None

class WorkflowStepResponse(WorkflowStepBase):
    id: UUID
    project_id: UUID
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
