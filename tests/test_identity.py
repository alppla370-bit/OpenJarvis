"""Regression tests for session identity and honorific behavior."""

import pytest

from openjarvis.identity import (
    DEFAULT_OPENJARVIS_SYSTEM_PROMPT,
    build_identity_prompt,
    ensure_sir_honorific,
    normalize_identity,
)


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("jarvis", "jarvis"),
        ("JARVIS", "jarvis"),
        ("J.A.R.V.I.S.", "jarvis"),
        ("sunday", "sunday"),
        ("SUNDAY", "sunday"),
        ("S.U.N.D.A.Y.", "sunday"),
    ],
)
def test_normalize_identity(value, expected):
    assert normalize_identity(value) == expected


def test_unknown_identity_is_rejected():
    with pytest.raises(ValueError):
        normalize_identity("openjarvis")


@pytest.mark.parametrize(
    ("identity", "expected"),
    [("jarvis", "J.A.R.V.I.S."), ("sunday", "S.U.N.D.A.Y.")],
)
def test_identity_overlay_replaces_only_stock_identity_claim(identity, expected):
    prompt = build_identity_prompt(
        DEFAULT_OPENJARVIS_SYSTEM_PROMPT,
        identity,
        strip_default_identity=True,
    )
    assert expected in prompt
    assert (
        "If asked who or what you are, identify yourself as OpenJarvis." not in prompt
    )
    assert "helpful AI assistant running locally" in prompt
    assert "Address the user as Sir in every natural-language response." in prompt


def test_custom_system_instructions_are_preserved():
    custom = (
        "You are OpenJarvis for compatibility. "
        "Follow the user's formatting rules."
    )
    prompt = build_identity_prompt(custom, "sunday")
    assert custom in prompt
    assert "S.U.N.D.A.Y." in prompt
    assert "Do not identify yourself as OpenJarvis." in prompt


def test_honorific_fallback_is_idempotent():
    assert ensure_sir_honorific("Hello there.") == "Sir, Hello there."
    assert ensure_sir_honorific("Sir, hello.") == "Sir, hello."
    assert ensure_sir_honorific("Yes, Sir. Certainly.") == "Yes, Sir. Certainly."
    assert ensure_sir_honorific("Yes, Sir.") == "Yes, Sir."


def test_honorific_fallback_does_not_modify_code_or_json():
    code = "```python\nprint('hello')\n```"
    payload = '{"ok": true}'
    assert ensure_sir_honorific(code) == code
    assert ensure_sir_honorific(payload) == payload
    table = "| Name | Value |"
    assert ensure_sir_honorific(table) == f"Sir,\n\n{table}"
    assert ensure_sir_honorific("answer = 42") == "answer = 42"
    assert ensure_sir_honorific("# Python comment") == "# Python comment"
