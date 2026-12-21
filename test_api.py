import asyncio

from api_client import make_request


async def main():
    data = await make_request(
        "/search.json",
        params={
            "q": "Brandon Sanderson",
            "limit": 3,
            "fields": "key,title,author_name,first_publish_year",
        },
    )

    print(data)


if __name__ == "__main__":
    asyncio.run(main())