import json
import os
from dotenv import load_dotenv
from openai import OpenAI

# ✅ Load environment variables from .env
load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    raise RuntimeError(
        "OPENAI_API_KEY not found. Make sure it exists in your .env file."
    )

client = OpenAI(api_key=api_key)

MODEL = "gpt-4o-mini"
TEMPERATURE = 0.2


def run_llm(system_prompt: str, user_payload: dict, fallback: dict) -> dict:
    """
    Calls OpenAI LLM safely and returns JSON output.
    Falls back to deterministic response if anything fails.
    """
    try:
        response = client.chat.completions.create(
            model=MODEL,
            temperature=TEMPERATURE,
            messages=[
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": json.dumps(user_payload, ensure_ascii=False)
                }
            ]
        )

        content = response.choices[0].message.content
        parsed = json.loads(content)

        if not isinstance(parsed, dict):
            return fallback

        return parsed

    except Exception as e:
        print("LLM ERROR:", e)
        return fallback
