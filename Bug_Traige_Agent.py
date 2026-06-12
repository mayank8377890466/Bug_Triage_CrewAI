"""QA Bug Triage Agents using JIRA tools."""

import os
import sys
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process, LLM
from jira_tools import JiraGetIssueTool, JiraSearchTool

load_dotenv()

# Get bug ID from command line or prompt
if len(sys.argv) > 1:
    bug_id = sys.argv[1]
else:
    bug_id = input("Enter JIRA issue key (e.g., KAN-6): ").strip()
    if not bug_id:
        bug_id = "KAN-6"

command_llm = LLM(
    model="llama-3.3-70b-versatile",
    api_key=os.getenv("GROQ_KEY"),
    base_url="https://api.groq.com/openai/v1",
)

jira_get_issue = JiraGetIssueTool()
jira_search = JiraSearchTool()

triage_agent = Agent(
    role="Bug Triage Analyst",
    goal=f"Fetch {bug_id} from JIRA and classify by severity, component, and priority.",
    backstory="Senior QA triage analyst with 10+ years classifying bugs.",
    llm=command_llm,
    tools=[jira_get_issue],
    verbose=True,
)

rca_agent = Agent(
    role="Root Cause Investigator",
    goal="Analyze the bug report and identify the root cause.",
    backstory="Forensic software engineer who traces bugs to root causes.",
    llm=command_llm,
    verbose=True,
)

test_agent = Agent(
    role="Test Recommendation Agent",
    goal="Recommend specific test cases to prevent reoccurrence.",
    backstory="Test architect who designs comprehensive test strategies.",
    llm=command_llm,
    verbose=True,
)

triage_task = Task(
    description=f"Use jira_get_issue with issue_key='{bug_id}' to fetch the bug. Classify by severity, component, and priority (P1-P5).",
    expected_output="Triage report: Bug ID, Summary, Severity, Component, Priority, and explanation.",
    agent=triage_agent,
)

rca_task = Task(
    description="Based on triage output, investigate root cause. Consider code changes, edge cases, env issues, and validation gaps.",
    expected_output="Root cause: 1-2 sentences, 2-4 contributing factors, and confidence (High/Medium/Low).",
    agent=rca_agent,
)

test_task = Task(
    description="Based on triage and RCA, recommend 5-7 test cases to verify the fix and prevent regressions.",
    expected_output="Numbered list of 5-7 test cases with title, type, and one-line description.",
    agent=test_agent,
)

crew = Crew(
    agents=[triage_agent, rca_agent, test_agent],
    tasks=[triage_task, rca_task, test_task],
    process=Process.sequential,
    verbose=True,
)

result = crew.kickoff()
print("\n" + "=" * 60)
print("FINAL RESULT:")
print("=" * 60)
print(result)
