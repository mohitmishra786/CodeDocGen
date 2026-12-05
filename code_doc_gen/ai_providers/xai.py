"""xAI Grok provider.

Uses the OpenAI Python SDK against the OpenAI-compatible chat completions
API. This is not Groq (api.groq.com). Base URL, Bearer auth, and the default
model id grok-4.7 are the ones named on docs.x.ai.
"""

from typing import Optional, Union, List
from .base import AIProvider

try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

DEFAULT_BASE_URL = "https://api.x.ai/v1"
DEFAULT_MODEL = "grok-4.7"


class XAIProvider(AIProvider):
    def __init__(
        self,
        api_key: str,
        model: Union[str, List[str], None] = None,
        base_url: str = DEFAULT_BASE_URL,
    ):
        super().__init__(api_key, model)
        self.base_url = base_url or DEFAULT_BASE_URL
        self.client = None
        if OPENAI_AVAILABLE and self.api_key:
            try:
                self.client = openai.OpenAI(api_key=self.api_key, base_url=self.base_url)
            except Exception as e:
                self.logger.warning(f"Failed to initialize xAI client: {e}")

        if not self.model:
            self.models = [DEFAULT_MODEL]
        elif isinstance(self.model, str):
            self.models = [self.model]
        else:
            self.models = self.model

    def is_available(self) -> bool:
        return OPENAI_AVAILABLE and bool(self.api_key) and self.client is not None

    def generate_documentation(
        self, prompt: str, max_tokens: int = 500, temperature: float = 0.3
    ) -> Optional[str]:
        if not self.is_available() or self.client is None or not self.models:
            return None

        for model in self.models:
            try:
                response = self.client.chat.completions.create(
                    model=model,
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=max_tokens,
                    temperature=temperature,
                )
                if response.choices:
                    content = response.choices[0].message.content
                    return content.strip() if content else None
            except Exception as e:
                self.logger.warning(f"xAI model {model} failed: {e}")
                continue

        return None
