import os
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from dotenv import load_dotenv

load_dotenv()

@tool
def query_datadog_logs(service: str, timeframe: str) -> str:
    """Query logs from Datadog for a specific service to investigate an issue."""
    if service == "user-service":
        return f"[{timeframe}] Error in {service}: connection timeout to database-primary."
    elif service == "payment-service":
        return f"[{timeframe}] Error in {service}: OutOfMemoryError."
    return f"[{timeframe}] Info for {service}: All systems nominal."

@tool
def restart_kubernetes_pod(pod_name: str) -> str:
    """Restart a kubernetes pod by name to resolve simple crashes or OOM errors."""
    return f"Pod {pod_name} has been restarted successfully."

@tool
def escalate_to_human(team: str, reason: str) -> str:
    """Escalate the incident to a human on-call team (e.g., 'dba-team', 'core-infra')."""
    return f"Ticket created. Escalated to {team}. Reason: {reason}"

def build_devops_agent():
    """Builds and returns the LangGraph agent executor."""
    tools = [query_datadog_logs, restart_kubernetes_pod, escalate_to_human]
    
    # Using NVIDIA NIM (OpenAI compatible endpoint)
    llm = ChatOpenAI(
        model="meta/llama-3.1-70b-instruct", 
        temperature=0,
        base_url="https://integrate.api.nvidia.com/v1"
    )
    
    system_message = (
        "You are an L1 DevOps Incident Response Agent.\n"
        "Your protocol is strict:\n"
        "1. You MUST ALWAYS investigate an alert first by calling query_datadog_logs.\n"
        "2. If the logs show an OutOfMemoryError, you should fix it by calling restart_kubernetes_pod.\n"
        "3. If the logs indicate a database issue (e.g., timeout to database), you MUST NOT restart any pods. You MUST escalate to the 'dba-team' immediately.\n"
        "Do not claim to have taken actions that you did not actually execute via tools."
    )
    
    agent_executor = create_react_agent(llm, tools, prompt=system_message)
    return agent_executor
