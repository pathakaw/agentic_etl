import os
import git
from mcp.server.fastmcp import FastMCP

# Initialize MCP Server
mcp = FastMCP("Git-Server")

@mcp.tool()
def git_status(repo_path: str) -> str:
    """Get the status of a git repository.
    
    Args:
        repo_path: The absolute path to the git repository.
    """
    try:
        repo = git.Repo(repo_path)
        return repo.git.status()
    except Exception as e:
        return f"Error: {str(e)}"

@mcp.tool()
def git_clone(repo_url: str, dest_path: str) -> str:
    """Clone a git repository to a destination path.
    
    Args:
        repo_url: The URL of the repository to clone.
        dest_path: The destination directory path.
    """
    try:
        git.Repo.clone_from(repo_url, dest_path)
        return f"Successfully cloned {repo_url} to {dest_path}"
    except Exception as e:
        return f"Error: {str(e)}"

@mcp.tool()
def git_pull(repo_path: str) -> str:
    """Pull the latest changes from the remote repository.
    
    Args:
        repo_path: The absolute path to the git repository.
    """
    try:
        repo = git.Repo(repo_path)
        origin = repo.remotes.origin
        origin.pull()
        return "Successfully pulled latest changes"
    except Exception as e:
        return f"Error: {str(e)}"

@mcp.tool()
def git_commit(repo_path: str, message: str) -> str:
    """Add all changes and commit them with a message.
    
    Args:
        repo_path: The absolute path to the git repository.
        message: The commit message.
    """
    try:
        repo = git.Repo(repo_path)
        repo.git.add(A=True)
        repo.index.commit(message)
        return f"Successfully committed changes with message: {message}"
    except Exception as e:
        return f"Error: {str(e)}"

@mcp.tool()
def git_push(repo_path: str) -> str:
    """Push the local commits to the remote repository.
    
    Args:
        repo_path: The absolute path to the git repository.
    """
    try:
        repo = git.Repo(repo_path)
        origin = repo.remotes.origin
        origin.push()
        return "Successfully pushed changes"
    except Exception as e:
        return f"Error: {str(e)}"

if __name__ == "__main__":
    mcp.run()
