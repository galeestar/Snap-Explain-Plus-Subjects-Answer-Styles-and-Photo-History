import base64
import io
import re
import config
from openai import OpenAI
from PIL import Image

GROQ_URL = "https://groq.com"
VISION_MODEL = getattr(config, "VISION_MODEL", "qwen/qwen3.8-27b")
SAFETY_MODEL = "openai/gpt-oss-safeguard-20b"

BLOCKED = [
    "kill", "weapon", "gun", "bomb", "drugs",
    "suicide", "self-harm", "nude", "naked", "gore"
]
BLOCKED_PATTERN = r"\b(" + "|".join(BLOCKED) + r")"

TUTOR = (
    "You are a friendly tutor for students aged 8 to 16. Look at the picture and answer the question "
    "simply, step by step. If the picture or question is not suitable for children, say you cannot help with it."
)


def get_client():
    key = getattr(config, "GROQ_API_KEY", "")
    if not key or key == "YOUR_GROQ_API_KEY":
        return None
    return OpenAI(api_key=key, base_url=GROQ_URL)


def is_safe(question: str):
    """Layer 1: quick word list. Layer 2: Groq safety model. Returns (ok, reason)."""
    if re.search(BLOCKED_PATTERN, question.lower()):
        return False, "it uses a blocked word"
    client = get_client()
    if client is None:
        return True, "word list only (no key yet)"
    try:
        r = client.chat.completions.create(
            model=SAFETY_MODEL,
            max_tokens=400,
            reasoning_effort="low",
            messages=[
                {
                    "role": "system",
                    "content": "You check questions from children in a learning app. "
                    "Reply SAFE or UNSAFE, then a short reason.",
                },
                {"role": "user", "content": question},
            ],
        )
        verdict = (r.choices[0].message.content or "").strip()
        if verdict.upper().startswith("SAFE"):
            return True, "safe"
        return False, "the safety model did not mark it SAFE"
    except Exception:
        return True, "word list only (safety model busy)"


def shrink(image_bytes: bytes, max_side: int = 1024) -> str:
    """Resize photo to max_side px and encode as base64 JPEG."""
    im = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    im.thumbnail((max_side, max_side))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=85)
    return base64.b64encode(buf.getvalue()).decode()


def explain_image(image_bytes: bytes, question: str, tutor: str = TUTOR, max_tokens: int = 700):
    """Single-turn image explanation. Returns (answer, error)."""
    history = [{"role": "user", "content": question}]
    return chat_with_image(image_bytes, history, tutor=tutor, max_tokens=max_tokens)


def chat_with_image(image_bytes: bytes, chat_history: list, tutor: str = TUTOR, max_tokens: int = 700):
    """Multi-turn vision chat. Returns (answer, error)."""
    client = get_client()
    if client is None:
        return None, "Error: GROQ_API_KEY missing. Paste your Groq key into the .env file."

    try:
        photo = shrink(image_bytes)
    except Exception:
        return None, "❌ This file could not be read as a photo. Try a PNG or JPG."

    api_messages = [{"role": "system", "content": tutor}]

    for idx, msg in enumerate(chat_history):
        if idx == 0 and msg["role"] == "user":
            api_messages.append({
                "role": "user",
                "content": [
                    {"type": "text", "text": msg["content"]},
                    {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + photo}},
                ],
            })
        else:
            api_messages.append({"role": msg["role"], "content": msg["content"]})

    try:
        r = client.chat.completions.create(
            model=VISION_MODEL,
            max_tokens=max_tokens,
            temperature=0.3,
            messages=api_messages,
        )
        answer = r.choices[0].message.content
        if answer and answer.strip():
            return answer, None
        return None, "No answer came back. Please try again."
    except Exception as e:
        if "429" in str(e):
            return None, "⏳ The free model is busy (too many requests). Wait a minute and try again."
        return None, f"Error while reading the photo: {type(e).__name__}: {str(e)[:200]}"
