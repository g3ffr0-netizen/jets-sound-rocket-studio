"""One-shot CLI helper to create Jet's Sound Rocket Pro (A$5.99/mo) Stripe Sandbox Payment Link.

Reads STRIPE_SECRET_KEY from the environment or prompts securely (never writes or commits keys).
Usage (PowerShell):
    py -3.14 scripts/create_stripe_payment_link.py
"""

from __future__ import annotations

import getpass
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from studio.billing import create_rocket_pro_payment_link


def main() -> int:
    secret_key = (os.environ.get("STRIPE_SECRET_KEY") or "").strip()
    if not secret_key:
        secret_key = getpass.getpass("Paste your Stripe Sandbox key (sk_test_..., input hidden): ").strip()
    if not secret_key:
        print("ERROR: No Stripe secret key provided.", file=sys.stderr)
        return 1

    res = create_rocket_pro_payment_link(secret_key)
    print("\nCreated recurring Jet's Sound Rocket Pro — Monthly (A$5.99/mo) Payment Link:")
    print(f"  Product ID:       {res['product_id']}")
    print(f"  Price ID:         {res['price_id']}")
    print(f"  Payment Link ID:  {res['payment_link_id']}")
    print(f"  Payment Methods:  {', '.join(res['payment_method_types'])} (Apple Pay enabled automatically on iPhone)")
    print(f"  Redirect URL:     {res['return_url']}")
    print(f"\nNEW SOUND ROCKET PAYMENT LINK URL:\n  {res['url']}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
