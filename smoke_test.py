"""Manual smoke test for the Open Library API integration.

Run with:
    uv run smoke_test.py

This script tests the API independently of the MCP server.
"""

import asyncio
import json

from api_client import make_request


async def main():
    """Retrieve sample books and display the API response."""

    print("Testing Open Library API...\n")

    data = await make_request(
        "/search.json",
        params={
            "q": "Brandon Sanderson",
            "limit": 3,
            "fields": "key,title,author_name,first_publish_year",
        },
    )

    print(json.dumps(data, indent=2, ensure_ascii=False))
    print("\nAPI request completed successfully.")


if __name__ == "__main__":
    asyncio.run(main())
