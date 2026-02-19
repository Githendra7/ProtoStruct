import json
from typing import Dict, Any, List
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_groq import ChatGroq
from app.core.config import settings
from app.agents.state import AgentState
from app.schemas.workflow_step import (
    DecompositionData, 
    MorphologyData, 
    RiskAnalysisData,
    FunctionComponent,
    RiskItem,
    MorphologicalRow,
    MorphologicalOption
)

# Initialize LLM
llm = ChatGroq(
    temperature=0.1, 
    model_name="llama-3.1-8b-instant", 
    api_key=settings.GROQ_API_KEY
)

def decomposition_node(state: AgentState) -> Dict[str, Any]:
    """
    Decomposes the product idea into abstract functions (verb-noun pairs).
    """
    idea = state["input_idea"]
    
    system_prompt = """You are a Functional Decomposition Agent.
    Input: Product idea / problem statement.
    Output: Abstract verb-noun functions.
    
    Rules:
    1. Use verb–noun format only (e.g., 'Transmit energy', 'Store liquid').
    2. No solutions (e.g., 'Use motor').
    3. No components (e.g., 'Battery').
    4. No materials (e.g., 'Steel').
    5. Maintain high abstraction.
    
    Example:
    Input: 'Washing Machine'
    Output: 'Contain water', 'Agitate clothes', 'Drain water', 'Control cycle'.
    """
    
    structured_llm = llm.with_structured_output(DecompositionData)
    try:
        response = structured_llm.invoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Product Idea: {idea}")
        ])
        return {"decomposition": response.dict(), "current_step": "decomposition"}
    except Exception as e:
        return {"compliance_errors": [str(e)], "is_compliant": False}

def morphology_node(state: AgentState) -> Dict[str, Any]:
    """
    Generates solution alternatives for each function.
    """
    if not state.get("decomposition"):
        return {"compliance_errors": ["No decomposition data found"], "is_compliant": False}
        
    decomposition = DecompositionData(**state["decomposition"])
    
    # Create a mapping of function text to function object for later reference if needed
    functions_list = [f"{f.verb} {f.noun}" for f in decomposition.functions]
    
    system_prompt = """You are a Morphological Analysis Agent.
    Input: List of abstract functions.
    Output: A Morphological Chart where each function has 3-5 distinct solution alternatives.
    
    Rules:
    1. For EACH input function, generate a row in the chart.
    2. Alternatives must be physically distinct ways to achieve the function (e.g., for 'Store Energy': 'Spring', 'Flywheel', 'Battery').
    3. Output must be valid JSON matching the Structure.
    
    Structure:
    {
      "rows": [
        {
          "function_id": "func_1",
          "function_name": "Verb Noun",
          "options": [
            {"id": "opt_1", "name": "Option Name", "description": "Brief explanation"}
          ]
        }
      ]
    }
    """
    
    structured_llm = llm.with_structured_output(MorphologyData)
    try:
        response = structured_llm.invoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Functions to analyze: {json.dumps(functions_list)}")
        ])
        
        # Post-processing to ensure alignment (LLM might hallucinate functions or miss some)
        # We can enforce that the rows match the input functions
        
        # For now, return what LLM gave, trusting valid schema
        return {"morphology": response.dict(), "current_step": "morphology"}
    except Exception as e:
        return {"compliance_errors": [str(e)], "is_compliant": False}

def risk_analysis_node(state: AgentState) -> Dict[str, Any]:
    """
    Identifies risks based on the morphological analysis (or just concept).
    """
    # For now, analyze risks based on the idea and functions, as full morphology selection isn't in state yet
    # But prompt says "Input: Morphological chart". 
    # Let's assume we analyze the *potential* risks of the functions and typical solutions.
    
    idea = state["input_idea"]
    decomposition = state.get("decomposition", {})
    
    system_prompt = """You are a Risk & Trade-off Analysis Agent.
    Input: Product concept and functions.
    Output: Structured risks.
    
    Risk categories: Technical, Cost, Manufacturability, Reliability, Safety, Integration.
    Each risk must include: Description, Severity (Low/Medium/High), Impact explanation.
    """
    
    structured_llm = llm.with_structured_output(RiskAnalysisData)
    try:
        response = structured_llm.invoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Product: {idea}. Functions: {decomposition}")
        ])
        return {"risks": response.dict(), "current_step": "risk_analysis"}
    except Exception as e:
        return {"compliance_errors": [str(e)], "is_compliant": False}

def compliance_node(state: AgentState) -> Dict[str, Any]:
    """
    Validates the output of the previous step.
    """
    step = state.get("current_step")
    errors = []
    
    if step == "decomposition":
        data = state.get("decomposition")
        if not data:
            errors.append("Missing decomposition data")
        else:
            decomp = DecompositionData(**data)
            for f in decomp.functions:
                if len(f.verb.split()) > 1: # Strict check
                     errors.append(f"Function '{f.verb} {f.noun}' verb is not single word")
                # Semantic check (simulated or LLM based)
                # For high strictness, we could call another LLM to verify abstraction.
    
    elif step == "morphology":
        data = state.get("morphology")
        if not data:
            errors.append("Missing morphology data")
        # Add checks for 1:N alternatives
    
    elif step == "risk_analysis":
        data = state.get("risks")
        if not data:
            errors.append("Missing risk data")
        else:
            risks = RiskAnalysisData(**data)
            for r in risks.risks:
                if r.severity not in ["Low", "Medium", "High"]:
                    errors.append(f"Invalid severity for risk: {r.description}")

    iterations = state.get("iterations", 0) + 1
    
    if errors:
        return {"compliance_errors": errors, "is_compliant": False, "iterations": iterations}
    else:
        return {"compliance_errors": [], "is_compliant": True, "iterations": iterations}
