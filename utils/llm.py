"""
LawDecode AI - LLM Integration Module
Updated: Removed decommissioned models (mixtral, gemma2)
Working models as of 2025: llama-3.3-70b-versatile, llama-3.1-8b-instant
"""

import os
import httpx
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

# ============================================================
# ✅ ONLY WORKING GROQ MODELS (Verified 2025)
# ============================================================
AVAILABLE_MODELS = {
    "⚡ LLaMA 3.3 70B (Best Quality)": "llama-3.3-70b-versatile",
    "🚀 LLaMA 3.1 8B (Fastest)":      "llama-3.1-8b-instant",
}

# ✅ Default — best for legal analysis
DEFAULT_MODEL = "llama-3.3-70b-versatile"


def get_api_key() -> str:
    """Retrieve Groq API key from environment."""
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        try:
            import streamlit as st
            api_key = st.secrets["GROQ_API_KEY"]
        except Exception:
            pass

    if not api_key:
        raise ValueError(
            "GROQ_API_KEY not found! "
            "Add it to your .env file: GROQ_API_KEY=your_key_here\n"
            "Get a free key at: https://console.groq.com"
        )
    return api_key


def get_groq_client() -> Groq:
    """
    Initialize Groq client with a clean httpx client.
    Avoids the 'proxies' argument bug in newer httpx versions.
    """
    api_key = get_api_key()

    http_client = httpx.Client(
        timeout=httpx.Timeout(
            connect=10.0,
            read=120.0,
            write=10.0,
            pool=10.0
        ),
        follow_redirects=True
    )

    return Groq(api_key=api_key, http_client=http_client)


def generate_response(
    system_prompt: str,
    user_message: str,
    chat_history: list = None,
    model: str = None,
    temperature: float = 0.3,
    max_tokens: int = 4096
) -> str:
    """
    Generate a response using Groq API.

    Args:
        system_prompt : System instruction for the LLM
        user_message  : User's current message
        chat_history  : Previous messages for context
        model         : Groq model ID (defaults to DEFAULT_MODEL)
        temperature   : Creativity level
        max_tokens    : Max response length

    Returns:
        str: AI-generated response
    """
    # Always fall back to DEFAULT_MODEL if nothing passed
    if not model:
        model = DEFAULT_MODEL

    # Safety check — if somehow an old model sneaks in, replace it
    valid_models = list(AVAILABLE_MODELS.values())
    if model not in valid_models:
        model = DEFAULT_MODEL

    try:
        client   = get_groq_client()
        messages = [{"role": "system", "content": system_prompt}]

        # Add recent chat history (last 6 messages)
        if chat_history:
            recent = (
                chat_history[-6:]
                if len(chat_history) > 6
                else chat_history
            )
            for msg in recent:
                if msg.get("role") in ("user", "assistant"):
                    messages.append({
                        "role":    msg["role"],
                        "content": str(msg["content"])
                    })

        # Add current message
        messages.append({"role": "user", "content": user_message})

        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            top_p=1,
            stream=False
        )

        return response.choices[0].message.content

    except Exception as e:
        return _handle_groq_error(e)


def stream_response(
    system_prompt: str,
    user_message: str,
    chat_history: list = None,
    model: str = None,
    temperature: float = 0.3,
    max_tokens: int = 4096
):
    """
    Stream a response from Groq API token by token.

    Yields:
        str: Response chunks as they are generated
    """
    if not model:
        model = DEFAULT_MODEL

    valid_models = list(AVAILABLE_MODELS.values())
    if model not in valid_models:
        model = DEFAULT_MODEL

    try:
        client   = get_groq_client()
        messages = [{"role": "system", "content": system_prompt}]

        if chat_history:
            recent = (
                chat_history[-6:]
                if len(chat_history) > 6
                else chat_history
            )
            for msg in recent:
                if msg.get("role") in ("user", "assistant"):
                    messages.append({
                        "role":    msg["role"],
                        "content": str(msg["content"])
                    })

        messages.append({"role": "user", "content": user_message})

        stream = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True
        )

        for chunk in stream:
            delta = chunk.choices[0].delta
            if delta.content is not None:
                yield delta.content

    except Exception as e:
        yield f"⚠️ Streaming Error: {str(e)}"


def check_api_connection() -> tuple:
    """
    Test Groq API with DEFAULT_MODEL.
    Returns (success: bool, message: str)
    """
    try:
        client = get_groq_client()

        response = client.chat.completions.create(
            model=DEFAULT_MODEL,
            messages=[
                {"role": "user", "content": "Reply with one word: Ready"}
            ],
            max_tokens=5,
            temperature=0
        )

        reply = response.choices[0].message.content.strip()
        return True, f"✅ Connected · Model: {DEFAULT_MODEL} · Reply: '{reply}'"

    except ValueError as e:
        return False, f"❌ API Key Error: {str(e)}"
    except Exception as e:
        return False, f"❌ {_handle_groq_error(e)}"


def get_available_models() -> dict:
    """Return currently working Groq models."""
    return AVAILABLE_MODELS


def get_default_model() -> str:
    """Return the default model ID."""
    return DEFAULT_MODEL


def _handle_groq_error(error: Exception) -> str:
    """Convert exceptions into readable messages."""
    msg = str(error).lower()

    if "decommissioned" in msg:
        return (
            f"⚠️ That model was decommissioned. "
            f"App is now using {DEFAULT_MODEL}. Please try again."
        )
    if "rate_limit" in msg or "429" in msg:
        return "⚠️ Rate limit reached. Wait 30 seconds and try again."
    if "invalid_api_key" in msg or "401" in msg:
        return "⚠️ Invalid API key. Check your .env file."
    if "model_not_found" in msg or "404" in msg:
        return f"⚠️ Model not found. Using default: {DEFAULT_MODEL}"
    if "timeout" in msg:
        return "⚠️ Request timed out. Please try again."
    if "proxies" in msg:
        return "⚠️ Run: pip install httpx==0.27.2 --force-reinstall"

    return f"⚠️ Unexpected error: {str(error)}"