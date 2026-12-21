# 📚 Book Discovery MCP Server

A beginner-friendly Model Context Protocol (MCP) server for book discovery, powered by Python and the Open Library API.

This project demonstrates how to connect an AI assistant to an external REST API using MCP tools and reusable prompts.

![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)
![MCP](https://img.shields.io/badge/Protocol-MCP-blue)
![uv](https://img.shields.io/badge/Package_Manager-uv-purple)
![License](https://img.shields.io/badge/License-MIT-green)

## Overview

I created this project as part of my journey into MCP development, with the goal of making the technology more approachable for developers who are just getting started.

Rather than building a complex application, this project focuses on the fundamental concepts behind connecting AI assistants to external data sources.

The server allows an MCP-compatible AI assistant to search for books, retrieve detailed information, create personalized reading lists and compare books without spoilers.

## Features

- Search books by title, author or subject.
- Retrieve book descriptions and catalogue information.
- Generate personalized reading recommendations.
- Compare books using reusable MCP prompts.
- Connect to a real external REST API.
- Handle invalid inputs and API errors.
- Return structured data to AI clients.
- Run locally without an API key.

## Demo

### MCP Inspector

![MCP Inspector Demo](docs/images/inspector-demo.png)

### Claude Desktop

![Claude Desktop Demo](docs/images/claude-demo.png)


## Architecture

```mermaid
flowchart TD
    A["User"] --> B["AI Assistant / Claude Desktop"]
    B <-->|MCP over stdio| C["Book Discovery MCP Server"]

    subgraph MCP["MCP Server"]
        C --> D["Tools"]
        C --> E["Prompts"]
        D --> F["search_books"]
        D --> G["get_book_details"]
        E --> H["create_reading_list"]
        E --> I["compare_books"]
        F --> J["API Client"]
        G --> J
    end

    J <-->|HTTPS / JSON| K["Open Library API"]
```

The MCP server acts as an integration layer between the AI assistant and the Open Library API.

The tools retrieve external information, while the prompts provide reusable instructions that guide the AI assistant in using that information.

## Prerequisites

Before getting started, make sure you have:

| Requirement | Purpose |
|---|---|
| Python 3.12 or later | Programming language |
| uv | Python package and environment management |
| Git | Version control |
| Node.js and npm | Required for MCP Inspector |
| Claude Desktop | Optional AI client |
| VS Code | Recommended code editor |

Useful resources:

- [Python](https://www.python.org/)
- [uv Installation Guide](https://docs.astral.sh/uv/getting-started/installation/)
- [Git](https://git-scm.com/)
- [Node.js](https://nodejs.org/)
- [Claude Desktop](https://claude.ai/download)
- [VS Code](https://code.visualstudio.com/)

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/cjovano/books-mcp.git
cd books-mcp
```

### 2. Install dependencies

```bash
uv sync
```

uv automatically creates a virtual environment and installs the project dependencies.

You do not need to activate the virtual environment manually when using `uv run`.

### 3. Configure your contact email

The Open Library API does not require an API key for the endpoints used in this project.

However, applications should identify themselves when making requests.

Set the following environment variable using your own contact email.

Windows PowerShell:

```powershell
$env:OPEN_LIBRARY_CONTACT_EMAIL = "your-email@example.com"
```

macOS or Linux:

```bash
export OPEN_LIBRARY_CONTACT_EMAIL="your-email@example.com"
```

The `.env.example` file documents the supported environment variable. The application does not automatically load `.env` files.

Never commit your personal configuration or credentials.

### 4. Verify the API connection

```bash
uv run smoke_test.py
```

This script retrieves sample book information directly from Open Library without involving MCP.

If successful, it displays a formatted JSON response.

## Project Structure

```text
books-mcp/
├── server.py
├── api_client.py
├── smoke_test.py
├── pyproject.toml
├── uv.lock
├── .python-version
├── .env.example
├── .gitignore
├── .gitattributes
├── README.md
└── LICENSE
```

| File | Description |
|---|---|
| `server.py` | MCP server, tools and prompts |
| `api_client.py` | HTTP requests and API configuration |
| `smoke_test.py` | Standalone API connectivity test |
| `pyproject.toml` | Project metadata and dependencies |
| `uv.lock` | Locked dependency versions |
| `.python-version` | Project Python version |
| `.env.example` | Example environment configuration |
| `.gitignore` | Files excluded from version control |
| `.gitattributes` | Consistent line endings across platforms |

## Available MCP Tools

Tools allow an AI assistant to execute functions and retrieve information.

### search_books

Searches the Open Library catalogue by title, author or subject.

| Parameter | Type | Required | Default |
|---|---|---|---|
| query | string | Yes | — |
| limit | integer | No | 5 |

The result limit must be between 1 and 20.

Example input:

```json
{
  "query": "Brandon Sanderson",
  "limit": 3
}
```

The tool returns:

- Open Library work ID.
- Book title.
- Authors.
- First publication year, when available.

### get_book_details

Retrieves detailed information about a specific book using its Open Library work ID.

| Parameter | Type | Required |
|---|---|---|
| work_id | string | Yes |

Example input:

```json
{
  "work_id": "COPY_WORK_ID_FROM_SEARCH"
}
```

The tool returns:

- Work ID.
- Book title.
- Description, when available.
- Subjects.
- Open Library catalogue URL.

The work ID can be obtained from the `search_books` tool.

## Available MCP Prompts

MCP prompts are reusable instruction templates that guide the AI assistant.

Unlike tools, these prompts do not directly execute API requests.

### create_reading_list

Generates instructions for creating a personalized reading list.

| Parameter | Description | Default |
|---|---|---|
| genre | Preferred book genre | Required |
| number_of_books | Number of recommendations | 5 |
| preferences | Additional reading preferences | No specific preferences |

Example:

```text
Genre: Fantasy
Number of books: 5
Preferences: Strong world-building and complex characters
```

The prompt instructs the AI assistant to retrieve relevant books and prepare personalized, spoiler-free recommendations.

### compare_books

Generates instructions for comparing two books.

| Parameter | Description |
|---|---|
| book1 | First book title |
| book2 | Second book title |

Example:

```text
Book 1: Mistborn
Book 2: Red Rising
```

The comparison covers authors, publication years, genres, premises, themes and suitability for different readers.

## Understanding the Implementation

### MCP Server Initialization

The server is initialized using the Python MCP SDK.

```python
from mcp.server import MCPServer

mcp = MCPServer("books-mcp")
```

### Registering a Tool

The `@mcp.tool()` decorator exposes a Python function as an MCP tool.

```python
@mcp.tool()
async def search_books(
    query: str,
    limit: int = 5,
) -> list[dict]:
    ...
```

The function signature defines the tool parameters, while the docstring helps the AI client understand its purpose.

### Registering a Prompt

The `@mcp.prompt()` decorator exposes a reusable prompt template.

```python
@mcp.prompt()
def compare_books(book1: str, book2: str) -> str:
    ...
```

### External API Integration

The API client uses asynchronous HTTP requests through `httpx2`.

The following Open Library endpoints are used:

| Endpoint | Purpose |
|---|---|
| `/search.json` | Search for books |
| `/works/{work_id}.json` | Retrieve book details |

The API client is separated from the MCP server so that HTTP communication can be tested independently.

### Structured Output

Instead of returning the entire API response, the server extracts the fields relevant to the AI assistant.

This reduces unnecessary information and makes tool responses easier to interpret.

### Error Handling

The server validates input parameters before making external requests.

API failures are converted into meaningful MCP tool errors using `ToolError`.

## Testing with MCP Inspector

MCP Inspector allows you to test the server without connecting it to an AI assistant.

From the project directory, run:

```bash
uv run mcp dev server.py
```

Open the Inspector interface and connect to the server.

### Test the tools

Navigate to Tools and list the available tools.

Try the following scenarios:

| Tool | Input | Expected result |
|---|---|---|
| search_books | Jane Eyre | Matching books |
| search_books | Brandon Sanderson | Books by the author |
| search_books | Empty query | Controlled error |
| search_books | Limit of 100 | Controlled error |
| get_book_details | Valid work ID | Book details |
| get_book_details | Invalid work ID | Controlled error |

When using individual input fields, enter the parameter values separately. Use the JSON editing mode if you want to provide a complete JSON object.

### Test the prompts

Navigate to Prompts and list the available prompts.

Select a prompt and provide its required parameters.

Inspector displays the generated prompt instructions. It does not execute the complete AI workflow.

## Claude Desktop Integration

The server can be connected to Claude Desktop as a local MCP server using stdio transport.

### 1. Locate your configuration file

The configuration file is called:

```text
claude_desktop_config.json
```

Common locations include:

Windows:

```text
%APPDATA%\Claude\claude_desktop_config.json
```

Some Windows packaged installations use a configuration directory under:

```text
%LOCALAPPDATA%\Claude-Data\
```

macOS:

```text
~/Library/Application Support/Claude/claude_desktop_config.json
```

The exact location may depend on the installed Claude Desktop version.

### 2. Configure the MCP server

Add the following entry to the configuration file:

```json
{
  "mcpServers": {
    "books-mcp": {
      "command": "uv",
      "args": [
        "--directory",
        "/absolute/path/to/books-mcp",
        "run",
        "server.py"
      ],
      "env": {
        "OPEN_LIBRARY_CONTACT_EMAIL": "your-email@example.com"
      }
    }
  }
}
```

Replace the example directory with the absolute path to your local project.

On Windows, forward slashes can be used in JSON paths.

If Claude cannot locate `uv`, replace the command with the absolute path to the uv executable.

To find it on Windows:

```powershell
(Get-Command uv).Source
```

On macOS or Linux:

```bash
which uv
```

If you already have MCP servers configured, add the new server to the existing `mcpServers` object instead of replacing the entire configuration.

### 3. Restart Claude Desktop

Close Claude Desktop completely and reopen it.

Verify that the Book Discovery MCP server is connected and that its tools are available.

## Example Use Cases

Once connected, try asking your AI assistant:

### Book Discovery

> Use the Book Discovery MCP server to find five books by Brandon Sanderson.

### Book Details

> Find Jane Eyre and retrieve its detailed description and subjects.

### Personalized Recommendations

> I enjoyed Mistborn and Tress of the Emerald Sea. Recommend five fantasy books with strong world-building using the Book Discovery MCP tools.

### Book Comparison

> Compare Mistborn and Red Rising without spoilers using the Open Library catalogue.

These examples demonstrate how an AI assistant can combine multiple MCP tool calls to complete a task.

## Limitations

This project is intended for educational purposes.

- Open Library metadata may be incomplete.
- Recommendations are generated by the AI assistant.
- The server does not maintain a persistent reading list.
- The server does not download or provide full book content.
- API availability and usage limits are controlled by Open Library.
- The implementation is designed for local, low-volume usage.
- Testing is currently performed manually through the smoke test, MCP Inspector and Claude Desktop.

## Resources

- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Python MCP SDK](https://github.com/modelcontextprotocol/python-sdk)
- [MCP Inspector](https://github.com/modelcontextprotocol/inspector)
- [Open Library API](https://openlibrary.org/developers/api)
- [Open Library Search API](https://openlibrary.org/dev/docs/api/search)
- [uv Documentation](https://docs.astral.sh/uv/)

## License

This project is licensed under the MIT License.

See the [LICENSE](LICENSE) file for details.

## Acknowledgements

This project uses the Model Context Protocol Python SDK and the Open Library API, maintained by the Internet Archive.

Built as a hands-on learning project to explore how AI assistants can interact with external systems through MCP.

---

If you are learning MCP development, feel free to explore, fork and extend this project.
