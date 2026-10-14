import asyncio

from litellm import acompletion

from app.core.config import settings


async def main():
    response = await acompletion(
        model="openai/gpt-4o-mini",
        api_key=settings.OPENAI_API_KEY,
        messages=[
            {
                "role": "user",
                "content": "Reply with: OpenAI connection successful",
            }
        ],
        max_tokens=50,
    )

    print(response.choices[0].message.content)


if __name__ == "__main__":
    asyncio.run(main())
