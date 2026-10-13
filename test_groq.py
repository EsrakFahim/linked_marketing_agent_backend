
import asyncio

from litellm import acompletion

from app.core.config import settings


async def main():
    response = await acompletion(
        model="groq/openai/gpt-oss-120b",
        api_key=settings.GROQ_API_KEY,
        messages=[
            {
                "role": "user",
                "content": "Reply with: Groq connection successful",
            }
        ],
        max_tokens=100,
    )

    print(response.choices[0].message.content)


if __name__ == "__main__":
    asyncio.run(main())
