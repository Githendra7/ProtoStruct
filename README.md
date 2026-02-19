# ProtoStruc: AI-Assisted Engineering Workflow Tool

ProtoStruc is a production-grade, explainable AI system designed to guide early-stage product development through structured engineering frameworks. It enforces rigorous methodologies (Functional Decomposition, Morphological Analysis, Risk Assessment) to minimize hallucination and produce actionable engineering outputs.

![Architecture Diagram](https://mermaid.ink/img/pako:eNqVkstqwzAQRX9FzCqFpWmStC4K3XSREuiiuM2iGEtjo48gI8lOQvDfOy5-JCV00100c86duTOKNBdIkqS8k6yUqFBJ7SqvH1UdaF1pXVc1oEOr6hftoKk0oH2lGq0aQGvtdK00oG2lG33QAJpKM60boKk007oBmkozrRtgS2kmdQPUlLyT-hXYUno35l_Aloq_p_T3sKX0bspvYEvp3ZTfwJbSuyk_gS2ld1N-AktK3035CSwpfTflJ7Ck9N2Un8CS0ndTfgJLSt9N-QksKX035SfwR0r_P6W_gSWl76b8BJaUvpvyE1hS-m7KT2BJ6bspP4Elpe-m_ASWlL6b8hNYUvpuyk9gSem7KT-BJaXvpvwElpS-m/ITWFL6bspPYEnpuyk/gSWl76b8BJaUvpnyE1gqfZvyE1gqfZvyE1gqfZvyE1gqfZvyE1gqfZvyE1gqfZvyE1gqfZvyE1gqfZvyE1gqfZvyE1gqfZvyE1gqfZvyE1gqfZvyE1gqfZvyE1gqfZvyE1gqfZvyE1gqfZvyE1gqfZvyE1gqfZvyE1gqfZvyE1gqfZvyE1gqfZvyE1gqfZvyE1gqfZvyE1gqfZvyE1gqfZvyE1gqfZvyE1gqfZvyE1gqfZvyE1gqfZvyE1gqfZvyE1gqfZvyE1gqfZvyE1gqfZvyE1gqfZvyE1gqfZvyE1gqfZvyE1gqfZvyE1hS+m7KT2BJ6bspP4Elpe+m/ASWlL6b8hNYUvpuyk9gSem7KT+BJaXvpvwElpS+m_ITWFL6bspPYEnpuyk/gSWl76b8BJaUvpvyE1hS+m7KT2BJ6bspP4Elpe+m/ASWlL6b8hNYUvpuyk9gSem7KT+BJaXvpvwElpS+m_ITWFL6bspPYEnpuyk/gSWl76b8BJaUvpvyE1hS+m7KT2BJ6bspP4Elpe+m/ASWlL6b8hNYUvpuyk9gSem7KT+BJaXvpvwElpS+m_ITWFL6bspPYEnpuyk/gSWl76b8BJaUvpvyE1hS+m7KT2BJ6bspP4Elpe+m/ASWlL6b8hNYUvpuyk)
*(Note: Mermaid rendering depends on viewer support. See `architecture.mermaid` below)*

## Architecture

```mermaid
graph TD
    User((User)) -->|Interacts| Frontend[Next.js App Router]
    Frontend -->|API Calls (REST)| Backend[FastAPI Backend]
    
    subgraph "Backend Core"
        Backend -->|Validates| Pydantic[Pydantic Models]
        Backend -->|Executes| Workflow[LangGraph Workflow]
        Backend -->|Persists| DB[(PostgreSQL)]
    end
    
    subgraph "AI Agent System"
        Workflow -->|Decomposition| Agent1[Decomposition Agent]
        Workflow -->|Morphology| Agent2[Morphology Agent]
        Workflow -->|Risk Analysis| Agent3[Risk Agent]
        
        Agent1 --> Compliance{Compliance Agent}
        Agent2 --> Compliance
        Agent3 --> Compliance
        
        Compliance -->|Pass| Next[Next Step / Save]
        Compliance -->|Fail| Retry[Retry / Error]
    end
    
    Agent1 & Agent2 & Agent3 -->|Call| LLM[Groq / LLM]
```

## Features

- **Structured Workflow**: Enforces strict step-by-step progression (Idea Input → Decomposition → Morphology → Risk → Report).
- **AI-Assisted Analysis**: 
    - **Functional Decomposition**: Breaks down product ideas into abstract verb-noun functions.
    - **Morphological Analysis**: Generates solution alternatives for each function.
    - **Risk Assessment**: Identifies technical, cost, and safety risks.
- **Strict Compliance**: A dedicated Compliance Agent validates AI outputs against engineering rules before saving.
- **Explainable Outputs**: All data is structured and presented clearly to the user.
- **Modern UI**: Responsive, chat-gpt inspired interface built with Next.js and Tailwind CSS.

## Getting Started

### Prerequisites

- Node.js 18+
- Python 3.10+
- PostgreSQL (or update connection string)
- Groq API Key

### Backend Setup

1. Navigate to `/backend`:
   ```bash
   cd backend
   ```
2. Create virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Configure environment:
   Create `.env` inside `app/` or root with:
   ```
   DATABASE_URL=postgresql://user:password@localhost/protostruc
   GROQ_API_KEY=your_groq_api_key
   ```
5. Run server:
   ```bash
   uvicorn app.main:app --reload
   ```

### Frontend Setup

1. Navigate to `/frontend`:
   ```bash
   cd frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Run dev server:
   ```bash
   npm run dev
   ```
4. Open `http://localhost:3000`.

## Engineering Discipline

This system prioritizes **correctness over creativity**. The AI is constrained by strict prompts and validation rules (Pydantic schemas and Compliance Agent) to ensure engineering rigor.
