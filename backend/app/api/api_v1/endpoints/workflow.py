from typing import Any, Dict
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.workflow_step import WorkflowStep, StepType, StepStatus
from app.schemas.workflow_step import WorkflowStepResponse, WorkflowStepUpdate
from app.agents.graph import app_graph
from app.agents.state import AgentState

router = APIRouter()

@router.get("/{step_id}", response_model=WorkflowStepResponse)
def read_workflow_step(step_id: UUID, db: Session = Depends(get_db)):
    step = db.query(WorkflowStep).filter(WorkflowStep.id == step_id).first()
    if not step:
        raise HTTPException(status_code=404, detail="Step not found")
    return step

@router.post("/{step_id}/trigger", response_model=WorkflowStepResponse)
async def trigger_workflow_step(step_id: UUID, input_data: Dict[str, Any] = {}, db: Session = Depends(get_db)):
    step = db.query(WorkflowStep).filter(WorkflowStep.id == step_id).first()
    if not step:
        raise HTTPException(status_code=404, detail="Step not found")
    
    # 1. Prepare State
    # Fetch project or other steps if needed
    # For simplicity, we assume the input_data contains what's needed or we fetch it.
    
    initial_state = AgentState(
        input_idea="",
        current_step=step.step_type.value,
        compliance_errors=[],
        is_compliant=False,
        iterations=0
    )
    
    # Load context based on step type
    if step.step_type == StepType.IDEA_INPUT:
        # Just save the input
        step.data = input_data
        step.status = StepStatus.COMPLETED
        db.commit()
        return step

    elif step.step_type == StepType.DECOMPOSITION:
        # Need idea input
        idea_step = db.query(WorkflowStep).filter(
            WorkflowStep.project_id == step.project_id,
            WorkflowStep.step_type == StepType.IDEA_INPUT
        ).first()
        if not idea_step or not idea_step.data.get("description"):
             raise HTTPException(status_code=400, detail="Idea input required")
        initial_state["input_idea"] = idea_step.data.get("description")
        
    elif step.step_type == StepType.MORPHOLOGY:
        # Need decomposition
        decomp_step = db.query(WorkflowStep).filter(
            WorkflowStep.project_id == step.project_id,
            WorkflowStep.step_type == StepType.DECOMPOSITION
        ).first()
        if not decomp_step or not decomp_step.data:
             raise HTTPException(status_code=400, detail="Decomposition required")
        initial_state["decomposition"] = decomp_step.data # Data is already the decomposition dict
        
    elif step.step_type == StepType.RISK_ANALYSIS:
        # Need idea + decomposition + morphology (optional but preferred)
        idea_step = db.query(WorkflowStep).filter(WorkflowStep.project_id == step.project_id, WorkflowStep.step_type == StepType.IDEA_INPUT).first()
        decomp_step = db.query(WorkflowStep).filter(WorkflowStep.project_id == step.project_id, WorkflowStep.step_type == StepType.DECOMPOSITION).first()
        
        initial_state["input_idea"] = idea_step.data.get("description")
        initial_state["decomposition"] = decomp_step.data

    elif step.step_type == StepType.REPORT:
        # Aggregate all data
        idea_step = db.query(WorkflowStep).filter(WorkflowStep.project_id == step.project_id, WorkflowStep.step_type == StepType.IDEA_INPUT).first()
        decomp_step = db.query(WorkflowStep).filter(WorkflowStep.project_id == step.project_id, WorkflowStep.step_type == StepType.DECOMPOSITION).first()
        morph_step = db.query(WorkflowStep).filter(WorkflowStep.project_id == step.project_id, WorkflowStep.step_type == StepType.MORPHOLOGY).first()
        risk_step = db.query(WorkflowStep).filter(WorkflowStep.project_id == step.project_id, WorkflowStep.step_type == StepType.RISK_ANALYSIS).first()

        report_data = {
            "overview": idea_step.data.get("description") if idea_step and idea_step.data else "",
            "decomposition": decomp_step.data if decomp_step else None,
            "morphology": morph_step.data if morph_step else None,
            "risks": risk_step.data if risk_step else None
        }
        
        step.data = {"report": report_data}
        step.status = StepStatus.COMPLETED
        db.commit()
        return step

    # 2. Run Graph
    step.status = StepStatus.IN_PROGRESS
    db.commit()
    
    try:
        # We target the specific node for the step
        # decomposition -> decomposition
        # morphology -> morphology
        # risk -> risk_analysis
        
        entry_point = "decomposition"
        if step.step_type == StepType.MORPHOLOGY:
            entry_point = "morphology"
        elif step.step_type == StepType.RISK_ANALYSIS:
            entry_point = "risk_analysis"
            
        # config = {"configurable": {"thread_id": str(step.id)}} # If using checkpointing
        
        # Run graph
        # Note: We need to use `invoke` or `stream`. Invoke behaves synchronously here for simplicity.
        # We start at the entry point.
        
        # langgraph's compile() returns a Runnable.
        # We can use specific starting node if we modify the graph payload or use specific config?
        # Standard StateGraph runs from entry point. 
        # But we added logic in 'route_compliance' that might loop back.
        # To start at a specific node, can we? 
        # Yes, we can pass message history or just state.
        # But the graph has a fixed entry point 'decomposition'.
        # I need to change graph.py to dynamically choose entry or define subgraphs.
        # OR I can just have the graph check state["current_step"] in a router node first?
        # Actually, simpler: define the graph to have a router at start.
        
        # For now, let's assume I modify graph.py to route based on 'current_step' at start.
        # See below for fix.
        
        result = app_graph.invoke(initial_state)
        
        # 3. Update DB
        if result.get("is_compliant"):
            if step.step_type == StepType.DECOMPOSITION:
                step.data = result.get("decomposition")
            elif step.step_type == StepType.MORPHOLOGY:
                step.data = result.get("morphology")
            elif step.step_type == StepType.RISK_ANALYSIS:
                step.data = result.get("risks")
            
            step.status = StepStatus.COMPLETED
        else:
            step.data = {"errors": result.get("compliance_errors")}
            step.status = StepStatus.FAILED

    except Exception as e:
        step.status = StepStatus.FAILED
        step.data = {"error": str(e)}
        
    db.commit()
    return step
