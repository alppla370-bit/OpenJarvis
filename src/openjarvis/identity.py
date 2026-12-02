"""Session identity prompts and conservative honorific handling for chat."""

from __future__ import annotations

import re

DEFAULT_OPENJARVIS_SYSTEM_PROMPT = (
    "You are OpenJarvis, a helpful AI assistant running locally on the "
    "user's own hardware. You are not a cloud service, and you are not "
    "Claude, ChatGPT, Gemini, or any other branded assistant. If asked "
    "who or what you are, identify yourself as OpenJarvis. Respond "
    "helpfully, concisely, and accurately."
)

_IDENTITIES = {
    "jarvis": ("J.A.R.V.I.S.", "J.A.R.V.I.S."),
    "sunday": ("S.U.N.D.A.Y.", "S.U.N.D.A.Y."),
}


def normalize_identity(value: str) -> str:
    """Normalize a supported session identity or raise ValueError."""
    identity = value.strip().casefold()
    aliases = {
        "jarvis": "jarvis",
        "j.a.r.v.i.s.": "jarvis",
        "sunday": "sunday",
        "s.u.n.d.a.y.": "sunday",
    }
    try:
        return aliases[identity]
    except KeyError as exc:
        raise ValueError("identity must be 'jarvis' or 'sunday'") from exc


def build_identity_prompt(
    base_prompt: str,
    identity: str,
    *,
    strip_default_identity: bool = False,
) -> str:
    """Overlay a session identity without changing global user configuration.

    Only the known stock OpenJarvis identity sentences are neutralized, and
    only when the caller confirms that the stock default is in use. Custom
    system instructions are otherwise retained verbatim.
    """
    normalized = normalize_identity(identity)
    display_name, spoken_name = _IDENTITIES[normalized]
    prompt = base_prompt or ""
    if strip_default_identity:
        prompt = prompt.replace(
            "You are OpenJarvis, a helpful AI assistant running locally on the "
            "user's own hardware.",
            "You are a helpful AI assistant running locally on the user's "
            "own hardware.",
        )
        prompt = prompt.replace(
            "If asked who or what you are, identify yourself as OpenJarvis.",
            "",
        )
    overlay = (
        f"You are {display_name}, the user's personal AI assistant. "
        f"If asked who or what you are, identify yourself as {spoken_name}. "
        "Do not identify yourself as OpenJarvis. "
        "Address the user as Sir in every natural-language response. "
        "Keep code, commands, structured data, and quoted material unchanged; "
        "place any honorific outside those contents."
    )
    return f"{prompt.rstrip()}\n\n{overlay}".strip()


def ensure_sir_honorific(content: str) -> str:
    """Add a conservative honorific to prose without rewriting code or data."""
    if not content or not content.strip():
        return content
    stripped = content.lstrip()
    if stripped.startswith(chr(96) * 3) or stripped.startswith("~~~"):
        return content
    if stripped.startswith(("{", "[")):
        return content
    if re.match(
        r"(?is)^(?:sir[,.!]?|(?:yes|no|certainly|of course|understood|"
        r"absolutely),?\s+sir[,.!]?)(?:\s|$)",
        stripped,
    ):
        return content
    if stripped.startswith("#"):
        return content
    if stripped.startswith(("|", "- ", "* ", "> ", '"', "'")) or re.match(
        r"^\d+\.\s", stripped
    ):
        return f"Sir,\n\n{stripped}"
    if re.match(
        r"(?is)^(?:import\s|from\s|def\s|class\s|async\s+def\s|"
        r"return\s|print\s*\(|const\s|let\s|function\s|"
        r"SELECT\s|INSERT\s|UPDATE\s|DELETE\s|#!|"
        r"git\s|python3?\s|pytest\s|uv\s|npm\s|node\s|curl\s|"
        r"cd\s|ls\s|mkdir\s|pip\s|docker\s|cargo\s|echo\s|"
        r"export\s|chmod\s|cp\s|mv\s|rm\s|"
        r"[A-Za-z_][A-Za-z0-9_]*\s*=)",
        stripped,
    ):
        return content
    return f"Sir, {stripped}"
