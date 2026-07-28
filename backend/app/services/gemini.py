import base64

import httpx

from app.core.config import get_settings


class GeminiError(RuntimeError):
    pass


async def generate_image_prompt(product_name: str, product_description: str, image_bytes: bytes, mime_type: str) -> str:
    settings = get_settings()
    image_part = {
        "inline_data": {
            "mime_type": mime_type,
            "data": base64.b64encode(image_bytes).decode("utf-8"),
        }
    }
    prompt_text = (
        "Create a concise image-generation prompt for a product image. "
        "Return only the prompt text. Include the product name, key product attributes, visual style, lighting, composition, and background."
        f" Product name: {product_name}. Product description: {product_description}."
    )
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt_text},
                    image_part,
                ]
            }
        ]
    }
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={settings.gemini_api_key}"
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(url, json=payload)
    if response.status_code >= 400:
        raise GeminiError(f"Gemini request failed with status {response.status_code}")
    data = response.json()
    candidates = data.get("candidates", [])
    if not candidates:
        raise GeminiError("Gemini returned no candidates")
    parts = candidates[0].get("content", {}).get("parts", [])
    texts = [part.get("text", "").strip() for part in parts if part.get("text")]
    prompt = " ".join(texts).strip()
    if not prompt:
        raise GeminiError("Gemini returned an empty prompt")
    return prompt
