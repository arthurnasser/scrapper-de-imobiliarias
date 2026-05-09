"""
Google OAuth authentication tool.
Generates token.json via OAuth flow. Run once; subsequent calls reuse the token.

Usage:
    python tools/auth_google.py
"""

import os
import sys
import json
from pathlib import Path

from dotenv import load_dotenv
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
import gspread

# Adiciona o diretório raiz ao path para importar base_tool
sys.path.insert(0, str(Path(__file__).parent))
from base_tool import get_logger

load_dotenv()

log = get_logger("auth_google")

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

CREDENTIALS_FILE = Path(os.getenv("GOOGLE_CREDENTIALS_FILE", "credentials.json"))
TOKEN_FILE = Path(os.getenv("GOOGLE_TOKEN_FILE", "token.json"))


def get_credentials() -> Credentials:
    """Return valid Google credentials, running OAuth flow if needed."""
    creds = None

    if TOKEN_FILE.exists():
        log.info(f"Carregando token existente de {TOKEN_FILE}")
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)

    if creds and creds.valid:
        log.info("Token válido — autenticação OK.")
        return creds

    if creds and creds.expired and creds.refresh_token:
        log.info("Token expirado. Renovando automaticamente...")
        creds.refresh(Request())
        _save_token(creds)
        return creds

    log.info("Nenhum token válido. Iniciando fluxo OAuth...")

    if not CREDENTIALS_FILE.exists():
        log.error(f"Arquivo {CREDENTIALS_FILE} não encontrado.")
        raise FileNotFoundError(f"{CREDENTIALS_FILE} não existe.")

    flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_FILE), SCOPES)
    creds = flow.run_local_server(port=0, open_browser=True)

    _save_token(creds)
    return creds


def _save_token(creds: Credentials):
    TOKEN_FILE.write_text(creds.to_json(), encoding="utf-8")
    log.info(f"Token salvo em {TOKEN_FILE}")


def get_gspread_client() -> gspread.Client:
    """Return an authenticated gspread client."""
    creds = get_credentials()
    client = gspread.authorize(creds)
    log.info("gspread autenticado com sucesso.")
    return client


if __name__ == "__main__":
    log.info("=== Autenticação Google OAuth ===")
    client = get_gspread_client()
    log.info("Listando planilhas acessíveis:")
    for sheet in client.list_spreadsheet_files():
        log.info(f"  - {sheet['name']} ({sheet['id']})")
    log.info("Autenticação concluída. token.json gerado.")
