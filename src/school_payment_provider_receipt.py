"""School Payment Provider Receipt."""
import argparse
import json
import sys
from pathlib import Path
from urllib.parse import urlsplit


def url(value):
    """Validate a simulator's published demonstration link."""
    if not isinstance(value, str):
        raise ValueError("provider link is missing")
    parsed = urlsplit(value)
    if parsed.scheme != "https" or not parsed.hostname or not parsed.hostname.endswith(".invalid"):
        raise ValueError("provider must return an HTTPS demo link")
    return value


def adapt(order, provider, response):
    """Translate a provider reply to a checkout receipt or diagnostic."""
    base = {"provider": provider, "order": order}
    if "declined" in response:
        return base | {"error": "declined", "reason": response["declined"]}
    try:
        if provider == "bank":
            payment = response["invoice_url"]
            receipt = response.get("pdf_url")
        else:
            payment = response["checkout"]["link"]
            receipt = None
        base["payment_url"] = url(payment)
        if receipt is not None:
            base["receipt_url"] = url(receipt)
    except (ValueError, KeyError, TypeError) as error:
        return {"provider": provider, "order": order, "error": "invalid provider reply", "reason": str(error)}
    return base


def run(data):
    """Adapt both local simulators' checkout receipts for the same order."""
    return {"results": [adapt(data["order"], provider, data["responses"][provider])
                        for provider in ("bank", "wallet")]}


def main():
    """Read one JSON scenario and print its result."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        result = run(json.loads(args.input.read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(error, file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0
