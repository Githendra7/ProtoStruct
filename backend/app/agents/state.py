from typing import TypedDict, List, Dict, Optional, Any
from app.schemas.workflow_step import DecompositionData, MorphologyData, RiskAnalysisData

class AgentState(TypedDict):
    input_idea: str
    decomposition: Optional[Dict] = None # Stores DecompositionData as dict
    morphology: Optional[Dict] = None    # Stores MorphologyData as dict
    risks: Optional[Dict] = None         # Stores RiskAnalysisData as dict
    current_step: str
    compliance_errors: List[str]
    is_compliant: bool
    iterations: int
