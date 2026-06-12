"""JIRA MCP Server - Exposes JIRA API operations as MCP tools via FastMCP stdio."""
import os
from dotenv import load_dotenv
import requests
from mcp.server.fastmcp import FastMCP

load_dotenv()

mcp = FastMCP("JIRA")

JIRA_URL = "https://lucky1985mayankmishra.atlassian.net"
JIRA_EMAIL = os.getenv("JIRA_EMAIL")
JIRA_TOKEN = os.getenv("JIRA_API_TOKEN")


@mcp.tool()
def get_issue(issue_key: str) -> str:
    """Fetch a JIRA issue by its key (e.g., KAN-6). Returns summary, description, reporter, and status.

    Args:
        issue_key: The JIRA issue key, like KAN-6 or PROJ-123
    """
    url = f"{JIRA_URL}/rest/api/3/issue/{issue_key}"
    r = requests.get(
        url,
        auth=(JIRA_EMAIL, JIRA_TOKEN),
        headers={"Accept": "application/json"},
        timeout=15,
    )
    if r.status_code != 200:
        return f"Error {r.status_code}: {r.json().get('errorMessages', [r.text])}"

    data = r.json()
    fields = data.get("fields", {})
    description_raw = fields.get("description", {})
    desc_text = "No description"

    if description_raw:
        for block in description_raw.get("content", []):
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


@mcp.tool()
def search_issues(jql: str = "order by created DESC", max_results: int = 10) -> str:
    """Search for JIRA issues using JQL.

    Args:
        jql: JQL query string, e.g. 'project=KAN' or 'assignee=currentUser()'
        max_results: Maximum number of results to return (default 10)
    """
    url = f"{JIRA_URL}/rest/api/3/search/jql"
    params = {"jql": jql, "maxResults": max_results}
    r = requests.get(
        url,
        auth=(JIRA_EMAIL, JIRA_TOKEN),
        params=params,
        headers={"Accept": "application/json"},
        timeout=15,
    )
    if r.status_code != 200:
        return f"Error {r.status_code}: {r.json().get('errorMessages', [r.text])}"

    data = r.json()
    issues = data.get("issues", [])
    if not issues:
        return "No issues found."

    lines = []
    for i in issues:
        key = i.get("key", "?")
        fields = i.get("fields", {})
        summary = fields.get("summary", "??")
        status = fields.get("status", {}).get("name", "?")
        lines.append(f"- {key}: {summary} [{status}]")

    return f"Found {len(issues)} issues:\n" + "\n".join(lines)


if __name__ == "__main__":
    mcp.run(transport="stdio")
