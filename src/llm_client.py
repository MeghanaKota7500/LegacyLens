from groq import Groq
from src.config import GROQ_API_KEY, MODEL_SMART, MODEL_FAST, validate_config


class LLMClient:

    def __init__(self):
        validate_config()
        self.client = Groq(api_key=GROQ_API_KEY)

    def _call(self, model: str, system: str, user: str, temperature: float = 0.2) -> str:
        
        response = self.client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=temperature,
        )
        return response.choices[0].message.content

    def smart(self, system: str, user: str, temperature: float = 0.2) -> str:
        return self._call(MODEL_SMART, system, user, temperature)

    def fast(self, system: str, user: str, temperature: float = 0.2) -> str:
        return self._call(MODEL_FAST, system, user, temperature)
