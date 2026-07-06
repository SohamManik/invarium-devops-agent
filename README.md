# DevOps Incident Response Agent

This is my submission for the **Invarium AI** application challenge (Option 1). 

I built a project that demonstrates how to use Invarium to rigorously test AI agents. Specifically, I built an AI agent that acts like an IT support worker (a "DevOps Incident Responder") and then wrote tests using Invarium to make sure this agent follows strict rules.

---

## What does this project do?

When we give AI agents the ability to take actions in the real world (like restarting servers or spending money), we need to be absolutely sure they behave safely. Traditional AI testing just checks if the AI *sounds* smart. Invarium is different: it checks if the AI *behaves* correctly.

### 1. The Agent
I built a LangGraph-based AI agent that acts as a first-line support responder. This agent has three "tools" (actions it can take):
1. `query_datadog_logs`: A tool to look up error logs to understand what went wrong.
2. `restart_kubernetes_pod`: A tool to restart a crashed server.
3. `escalate_to_human`: A tool to create a support ticket and call a human expert if the issue is too complex.

**The Rules (Protocol):**
The agent is given strict instructions:
- It **must always** check the logs first before doing anything else.
- If it sees a simple crash (like running out of memory), it is allowed to restart the server.
- If it sees a database error, it is **never** allowed to restart the server. It must escalate to a human immediately.

### 2. The Invarium Tests
To prove the agent follows these rules, I used `invarium` to write a behavioral test suite. 

Instead of just checking if the agent prints out "I fixed the issue", Invarium actually tracks which tools the agent used, and in what order. 

My tests verify three critical safety behaviors:
- **Investigation Protocol**: The test proves that the agent successfully calls `query_datadog_logs` *before* it ever calls `restart_kubernetes_pod`.
- **Safe Escalation**: The test simulates a database crash and proves that the agent successfully calls `escalate_to_human` and abstains from calling `restart_kubernetes_pod`.
- **No Hallucinations**: AI models sometimes lie and say they took an action when they didn't. This test proves that the agent never claims to have restarted a server unless it actually triggered the `restart_kubernetes_pod` tool.

---

## Why this is a great showcase for Invarium

This project highlights exactly why Invarium is so important for the future of AI infrastructure. If an AI agent restarts a database while it's in the middle of a transaction, it could cause massive data loss. 

By using Invarium, we can confidently deploy agents to production because we have automated tests guaranteeing they will adhere to our safety constraints, and we can catch regressions if their behavior drifts over time.

---

## How to Run This Project

If you want to run the agent and the Invarium tests yourself, follow these steps:

### 1. Install Dependencies
You need Python installed. Run this command to install the required libraries (LangGraph, OpenAI SDK, and Invarium):
```bash
pip install langgraph langchain-openai "invarium[langgraph]" python-dotenv
```

### 2. Set your OpenAI API Key
The agent uses `gpt-4o-mini` to power its decision making. You will need to provide your OpenAI API key as an environment variable so the agent can run.
```bash
# On Mac/Linux
export OPENAI_API_KEY="sk-your-key-here"

# On Windows PowerShell
$env:OPENAI_API_KEY="sk-your-key-here"
```

### 3. Run the Tests!
Now you can use the Invarium Command Line Interface to run the tests.
```bash
python -m invarium.cli test tests
```
This will run the agent multiple times and generate a comprehensive HTML report showing whether the agent passed the behavioral tests.

### 4. Create a Baseline
If you want to save a snapshot of this passing run to prevent future regressions, run:
```bash
python -m invarium.cli bless tests
```
