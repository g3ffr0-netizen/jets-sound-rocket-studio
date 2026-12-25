"""Rocket Pro (A$5.99/mo) Stripe Checkout, Subscription Verification & Billing Portal (pure stdlib)."""

from __future__ import annotations

import base64
import hmac
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Any

STRIPE_API_BASE = "https://api.stripe.com/v1"
DEFAULT_SOUND_ROCKET_URL = "https://jets-sound-rocket-studio-9gqjhgfyn7kv4jpwfbohly.streamlit.app/"

FREE_DRUM_PRESETS: tuple[str, ...] = (
    "Aussie / UK Drill",
    "Trap 808",
    "90s Boom Bap",
)
FREE_MELODY_PRESETS: tuple[str, ...] = (
    "Dark Operatic Strings",
    "Moody Piano",
)
FREE_KIT_VOICINGS: tuple[str, ...] = ("Heavy 808 Studio",)
FREE_AUTOTUNE_PREVIEW_SECONDS = 15.0
FREE_VAULT_LIMIT = 1


@dataclass(frozen=True)
class RocketBillingConfig:
    """Runtime billing settings read from environment variables or Streamlit secrets."""

    stripe_secret_key: str = ""
    monthly_link: str = ""
    portal_url: str = ""
    app_url: str = DEFAULT_SOUND_ROCKET_URL
    vip_codes: tuple[str, ...] = ()

    @property
    def enabled(self) -> bool:
        """Free vs Rocket Pro paywall activates only when Stripe settings are configured."""
        return bool(self.stripe_secret_key or self.monthly_link)

    @property
    def is_sandbox(self) -> bool:
        return self.stripe_secret_key.startswith("sk_test_")


def _read_setting(name: str, secrets_obj: Any = None) -> str:
    val = (os.environ.get(name) or "").strip()
    if val:
        return val
    if secrets_obj is not None:
        try:
            s_val = secrets_obj.get(name, "")
            if s_val:
                return str(s_val).strip()
        except Exception:
            pass
    return ""


def load_rocket_billing_config(secrets_obj: Any = None) -> RocketBillingConfig:
    """Load Stripe & VIP codes safely without failing when secrets.toml is absent."""
    vips: list[str] = []
    for key_name in ("PRO_VIP_CODES", "APP_PASSWORD"):
        raw = _read_setting(key_name, secrets_obj)
        for token in raw.split(","):
            tok = token.strip()
            if tok and tok not in vips:
                vips.append(tok)
    raw_members = _read_setting("STUDIO_PASS_CODES", secrets_obj)
    for entry in raw_members.split(","):
        code = entry.split(":", 1)[0].strip()
        if code and code not in vips:
            vips.append(code)

    return RocketBillingConfig(
        stripe_secret_key=_read_setting("STRIPE_SECRET_KEY", secrets_obj),
        monthly_link=_read_setting("STRIPE_MONTHLY_LINK", secrets_obj),
        portal_url=_read_setting("STRIPE_PORTAL_URL", secrets_obj),
        app_url=_read_setting("SOUND_ROCKET_APP_URL", secrets_obj) or DEFAULT_SOUND_ROCKET_URL,
        vip_codes=tuple(vips),
    )


def verify_vip_code(entered: str, vip_codes: tuple[str, ...]) -> bool:
    """Constant-time check for Jet's Studio Owner / VIP pass codes."""
    candidate = (entered or "").strip()
    if not candidate or not vip_codes:
        return False
    matched = False
    for code in vip_codes:
        if hmac.compare_digest(candidate, code):
            matched = True
    return matched


