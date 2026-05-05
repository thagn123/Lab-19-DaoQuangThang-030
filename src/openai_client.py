import json
from openai import OpenAI, AsyncOpenAI
from src.config import settings
from src.utils.logger import setup_logger

logger = setup_logger(__name__)
client = OpenAI(api_key=settings.openai_api_key)
async_client = AsyncOpenAI(api_key=settings.openai_api_key)

def generate_text(prompt: str, system_prompt: str = "You are a helpful assistant.", temperature: float = 0.0) -> str:
    """Gọi LLM trả về text thường."""
    try:
        response = client.chat.completions.create(
            model=settings.model_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            temperature=temperature
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"Lỗi khi generate_text: {e}")
        return ""

def generate_json(prompt: str, system_prompt: str = "You are a helpful assistant that outputs JSON.", temperature: float = 0.0) -> dict:
    """Gọi LLM và ép buộc trả về JSON format an toàn."""
    try:
        response = client.chat.completions.create(
            model=settings.model_name,
            response_format={ "type": "json_object" },
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            temperature=temperature
        )
        content = response.choices[0].message.content
        return json.loads(content)
    except Exception as e:
        logger.error(f"Lỗi khi generate_json: {e}")
        return {}

async def agenerate_json(prompt: str, system_prompt: str = "You are a helpful assistant that outputs JSON.", temperature: float = 0.0) -> dict:
    """Gọi LLM Async và ép buộc trả về JSON format an toàn."""
    try:
        response = await async_client.chat.completions.create(
            model=settings.model_name,
            response_format={ "type": "json_object" },
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            temperature=temperature
        )
        content = response.choices[0].message.content
        return json.loads(content)
    except Exception as e:
        logger.error(f"Lỗi khi agenerate_json: {e}")
        return {}
