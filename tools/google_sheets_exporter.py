"""
Google Sheets exporter tool.
Appends lead rows to a specified spreadsheet tab.

Usage:
    python tools/google_sheets_exporter.py --input .tmp/raw_results/leads.json
"""

import os
import sys
import json
import argparse
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).parent))
from base_tool import get_logger, with_retry
from google_auth import get_gspread_client

load_dotenv()

log = get_logger("google_sheets_exporter")

SHEETS_ID = os.getenv("GOOGLE_SHEETS_ID")
SHEETS_TAB = os.getenv("GOOGLE_SHEETS_TAB", "Dados")

HEADERS = ["nome_empresa", "logradouro", "bairro", "cidade", "estado", "telefone", "website", "tem_website", "email", "data_coleta"]

HEADERS_DISPLAY = {
    "nome_empresa": "Nome da Empresa",
    "logradouro": "Logradouro",
    "bairro": "Bairro",
    "cidade": "Cidade",
    "estado": "Estado",
    "telefone": "Telefone",
    "website": "Website",
    "tem_website": "Tem Website",
    "email": "Email",
    "data_coleta": "Data Coleta",
}


@with_retry(max_retries=3, backoff=2.0)
def export_to_sheets(leads: list[dict], sheet_id: str = None, tab: str = None):
    sheet_id = sheet_id or SHEETS_ID
    tab = tab or SHEETS_TAB

    if not sheet_id:
        raise ValueError("Defina GOOGLE_SHEETS_ID no .env")

    client = get_gspread_client()
    spreadsheet = client.open_by_key(sheet_id)

    try:
        worksheet = spreadsheet.worksheet(tab)
    except Exception:
        log.info(f'Aba "{tab}" não encontrada. Criando...')
        worksheet = spreadsheet.add_worksheet(title=tab, rows=1000, cols=len(HEADERS))

    header_row = [HEADERS_DISPLAY[h] for h in HEADERS]
    rows = [[str(lead.get(h) or "") for h in HEADERS] for lead in leads]

    log.info("Escrevendo cabeçalhos na linha 1...")
    worksheet.update("A1", [header_row])
    worksheet.append_rows(rows, value_input_option="USER_ENTERED")

    log.info(f"{len(rows)} leads exportados para '{tab}' na planilha {sheet_id}")


def main():
    parser = argparse.ArgumentParser(description="Exportar leads JSON para Google Sheets")
    parser.add_argument("--input", required=True, help="Arquivo JSON com lista de leads")
    parser.add_argument("--sheet-id", help="ID da planilha (sobrescreve .env)")
    parser.add_argument("--tab", help="Nome da aba (sobrescreve .env)")
    args = parser.parse_args()

    leads = json.loads(Path(args.input).read_text(encoding="utf-8"))
    export_to_sheets(leads, sheet_id=args.sheet_id, tab=args.tab)


if __name__ == "__main__":
    main()
