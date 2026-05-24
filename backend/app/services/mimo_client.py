from openai import OpenAI
from app.core.config import settings
from app.core.token_tracker import tracker, TokenUsage


class MiMoClient:
    def __init__(self):
        self.client = OpenAI(
            api_key=settings.MIMO_API_KEY,
            base_url=settings.MIMO_BASE_URL,
        )
        self.model = settings.MIMO_MODEL

    async def analyze(
        self,
        system_prompt: str,
        user_prompt: str,
        agent_name: str = "unknown",
        chain: str = "unknown",
        operation: str = "analyze",
        temperature: float = 0.3,
        max_tokens: int = 4096,
    ) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature,
            max_tokens=max_tokens,
        )

        usage = response.usage
        if usage:
            tracker.record(TokenUsage(
                prompt_tokens=usage.prompt_tokens,
                completion_tokens=usage.completion_tokens,
                total_tokens=usage.total_tokens,
                agent=agent_name,
                chain=chain,
                operation=operation,
            ))

        return response.choices[0].message.content or ""

    async def multi_turn(
        self,
        messages: list,
        agent_name: str = "unknown",
        chain: str = "unknown",
        operation: str = "multi_turn",
        temperature: float = 0.3,
        max_tokens: int = 4096,
    ) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )

        usage = response.usage
        if usage:
            tracker.record(TokenUsage(
                prompt_tokens=usage.prompt_tokens,
                completion_tokens=usage.completion_tokens,
                total_tokens=usage.total_tokens,
                agent=agent_name,
                chain=chain,
                operation=operation,
            ))

        return response.choices[0].message.content or ""


mimo_client = MiMoClient()
