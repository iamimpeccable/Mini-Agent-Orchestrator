import os
from dotenv import load_dotenv
from tavily import TavilyClient
import anthropic

load_dotenv()

tavily_client = TavilyClient(api_key = os.environ["TAVILY_API_KEY"])
claude_client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])


def researcher_agent(goal: str) -> str:
    #1. Search the web for raw material
    search_results = tavily_client.search(query=goal, max_results=5)

    # 2. Flatten results into plain text Claude can read
    raw_findings = ""
    for r in search_results["results"]:
        raw_findings += f"- {r['title']}: {r['content']}\n"

    # 3. Ask Claude to synthesize the raw findings into a summary
    response = claude_client.messages.create(
        model="claude-haiku-5-5", 
        max_tokens = 1024,
        system="You are a research agent. Summarize the following search results into a clear, factual set of key findings relevant to the user's goal. Do not add commentary, just the findings.",
        messages=[
            {"role": "user", "content": f"Goal: {goal}\n\nSearch results:\n{raw_findings}"}

        ],
    )

    return extract_text(response)

def analyst_agent(goal: str, research_findings: str) -> str:
    response = claude_client.messages.create(
        model = "claude-haiku-5-5",
        max_tokens=512,
        system = (
            "You are an analyst agent. Given research findings, extract the "
            "3-5 most important, actionable points relevant to the goal. "
            "Be selective and prioritize — do not just re-summarize everything. "
            "Output as a short numbered list."  
        ),
        messages=[
            {"role": "user", "content": f"Goal: {goal}\n\nResearch findings:\n{research_findings}"}
        ],
    )
    return extract_text(response)



def writer_agent(goal: str, analysis_points: str) -> str:
    response = claude_client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=1024,
        system=(
            "You are a writer agent. Given a goal and a set of prioritized "
            "analysis points, write a clear, well-organized final report "
            "that directly addresses the goal. Use natural prose with light "
            "structure (headers/bullets only where they genuinely help). "
            "Do not just restate the points verbatim — synthesize them into "
            "a coherent narrative."
        ),
        messages=[
            {"role": "user", "content": f"Goal: {goal}\n\nAnalysis points:\n{analysis_points}"}
        ],
    )
    return extract_text(response)


def supervisor(goal: str) -> str:
    print(f"\n[SUPERVISOR] Goal received: {goal}")

    print("[SUPERVISOR] Routing to Researcher...")
    research = researcher_agent(goal)
    print(f"[SUPERVISOR] Researcher returned {len(research)} chars.")

    print("[SUPERVISOR] Routing to Analyst...")
    analysis = analyst_agent(goal, research)
    print(f"[SUPERVISOR] Analyst returned {len(analysis)} chars.")

    print("[SUPERVISOR] Routing to Writer...")
    final_report = writer_agent(goal, analysis)
    print("[SUPERVISOR] Writer complete. Pipeline done.\n")

    return final_report


def extract_text(response) -> str:
    for block in response.content:
        if block.type == "text":
            return block.text
    return ""



if __name__ == "__main__":
    goal = "What are the current best practices for RAG pipelines?"
    final_report = supervisor(goal)
    print("=== FINAL REPORT ===")
    print(final_report)