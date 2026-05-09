"""
Apify Google Maps scraper tool.
Uses compass/crawler-google-places to collect B2B leads.

Usage:
    python tools/apify_gmaps_scraper.py \
        --segmento "clínicas odontológicas" \
        --cidade "São Paulo, SP" \
        --quantidade 100
"""

import os
import re
import sys
import json
import argparse
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from apify_client import ApifyClient

sys.path.insert(0, str(Path(__file__).parent))
from base_tool import get_logger, with_retry, TMP_DIR

load_dotenv()

log = get_logger("apify_gmaps_scraper")

ACTOR_ID = "compass/crawler-google-places"
APIFY_TOKEN = os.getenv("APIFY_TOKEN")
RAW_DIR = TMP_DIR / "raw_results"
RAW_DIR.mkdir(parents=True, exist_ok=True)


def build_run_input(segmento: str, cidade: str, quantidade: int) -> dict:
    query = f"{segmento} em {cidade}"
    log.info(f'Query: "{query}" | Quantidade: {quantidade}')
    return {
        "searchStringsArray": [query],
        "maxCrawledPlacesPerSearch": quantidade,
        "language": "pt-BR",
        "maxImages": 0,
        "maxReviews": 0,
        "additionalInfo": False,
    }


@with_retry(max_retries=3, backoff=2.0)
def run_actor(client: ApifyClient, run_input: dict) -> list[dict]:
    log.info(f"Iniciando Actor {ACTOR_ID}...")
    run = client.actor(ACTOR_ID).call(run_input=run_input, timeout_secs=600)

    if run["status"] != "SUCCEEDED":
        raise RuntimeError(f"Actor terminou com status: {run['status']}")

    log.info(f"Actor concluído. Dataset ID: {run['defaultDatasetId']}")
    items = list(client.dataset(run["defaultDatasetId"]).iterate_items())
    log.info(f"{len(items)} itens coletados.")
    return items


def parse_address(endereco: str) -> dict:
    empty = {"logradouro": None, "bairro": None, "cidade": None, "estado": None}
    if not endereco:
        return empty

    addr = re.sub(r",?\s*Brasil$", "", endereco).strip()
    addr = re.sub(r",?\s*\d{5}-\d{3}", "", addr).strip().strip(",").strip()

    state_match = re.search(r",\s*([^,]+?)\s*-\s*([A-Z]{2})\s*$", addr)
    if state_match:
        cidade = state_match.group(1).strip()
        estado = state_match.group(2).strip()
        remaining = addr[: state_match.start()].strip()
    else:
        return {**empty, "logradouro": addr or None}

    parts = remaining.split(" - ")
    if len(parts) >= 2:
        bairro = parts[-1].strip()
        logradouro = " - ".join(parts[:-1]).strip()
    else:
        logradouro = remaining.strip() or None
        bairro = None

    return {
        "logradouro": logradouro or None,
        "bairro": bairro or None,
        "cidade": cidade or None,
        "estado": estado or None,
    }


def clean_phone(phone: str | None) -> str | None:
    if not phone:
        return None
    return phone.lstrip("+").strip()


def normalize(item: dict, data_coleta: str) -> dict:
    website = item.get("website") or None
    addr = parse_address(item.get("address"))
    return {
        "nome_empresa": item.get("title") or None,
        "logradouro": addr["logradouro"],
        "bairro": addr["bairro"],
        "cidade": addr["cidade"],
        "estado": addr["estado"],
        "telefone": clean_phone(item.get("phone")),
        "website": website,
        "tem_website": "Sim" if website else "Não",
        "data_coleta": data_coleta,
    }


def scrape(segmento: str, cidade: str, quantidade: int) -> list[dict]:
    if not APIFY_TOKEN:
        log.error("APIFY_TOKEN não encontrado no .env")
        raise ValueError("Defina APIFY_TOKEN no arquivo .env")

    client = ApifyClient(APIFY_TOKEN)
    run_input = build_run_input(segmento, cidade, quantidade)
    items = run_actor(client, run_input)

    data_coleta = datetime.now().isoformat()
    leads = [normalize(item, data_coleta) for item in items]

    slug = f"{segmento}_{cidade}".replace(" ", "_").replace(",", "").lower()
    backup_path = RAW_DIR / f"{slug}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    backup_path.write_text(json.dumps(leads, ensure_ascii=False, indent=2), encoding="utf-8")
    log.info(f"Backup salvo em {backup_path}")

    com_site = sum(1 for l in leads if l["tem_website"] == "Sim")
    sem_site = len(leads) - com_site
    log.info(f"Resumo: {len(leads)} leads | {com_site} com website | {sem_site} sem website")

    return leads


def main():
    parser = argparse.ArgumentParser(description="Scraper de leads B2B via Apify Google Maps")
    parser.add_argument("--segmento", required=True, help='Ex: "clínicas odontológicas"')
    parser.add_argument("--cidade", required=True, help='Ex: "São Paulo, SP"')
    parser.add_argument("--quantidade", type=int, default=100, help="Máximo de leads (padrão: 100)")
    args = parser.parse_args()

    leads = scrape(args.segmento, args.cidade, args.quantidade)
    print(json.dumps(leads, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
