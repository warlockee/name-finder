"""AI-powered domain name proposer using Claude or Gemini."""

import os
import re

SYSTEM_PROMPT = """You are a creative naming expert specializing in domain names for startups and products.

Rules:
- Generate exactly {count} unique domain base names (without TLD extensions like .com)
- Names should be 4-12 characters long
- Names must be easy to spell, pronounce, and remember
- No hyphens, no numbers, no underscores
- Mix creative strategies: compound words (e.g., "airbnb"), invented words (e.g., "spotify"),
  metaphors (e.g., "slack"), abbreviations (e.g., "imgur"), phonetic plays (e.g., "lyft")
- Output ONLY the names, one per line, no numbering, no explanations, no TLDs"""


def detect_provider(forced: str | None = None) -> str:
    """Return 'anthropic' or 'gemini' based on available API keys."""
    if forced:
        return forced
    if os.environ.get("ANTHROPIC_API_KEY"):
        return "anthropic"
    if os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY"):
        return "gemini"
    raise SystemExit(
        "No API key found. Set ANTHROPIC_API_KEY or GEMINI_API_KEY in your environment."
    )


def _parse_names(text: str) -> list[str]:
    """Extract clean domain names from AI response text."""
    names = []
    for line in text.strip().splitlines():
        # Strip numbering, bullets, whitespace
        name = re.sub(r"^[\d.\-\*\)]+\s*", "", line.strip()).strip().lower()
        # Remove any TLD that may have been included
        name = re.sub(r"\.\w+$", "", name)
        # Only keep valid domain-like names (letters only, 3-20 chars)
        if name and re.match(r"^[a-z]{3,20}$", name):
            names.append(name)
    return list(dict.fromkeys(names))  # deduplicate, preserve order


def _generate_anthropic(idea: str, count: int) -> list[str]:
    import anthropic

    client = anthropic.Anthropic()
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        system=SYSTEM_PROMPT.format(count=count),
        messages=[{"role": "user", "content": f"Generate domain name ideas for: {idea}"}],
    )
    return _parse_names(response.content[0].text)


def _generate_gemini(idea: str, count: int) -> list[str]:
    from google import genai
    from google.genai import types

    # Support GEMINI_API_KEY as alias
    if not os.environ.get("GOOGLE_API_KEY") and os.environ.get("GEMINI_API_KEY"):
        os.environ["GOOGLE_API_KEY"] = os.environ["GEMINI_API_KEY"]

    client = genai.Client()
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=f"Generate domain name ideas for: {idea}",
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT.format(count=count),
        ),
    )
    return _parse_names(response.text)


def generate_names(idea: str, count: int, provider: str) -> list[str]:
    """Generate domain name suggestions using the configured AI provider."""
    if provider == "anthropic":
        return _generate_anthropic(idea, count)
    elif provider == "gemini":
        return _generate_gemini(idea, count)
    else:
        raise ValueError(f"Unknown provider: {provider}")
