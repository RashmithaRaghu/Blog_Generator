"""
Thin wrapper around the official google-genai SDK for Gemini calls.

Deliberately simple for this step: one model, one attempt, no multi-model
fallback chain -- unlike server.ts's generateContentWithFallback, which
retries across 4 models. Revisit if quota/availability issues show up in
practice.

Model note: gemini-2.5-flash-lite (as originally requested) returns 404
"no longer available to new users" on this API key -- confirmed live
against the account's actual key, not assumed. Using gemini-3.5-flash-lite
as the default (Google's own suggested replacement, still free tier) for
generate-keywords/generate-outline. generate-blog uses the stronger
gemini-2.5-flash instead -- the lite model was undershooting the 1,200
word minimum in live testing.
"""

import logging

from google import genai
from google.genai import types
from pydantic import BaseModel

from core.config import settings

logger = logging.getLogger(__name__)

GEMINI_MODEL_DEFAULT = "gemini-3.5-flash-lite"
GEMINI_MODEL_BLOG = "gemini-2.5-flash"

_client: genai.Client | None = None


def get_gemini_client() -> genai.Client:
    global _client
    if _client is None:
        if not settings.GEMINI_API_KEY:
            logger.warning("GEMINI_API_KEY is not set.")
        _client = genai.Client(api_key=settings.GEMINI_API_KEY)
    return _client


def format_gemini_error(error: Exception) -> str:
    """Mirrors server.ts's formatGeminiError -- surface quota/overload errors
    with an actionable message instead of a raw SDK exception string."""
    msg = str(error)
    lowered = msg.lower()
    if "resource_exhausted" in lowered or "429" in lowered or "quota" in lowered:
        return "Gemini API quota exceeded (429). Please wait a moment before trying again."
    if "503" in lowered or "unavailable" in lowered or "overloaded" in lowered or "high demand" in lowered:
        return "Gemini API is currently overloaded (503). Please retry in a few seconds."
    return msg


def generate_json(prompt: str, response_schema: type[BaseModel], model: str = GEMINI_MODEL_DEFAULT) -> BaseModel:
    """
    Call Gemini once, requesting JSON output that validates against
    response_schema. Returns a validated instance of response_schema
    (via the SDK's response.parsed).
    """
    client = get_gemini_client()
    try:
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=response_schema,
            ),
        )
    except Exception as error:
        raise RuntimeError(format_gemini_error(error)) from error

    if response.parsed is None:
        raise RuntimeError("Gemini returned an empty or unparseable response")

    return response.parsed
