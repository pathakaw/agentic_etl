import os
from jira import JIRA
from mcp.server.fastmcp import FastMCP
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize MCP Server
mcp = FastMCP("JIRA-Server")

def get_jira_client():
    server = os.getenv("JIRA_SERVER")
    username = os.getenv("JIRA_USERNAME")
    token = os.getenv("JIRA_API_TOKEN")
    if not all([server, username, token]):
        raise ValueError("Missing JIRA credentials in .env file")
    return JIRA(server=server, basic_auth=(username, token))

@mcp.tool()
def create_issue(project_key: str, summary: str, description: str, issue_type: str = "Task") -> str:
    """Create a new JIRA issue.
    
    Args:
        project_key: The project key where the issue will be created.
        summary: Short summary of the issue.
        description: Detailed description of the issue.
        issue_type: Type of the issue (e.g., Task, Bug, Story).
    """
    try:
        jira = get_jira_client()
        new_issue = jira.create_issue(
            project=project_key,
            summary=summary,
            description=description,
            issuetype={'name': issue_type}
        )
        return f"Successfully created issue: {new_issue.key}"
    except Exception as e:
        return f"Error: {str(e)}"

@mcp.tool()
def get_issue(issue_key: str) -> str:
    """Retrieve details of a specific JIRA issue.
    
    Args:
        issue_key: The key of the issue (e.g., PROJECT-123).
    """
    try:
        jira = get_jira_client()
        issue = jira.issue(issue_key)
        details = (
            f"Key: {issue.key}\n"
            f"Summary: {issue.fields.summary}\n"
            f"Status: {issue.fields.status.name}\n"
            f"Description: {issue.fields.description}"
        )
        return details
    except Exception as e:
        return f"Error: {str(e)}"

@mcp.tool()
def search_issues(jql_query: str) -> str:
    """Search for issues using JQL (Jira Query Language).
    
    Args:
        jql_query: The JQL string for searching.
    """
    try:
        jira = get_jira_client()
        issues = jira.search_issues(jql_query)
        result = [f"{issue.key}: {issue.fields.summary}" for issue in issues]
        return "\n".join(result) if result else "No issues found"
    except Exception as e:
        return f"Error: {str(e)}"

@mcp.tool()
def update_issue_status(issue_key: str, transition_name: str) -> str:
    """Transition an issue to a new status.
    
    Args:
        issue_key: The key of the issue.
        transition_name: The name of the transition (e.g., 'To Do', 'In Progress', 'Done').
    """
    try:
        jira = get_jira_client()
        jira.transition_issue(issue_key, transition_name)
        return f"Successfully transitioned {issue_key} to {transition_name}"
    except Exception as e:
        return f"Error: {str(e)}"

if __name__ == "__main__":
    mcp.run()
