from urllib.parse import quote_plus


def build_placeholder_image_url(product_name: str) -> str:
    label = quote_plus(product_name.strip() or "Product Image")
    # Uses Pollinations AI free image generation service with prompt
    return f"https://image.pollinations.ai/prompt/{label}?width=512&height=512&nologo=true"
