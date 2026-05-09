"""
Email enricher tool.
Visits each lead's website and extracts email addresses.

Usage:
    python tools/email_enricher.py --input .tmp/raw_results/leads.json --output .tmp/raw_results/leads_enriched.json
"""

import re
import sys
import json
import argparse
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

sys.path.insert(0, str(Path(__file__).parent))
from base_tool import get_logger, random_delay, REQUEST_TIMEOUT

log = get_logger("email_enricher")

EMAIL_REGEX = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}")

CONTACT_PATHS = ["/contato", "/contato/", "/contact", "/contact/", "/fale-conosco", "/sobre", "/sobre-nos"]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36"
}

IGNORED_DOMAINS = {"sentry.io", "wix.com", "example.com", "email.com", "dominio.com", "email.com.br", "seudominio.com.br"}
IGNORED_PREFIXES = ("noreply", "no-reply", "mailer", "bounce", "support@sentry", "seunome", "seuemail", "your")


def extract_emails_from_html(html: str) -> list[str]:
    found = EMAIL_REGEX.findall(html)
    clean = []
    for e in found:
        e = e.lower().strip(".")
        domain = e.split("@")[-1]
        if domain in IGNORED_DOMAINS:
            continue
        if any(e.startswith(p) for p in IGNORED_PREFIXES):
            continue
        if e not in clean:
            clean.append(e)
    return clean


def fetch_html(url: str) -> str | None:
    try:
        r = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT, allow_redirects=True)
        r.raise_for_status()
        return r.text
    except Exception as e:
        log.warning(f"Falha ao acessar {url}: {e}")
        return None


def find_email_for_website(website: str) -> str | None:
    if not website:
        return None

    base = website.rstrip("/")
    urls_to_try = [base] + [base + path for path in CONTACT_PATHS]

    for url in urls_to_try:
        html = fetch_html(url)
        if not html:
            continue
        emails = extract_emails_from_html(html)
        if emails:
            log.info(f"  Email encontrado em {url}: {emails[0]}")
            return emails[0]
        random_delay()

    return None


def enrich(leads: list[dict]) -> list[dict]:
    enriched = []
    for i, lead in enumerate(leads, 1):
        name = lead.get("nome_empresa", "?")
        website = lead.get("website")
        log.info(f"[{i}/{len(leads)}] {name}")

        if not website:
            log.info("  Sem website — pulando.")
            lead["email"] = None
        else:
            lead["email"] = find_email_for_website(website)
            if not lead["email"]:
                log.info("  Nenhum email encontrado.")

        enriched.append(lead)

    found = sum(1 for l in enriched if l.get("email"))
    log.info(f"Enriquecimento concluído: {found}/{len(enriched)} emails encontrados.")
    return enriched


def main():
    parser = argparse.ArgumentParser(description="Enriquecer leads com email dos websites")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    leads = json.loads(Path(args.input).read_text(encoding="utf-8"))
    enriched = enrich(leads)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(enriched, ensure_ascii=False, indent=2), encoding="utf-8")
    log.info(f"Salvo em {out}")


if __name__ == "__main__":
    main()
