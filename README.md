# Mini Agent Orchestrator

A small multi-agent orchestration pipeline built in Python, using a Supervisor
pattern to route a research goal through three specialized agents. Built as a
self-imposed 30-minute challenge to learn the core mechanics of agent
orchestration from first principles, without a framework.

## Architecture

```
Goal --> Supervisor --> Researcher --> Analyst --> Writer --> Final Report
```

- **Supervisor** — coordinates the pipeline, passes state between agents, and
  logs each routing decision and hand-off (decision trace).
- **Researcher** — calls the Tavily search API to gather information on the
  goal, then uses Claude to synthesize raw search results into structured
  findings.
- **Analyst** — takes the Researcher's findings and extracts the most
  important, actionable points, prioritizing and condensing rather than
  re-summarizing.
- **Writer** — takes the Analyst's points and produces a final, coherent
  report addressing the original goal.

Each agent is a distinct Claude API call with its own role-specific system
prompt; only the Researcher has an external tool (Tavily search). The
Supervisor is what makes this orchestration rather than a single chained
prompt: it owns the control flow and produces an inspectable trace of what
each agent received and returned.

## Example trace

```
[SUPERVISOR] Goal received: What are the current best practices for RAG pipelines?
[SUPERVISOR] Routing to Researcher...
[SUPERVISOR] Researcher returned 2693 chars.
[SUPERVISOR] Routing to Analyst...
[SUPERVISOR] Analyst returned 1396 chars.
[SUPERVISOR] Routing to Writer...
[SUPERVISOR] Writer complete. Pipeline done.
```

## Stack

- Python
- [Anthropic Claude API](https://www.anthropic.com/) — reasoning/generation for all three agents
- [Tavily API](https://tavily.com/) — web search for the Researcher agent
- `python-dotenv` — environment variable management

## Setup

```bash
git clone <your-repo-url>
cd mini-agent-orchestrator
python -m venv venv
source venv/bin/activate   # venv\Scripts\activate on Windows
pip install anthropic tavily-python python-dotenv
```

Create a `.env` file in the project root:

```
ANTHROPIC_API_KEY=your_key_here
TAVILY_API_KEY=your_key_here
```

## Usage

```bash
python orchestrate.py
```

Edit the `goal` variable in the `__main__` block to try a different research
question.

## What this demonstrates

- Multi-agent orchestration built from scratch (no framework), showing the
  underlying mechanics that frameworks like LangGraph/CrewAI abstract over
- Role-based agent design with distinct system prompts per agent
- Tool-calling (external API) integrated into an agent's reasoning step
- Decision/state tracing across a multi-step pipeline

## Next steps

- Upgrade the Supervisor from a fixed pipeline to a dynamic router that
  decides which agents to call based on the goal
- Add retry/error handling per agent
- Add an evaluation step to score the final report against the goal