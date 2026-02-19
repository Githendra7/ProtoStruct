from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.project import Project, ProjectStatus
from app.schemas.project import ProjectCreate, ProjectResponse, ProjectUpdate
from app.models.workflow_step import WorkflowStep, StepType
from app.schemas.workflow_step import WorkflowStepResponse

router = APIRouter()

@router.post("/", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(project_in: ProjectCreate, db: Session = Depends(get_db)):
    project = Project(**project_in.dict())
    db.add(project)
    db.commit()
    db.refresh(project)

    # Initialize workflow steps
    steps = [
        WorkflowStep(
            project_id=project.id, 
            step_type=StepType.IDEA_INPUT, 
            status="completed" if project.description else "pending",
            data={"description": project.description} if project.description else {}
        ),
        WorkflowStep(project_id=project.id, step_type=StepType.DECOMPOSITION, status="pending"),
        WorkflowStep(project_id=project.id, step_type=StepType.MORPHOLOGY, status="pending"),
        WorkflowStep(project_id=project.id, step_type=StepType.RISK_ANALYSIS, status="pending"),
        WorkflowStep(project_id=project.id, step_type=StepType.REPORT, status="pending"),
    ]
    db.add_all(steps)
    db.commit()
    
    return project

@router.get("/", response_model=List[ProjectResponse])
def read_projects(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    projects = db.query(Project).offset(skip).limit(limit).all()
    return projects

@router.get("/{project_id}", response_model=ProjectResponse)
def read_project(project_id: UUID, db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project

@router.put("/{project_id}", response_model=ProjectResponse)
def update_project(project_id: UUID, project_in: ProjectUpdate, db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    update_data = project_in.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(project, field, value)
    
    db.add(project)
    db.commit()
    db.refresh(project)
    return project

@router.get("/{project_id}/steps", response_model=List[WorkflowStepResponse])
def read_project_steps(project_id: UUID, db: Session = Depends(get_db)):
    steps = db.query(WorkflowStep).filter(WorkflowStep.project_id == project_id).order_by(WorkflowStep.created_at).all()
    # Ensure order matches logical flow if created_at is identical (it shouldn't be due to bulk add, but safe to sort by step_type enum if needed, or rely on creation order which is usually reliable)
    # Actually, bulk insert doesn't guarantee order in some DBs, but usually fine.
    # Logic order: Idea -> Decomp -> Morph -> Risk -> Report
    # We can sort in python if needed.
    
    order = {StepType.IDEA_INPUT: 0, StepType.DECOMPOSITION: 1, StepType.MORPHOLOGY: 2, StepType.RISK_ANALYSIS: 3, StepType.REPORT: 4}
    steps.sort(key=lambda x: order.get(x.step_type, 99))
    
    return steps
