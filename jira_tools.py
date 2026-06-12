"""JIRA Tools for CrewAI agents."""

import os
import requests
from crewai.tools import BaseTool
from dotenv import load_dotenv

load_dotenv()

JIRA_URL = "https://lucky1985mayankmishra.atlassian.net"
JIRA_EMAIL = os.getenv("JIRA_EMAIL")
JIRA_TOKEN = os.getenv("JIRA_API_TOKEN")


def _jira_get(api_path: str, params: dict = None) -> dict:
    r = requests.get(
        f"{JIRA_URL}{api_path}",
        auth=(JIRA_EMAIL, JIRA_TOKEN),
        params=params or {},
        headers={"Accept": "application/json"},
        timeout=15,
    )
    return r.json()


class JiraGetIssueTool(BaseTool):
    name: str = "jira_get_issue"
    description: str = "Fetch a JIRA issue by its key (e.g., KAN-6). Returns the bug title, ID, reporter, status, and description."

    def _run(self, issue_key: str = "KAN-6") -> str:
        data = _jira_get(f"/rest/api/3/issue/{issue_key}")
        if "errorMessages" in data:
            return f"Error: {data['errorMessages']}"

        fields = data.get("fields", {})
        desc_raw = fields.get("description") or {}
        desc_text = "No description"

        for block in desc_raw.get("content", []):
            if block.get("type") == "paragraph":
                for item in block.get("content", []):
                    if item.get("text"):
                        desc_text = item["text"]
                        break
                if desc_text != "No description":
                    break

        return f"""Bug Title: {fields.get('summary', 'N/A')}
Bug ID: {data.get('key', 'N/A')}
Reporter: {fields.get('reporter', {}).get('displayName', 'N/A')}
Status: {fields.get('status', {}).get('name', 'N/A')}

{desc_text}"""


class JiraSearchTool(BaseTool):
    name: str = "jira_search"
    description: str = "Search JIRA issues using JQL. Use queries like 'project=KAN' or 'assignee=currentUser()'."

    def _run(self, query: str = "order by created DESC") -> str:
        data = _jira_get("/rest/api/3/search/jql", {"jql": query, "maxResults": 10})
        if "errorMessages" in data:
            return f"Error: {data['errorMessages']}"

        issues = data.get("issues", [])
        if not issues:
            return "No issues found."

        lines = [f"- {i['key']}: {i['fields']['summary']} [{i['fields']['status']['name']}]" for i in issues]
        return f"Found {len(issues)} issues:\n" + "\n".join(lines)
