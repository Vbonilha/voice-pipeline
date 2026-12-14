import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

_DEFAULT_INSTRUCTION = (
    "Rewrite the following text to sound natural when spoken aloud. "
    "Remove markdown formatting, expand abbreviations, and keep it concise."
)


def preprocess(text: str, config: dict) -> str:
    response = _client.chat.completions.create(
        model=config.get("model", "gpt-4o-mini"),
        messages=[
            {"role": "system", "content": config.get("instruction", _DEFAULT_INSTRUCTION)},
            {"role": "user", "content": text},
        ],
        max_tokens=1024,
    )
    return response.choices[0].message.content.strip()
