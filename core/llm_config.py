"""
CareerLens AI - LLM Configuration
Abstraction layer for LLM provider. Reads from environment variables.
"""
from __future__ import annotations
import os
from functools import lru_cache

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


PROVIDER = os.getenv("CAREERLENS_LLM_PROVIDER", "google").lower()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
MODEL_NAME = os.getenv("CAREERLENS_MODEL", "")

# Default models per provider
_DEFAULT_MODELS = {
    "google": "gemini-2.0-flash",
    "openai": "gpt-4o-mini",
}


def get_model_name() -> str:
    if MODEL_NAME:
        return MODEL_NAME
    return _DEFAULT_MODELS.get(PROVIDER, "gemini-2.0-flash")


def is_llm_available() -> bool:
    if PROVIDER == "google":
        return bool(GOOGLE_API_KEY)
    elif PROVIDER == "openai":
        return bool(OPENAI_API_KEY)
    return False


@lru_cache(maxsize=1)
def get_llm():
    """Return a configured LangChain LLM instance (cached)."""
    model = get_model_name()
    if PROVIDER == "google":
        if not GOOGLE_API_KEY:
            return None
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
            return ChatGoogleGenerativeAI(
                model=model,
                google_api_key=GOOGLE_API_KEY,
                temperature=0.3,
                max_retries=2,
            )
        except Exception:
            return None
    elif PROVIDER == "openai":
        if not OPENAI_API_KEY:
            return None
        try:
            from langchain_openai import ChatOpenAI
            return ChatOpenAI(
                model=model,
                openai_api_key=OPENAI_API_KEY,
                temperature=0.3,
                max_retries=2,
            )
        except Exception:
            return None
    return None


def llm_invoke(prompt: str, system: str = "") -> str:
    """
    Call the LLM with a prompt. Returns the response text.
    Returns empty string if LLM unavailable.
    """
    llm = get_llm()
    if llm is None:
        return ""
    try:
        from langchain_core.messages import HumanMessage, SystemMessage
        messages = []
        if system:
            messages.append(SystemMessage(content=system))
        messages.append(HumanMessage(content=prompt))
        response = llm.invoke(messages)
        return response.content if hasattr(response, "content") else str(response)
    except Exception as e:
        return f"[LLM Error: {str(e)[:120]}]"
