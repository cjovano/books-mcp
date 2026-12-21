import asyncio
import os
from typing import Any

import httpx2

BASE_URL = "https://openlibrary.org"

CONTACT_EMAIL = os.getenv("OPEN_LIBRARY_CONTACT_EMAIL", "")

HEADERS = {
    "User-Agent": f"BooksMCP/0.1 ({CONTACT_EMAIL})",
    "Accept": "application/json",
}

request_lock = asyncio.Lock()


async def make_request(
    endpoint: str,
    params: dict[str, Any] | None = None,
) -> dict[str, Any]:

    async with request_lock:
        async with httpx2.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{BASE_URL}{endpoint}",
                    params=params,
                    headers=HEADERS,
                    timeout=30.0,
                )

                response.raise_for_status()
                return response.json()

            finally:
                await asyncio.sleep(1)