def _stripe_request(
    method: str,
    path: str,
    secret_key: str,
    params: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Authenticated GET or form-encoded POST against the Stripe REST API."""
    if not secret_key:
        raise ValueError("STRIPE_SECRET_KEY is not configured.")
    token = base64.b64encode(f"{secret_key}:".encode("utf-8")).decode("ascii")
    headers = {
        "Authorization": f"Basic {token}",
        "Accept": "application/json",
        "User-Agent": "SoundRocket-Billing/1.0",
    }
    data_bytes: bytes | None = None
    url = f"{STRIPE_API_BASE}{path}"
    if method.upper() == "GET":
        if params:
            url = f"{url}?{urllib.parse.urlencode(params)}"
    else:
        headers["Content-Type"] = "application/x-www-form-urlencoded"
        data_bytes = urllib.parse.urlencode(params or {}).encode("utf-8")

    req = urllib.request.Request(url, data=data_bytes, headers=headers, method=method.upper())
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")[:350]
        raise RuntimeError(f"Stripe API HTTP {exc.code}: {body}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Network error contacting Stripe: {exc.reason}") from exc


def _stripe_get(path: str, secret_key: str, params: dict[str, str] | None = None) -> dict[str, Any]:
    return _stripe_request("GET", path, secret_key, params=params)


def _stripe_post(path: str, secret_key: str, params: dict[str, str] | None = None) -> dict[str, Any]:
    return _stripe_request("POST", path, secret_key, params=params)


def check_active_subscription_by_email(email: str, secret_key: str) -> dict[str, Any]:
    """Verify an active or trialing recurring Rocket Pro subscription for an email."""
    clean_email = (email or "").strip().lower()
    if not clean_email or "@" not in clean_email:
        return {"active": False, "email": clean_email, "customer_id": "", "status": "invalid_email"}

    cust_resp = _stripe_get("/customers", secret_key, params={"email": clean_email, "limit": "5"})
    customers = cust_resp.get("data") or []
    if not customers:
        return {"active": False, "email": clean_email, "customer_id": "", "status": "not_found"}

    latest_status = "none"
    for cust in customers:
        cust_id = str(cust.get("id") or "")
        if not cust_id:
            continue
        sub_resp = _stripe_get(
            "/subscriptions",
            secret_key,
            params={"customer": cust_id, "status": "all", "limit": "10"},
        )
        for sub in sub_resp.get("data") or []:
            st_val = str(sub.get("status") or "").lower()
            latest_status = st_val
            if st_val in ("active", "trialing"):
                return {
                    "active": True,
                    "email": clean_email,
                    "customer_id": cust_id,
                    "subscription_id": str(sub.get("id") or ""),
                    "status": st_val,
                }

    return {"active": False, "email": clean_email, "customer_id": "", "status": latest_status}


def create_billing_portal_session(
    customer_id: str,
    return_url: str,
    secret_key: str,
) -> dict[str, Any]:
    """Create a live Stripe Billing Portal session for a subscribed Rocket Pro customer."""
    cid = (customer_id or "").strip()
    if not cid or not cid.startswith("cus_"):
        return {"ok": False, "url": "", "reason": "Valid Stripe customer_id (cus_...) required."}
    data = _stripe_post(
        "/billing_portal/sessions",
        secret_key,
        params={
            "customer": cid,
            "return_url": (return_url or DEFAULT_SOUND_ROCKET_URL).strip(),
        },
    )
    portal_url = str(data.get("url") or "").strip()
    if not portal_url:
        return {"ok": False, "url": "", "reason": "Stripe did not return a Billing Portal URL."}
    return {"ok": True, "url": portal_url, "session_id": str(data.get("id") or ""), "reason": "OK"}


def create_rocket_pro_payment_link(
    secret_key: str,
    *,
    return_url: str = "https://jets-sound-rocket-studio-9gqjhgfyn7kv4jpwfbohly.streamlit.app/?checkout=success",
    unit_amount_cents: int = 599,
    currency: str = "aud",
    product_name: str = "Jet's Sound Rocket Pro — Monthly",
    product_description: str = (
        "Full-track Auto-Tune, Master Mix & 8-Bar .WAV exports, all 7 Beat DNAs & 3 Studio Kits, "
        "and unlimited Album Vault saves. Cancel anytime."
    ),
) -> dict[str, Any]:
    """Create a recurring A$5.99/mo Rocket Pro Payment Link with Card + Apple Pay + Link only."""
    prod = _stripe_post(
        "/products",
        secret_key,
        params={"name": product_name, "description": product_description},
    )
    prod_id = str(prod.get("id") or "")

    price = _stripe_post(
        "/prices",
        secret_key,
        params={
            "product": prod_id,
            "currency": currency.lower(),
            "unit_amount": str(int(unit_amount_cents)),
            "recurring[interval]": "month",
        },
    )
    price_id = str(price.get("id") or "")

    base_params = {
        "line_items[0][price]": price_id,
        "line_items[0][quantity]": "1",
        "after_completion[type]": "redirect",
        "after_completion[redirect][url]": return_url,
    }

    try:
        link_params = dict(base_params)
        link_params["payment_method_types[0]"] = "card"
        link_params["payment_method_types[1]"] = "link"
        plink = _stripe_post("/payment_links", secret_key, params=link_params)
        methods = ["card", "link"]
    except RuntimeError:
        link_params = dict(base_params)
        link_params["payment_method_types[0]"] = "card"
        plink = _stripe_post("/payment_links", secret_key, params=link_params)
        methods = ["card"]

    return {
        "product_id": prod_id,
        "price_id": price_id,
        "payment_link_id": str(plink.get("id") or ""),
        "url": str(plink.get("url") or ""),
        "payment_method_types": methods,
        "return_url": return_url,
    }
