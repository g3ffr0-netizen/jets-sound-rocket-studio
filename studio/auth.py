"""Studio Pass access control (single pass, multi-member codes, and optional Stripe checkout hook)."""

from __future__ import annotations

import hmac
from typing import Any


def parse_member_codes(single_password: str = "", member_codes_raw: str = "") -> dict[str, str]:
    """Parse APP_PASSWORD and optional STUDIO_PASS_CODES ('CODE:Name,CODE2:Name2') into {code: label}."""
    codes: dict[str, str] = {}
    if single_password and single_password.strip():
        codes[single_password.strip()] = "Jet (Studio Owner)"

    if member_codes_raw and member_codes_raw.strip():
        for entry in member_codes_raw.split(","):
            chunk = entry.strip()
            if not chunk:
                continue
            if ":" in chunk:
                code, label = chunk.split(":", 1)
                code = code.strip()
                label = label.strip() or "Studio Member"
            else:
                code, label = chunk, "Studio Member"
            if code:
                codes[code] = label
    return codes


def verify_studio_pass(entered: str, valid_codes: dict[str, str]) -> dict[str, Any]:
    """Verify entered code using constant-time comparison across all active studio passes."""
    candidate = (entered or "").strip()
    if not valid_codes:
        return {"ok": True, "member": "Local Studio"}
    if not candidate:
        return {"ok": False, "member": ""}

    matched_member = ""
    for code, member in valid_codes.items():
        if hmac.compare_digest(candidate, code):
            matched_member = member
    return {"ok": bool(matched_member), "member": matched_member}
