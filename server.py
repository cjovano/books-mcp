import re
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from api_client import make_request

mcp = MCPServer("books-mcp")

@mcp.tool()
async def search_books(
    query: str,
    limit: int = 5,
) -> list[dict]:
    """Search Open Library for books by title, author or subject."""

    if not query.strip():
        raise ToolError("Search query cannot be empty.")

    if not 1 <= limit <= 20:
        raise ToolError("Limit must be between 1 and 20.")

    try:
        data = await make_request(
            "/search.json",
            params={
                "q": query,
                "limit": limit,
                "fields": "key,title,author_name,first_publish_year",
            },
        )
    except Exception as e:
        raise ToolError("Unable to search Open Library.") from e

    books = []

    for book in data.get("docs", []):
        books.append({
            "work_id": book.get("key", "").split("/")[-1],
            "title": book.get("title", "Unknown"),
            "authors": book.get("author_name", []),
            "published": book.get("first_publish_year"),
        })

    return books

@mcp.tool()
async def get_book_details(work_id: str) -> dict:
    """Retrieve detailed information about an Open Library book."""

    work_id = work_id.strip().removeprefix("/works/")

    if not re.fullmatch(r"OL\d+W", work_id):
        raise ToolError("Invalid Open Library work ID.")

    try:
        data = await make_request(
            f"/works/{work_id}.json"
        )
    except Exception as e:
        raise ToolError("Unable to retrieve book details.") from e

    description = data.get("description", "Not available")

    if isinstance(description, dict):
        description = description.get("value", "Not available")

    return {
        "work_id": work_id,
        "title": data.get("title", "Unknown"),
        "description": description,
        "subjects": data.get("subjects", [])[:15],
        "url": f"https://openlibrary.org/works/{work_id}",
    }

@mcp.prompt()
def create_reading_list(
    genre: str,
    number_of_books: int = 5,
    preferences: str = "No specific preferences",
) -> str:
    """Create a personalized reading list."""

    return f"""
    Create a personalized reading list based on:

    Genre: {genre}
    Number of books: {number_of_books}
    Reader preferences: {preferences}

    Instructions:
    1. Use search_books to find relevant books.
    2. Use get_book_details to retrieve additional information.
    3. Select books that best match the reader's preferences.
    4. For each book, provide:
       - Title and author
       - Publication year, if available
       - Spoiler-free description
       - Reason for recommending it
       - Open Library link

    Do not invent book information.
    Clearly indicate any missing information.
    """

@mcp.prompt()
def compare_books(book1: str, book2: str) -> str:
    """Compare two books without revealing spoilers."""

    return f"""
    Compare the following books:

    Book 1: {book1}
    Book 2: {book2}

    Instructions:
    1. Use search_books to identify both books.
    2. Use get_book_details to retrieve their information.
    3. Compare them in a table covering:
       - Author
       - Publication year
       - Genre
       - Premise
       - Main themes
       - Similarities and differences
       - Ideal reader

    Finish with a recommendation about which book
    to read first and why.

    Avoid spoilers and do not invent missing information.
    Distinguish catalogue facts from your own interpretation.
    """



if __name__ == "__main__":
    mcp.run(transport="stdio")