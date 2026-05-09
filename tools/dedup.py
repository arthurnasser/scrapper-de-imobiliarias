"""
Deduplication tool.
Normalizes phone, domain, and name before comparing leads.
"""

import re
import hashlib
import argparse
import json
from pathlib import Path
from urllib.parse import urlparse

from base_tool import get_logger

log = get_logger("dedup")


def normalize_phone(phone: str | None) -> str | None:
    if not phone:
        return None
    digits = re.sub(r"\D", "", phone)
    return digits if len(digits) >= 8 else None


def normalize_domain(website: str | None) -> str | None:
    if not website:
        return None
    try:
        parsed = urlparse(website if "://" in website else f"http://{website}")
        domain = parsed.netloc.lower().replace("www.", "").strip()
        return domain or None
    except Exception:
        return None


def lead_key(lead: dict) -> str:
    phone = normalize_phone(lead.get("telefone"))
    domain = normalize_domain(lead.get("website"))
    anchor = phone or domain or lead.get("empresa", "")
    return hashlib.md5(anchor.lower().encode()).hexdigest()


def dedup_leads(leads: list[dict]) -> list[dict]:
    seen: set[str] = set()
    unique: list[dict] = []
    dupes = 0
    for lead in leads:
        key = lead_key(lead)
        if key in seen:
            dupes += 1
        else:
            seen.add(key)
            unique.append(lead)
    log.info(f"{len(unique)} leads únicos, {dupes} duplicatas removidas.")
    return unique


def main():
    parser = argparse.ArgumentParser(description="Deduplicar leads JSON")
    parser.add_argument("--input", required=True, help="Arquivo JSON de entrada")
    parser.add_argument("--output", required=True, help="Arquivo JSON de saída")
    args = parser.parse_args()

    input_path = Path(args.input)
    output_path = Path(args.output)

    log.info(f"Lendo {input_path}")
    leads = json.loads(input_path.read_text(encoding="utf-8"))

    unique = dedup_leads(leads)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(unique, ensure_ascii=False, indent=2), encoding="utf-8")
    log.info(f"Salvo em {output_path}")


if __name__ == "__main__":
    main()
