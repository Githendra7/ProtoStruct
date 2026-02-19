from langgraph.graph import StateGraph, END
from app.agents.state import AgentState
from app.agents.nodes import (
    decomposition_node, 
    morphology_node, 
    risk_analysis_node, 
    compliance_node
)

def route_compliance(state: AgentState):
    step = state.get("current_step")
    iterations = state.get("iterations", 0) + 1
    state["iterations"] = iterations # Update state? No, StateGraph nodes return dict. This function is conditional edge, it receives state but cannot mutate it easily without returning.
    # Conditional edge logic based on state.
    # To MUTATE iterations, we should do it in the NODE. Let's do it in compliance_node.
    
    if state.get("is_compliant"):
        return END
    
    if iterations > 3:
        # Prevent infinite loop
        return END # Or handle as failure? For now, end and return error
    
    return step

def router(state: AgentState):
    return state.get("current_step")

workflow = StateGraph(AgentState)

# Add nodes
workflow.add_node("decomposition", decomposition_node)
workflow.add_node("morphology", morphology_node)
workflow.add_node("risk_analysis", risk_analysis_node)
workflow.add_node("compliance", compliance_node)

# Define edges
# Workflow nodes always go to compliance check first
workflow.add_edge("decomposition", "compliance")
workflow.add_edge("morphology", "compliance")
workflow.add_edge("risk_analysis", "compliance")

# Compliance Conditional Routing
workflow.add_conditional_edges(
    "compliance",
    route_compliance,
    {
        "decomposition": "decomposition",
        "morphology": "morphology",
        "risk_analysis": "risk_analysis",
        END: END
    }
)

# Entry Point Routing
workflow.set_conditional_entry_point(
    router,
    {
        "decomposition": "decomposition",
        "morphology": "morphology",
        "risk_analysis": "risk_analysis"
    }
)

app_graph = workflow.compile()
