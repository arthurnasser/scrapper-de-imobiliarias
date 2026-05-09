# Scrapper de Imobiliárias

Sistema automatizado para captura e enriquecimento de leads de imobiliárias através do Google Maps utilizando:

* Python
* Playwright
* Google Sheets API
* BeautifulSoup
* Pandas

O projeto foi criado para geração de leads B2B para agências de marketing, CRMs e operações comerciais focadas no mercado imobiliário.

---

# Objetivo

O sistema busca imobiliárias no Google Maps, coleta dados comerciais e exporta automaticamente para:

* Google Sheets
* CSV
* datasets estruturados

Além disso, o projeto foi desenvolvido seguindo a arquitetura **WAT (Workflows, Agents, Tools)** para manter:

* modularidade
* resiliência
* reutilização
* escalabilidade

---

# Funcionalidades

## Captura de Leads

O scraper coleta:

* Nome da empresa
* Telefone
* Website
* Endereço
* Categoria
* Rating
* Quantidade de reviews
* URL do Google Maps

---

## Enriquecimento

O sistema pode analisar:

* presença digital
* qualidade do website
* redes sociais
* WhatsApp
* Meta Pixel
* Google Analytics
* HTTPS
* performance básica

---

## Exportação

Os resultados podem ser enviados para:

* Google Sheets
* CSV
* JSON

---

# Estrutura do Projeto

```text
scrapper-de-imobiliarias/
│
├── tools/
│   ├── google_maps_scraper.py
│   ├── enrich_website.py
│   ├── score_leads.py
│   ├── export_sheets.py
│   └── google_auth.py
│
├── workflows/
│   └── gerar_leads_imobiliarias.md
│
├── output/
│
├── .tmp/
│   ├── logs/
│   ├── screenshots/
│   └── raw_results/
│
├── requirements.txt
├── .env
└── CLAUDE.md
```

---

# Stack Utilizada

```text
Python
Playwright
BeautifulSoup
Pandas
Google Sheets API
SQLite
dotenv
```

---

# Instalação

## 1. Clone o repositório

```bash
git clone https://github.com/arthurnasser/scrapper-de-imobiliarias.git
```

```bash
cd scrapper-de-imobiliarias
```

---

## 2. Crie o ambiente virtual

### Windows

```bash
python -m venv venv
```

```bash
venv\Scripts\activate
```

### Linux / Mac

```bash
python3 -m venv venv
```

```bash
source venv/bin/activate
```

---

## 3. Instale as dependências

```bash
pip install -r requirements.txt
```

---

## 4. Instale o Playwright

```bash
python -m playwright install
```

---

# Configuração Google Sheets

## 1. Crie credenciais OAuth

Acesse:

[Google Cloud Console](https://console.cloud.google.com/?utm_source=chatgpt.com)

Ative:

* Google Sheets API
* Google Drive API

---

## 2. Configure o `.env`

```env
GOOGLE_CLIENT_ID=SEU_CLIENT_ID
GOOGLE_CLIENT_SECRET=SEU_CLIENT_SECRET
GOOGLE_REDIRECT_URI=http://localhost
```

---

## 3. Faça autenticação

```bash
python tools/google_auth.py
```

O navegador abrirá automaticamente para autorização.

---

# Como Usar

## Executar scraper

```bash
python tools/google_maps_scraper.py \
  --query "imobiliarias em São Paulo" \
  --max-results 100
```

---

## Exportar para Google Sheets

```bash
python tools/export_sheets.py
```

---

# Exemplo de Saída

```json
{
  "empresa": "Imobiliária XPTO",
  "telefone": "(11) 99999-9999",
  "website": "https://xpto.com.br",
  "endereco": "São Paulo, SP",
  "rating": 4.7,
  "reviews": 120,
  "google_maps_url": "https://maps.google.com/..."
}
```

---

# Funcionalidades Técnicas

## Persistência incremental

O scraper salva progresso continuamente para evitar perda de dados.

---

## Retry automático

Implementado:

* retries exponenciais
* tratamento de timeout
* recuperação parcial

---

## Anti-bloqueio

Inclui:

* delays aleatórios
* scroll dinâmico
* fallback selectors
* controle de velocidade

---

# Arquitetura WAT

O projeto utiliza o modelo:

```text
Workflows → Agents → Tools
```

Separando:

* decisão
* execução
* automação

---

# Roadmap

## Próximas funcionalidades

* [ ] Proxy rotation
* [ ] CAPTCHA handling
* [ ] Integração com CRM
* [ ] Dashboard
* [ ] Scoring avançado
* [ ] Export para HubSpot
* [ ] API REST
* [ ] Docker
* [ ] Agendamento automático

---

# Logs

Logs são armazenados em:

```text
.tmp/logs/
```

Screenshots de erro:

```text
.tmp/screenshots/
```

---

# Contribuição

Pull requests são bem-vindos.

Para mudanças maiores:

1. abra uma issue
2. descreva a melhoria
3. envie um PR

---

# Licença

MIT License

---

# Observações

Este projeto foi criado para fins educacionais e automação comercial legítima.

Use scraping com responsabilidade e respeite:

* rate limits
* termos de uso
* boas práticas de automação

---

# Referências

* [Playwright](https://playwright.dev/?utm_source=chatgpt.com)
* [Google Sheets API](https://developers.google.com/sheets/api?utm_source=chatgpt.com)
* [BeautifulSoup](https://www.crummy.com/software/BeautifulSoup/?utm_source=chatgpt.com)
* [Pandas](https://pandas.pydata.org/?utm_source=chatgpt.com)

O projeto segue padrões modernos de scraping modular e pipelines resilientes amplamente utilizados pela comunidade Python. ([GitHub][1])

[1]: https://github.com/ziggy-data/scraping_zap_imoveis?utm_source=chatgpt.com "GitHub - ziggy-data/scraping_zap_imoveis: Faz web scraping no site Zap-Imoveis, ETL, RegEx, análise de dados, dashboard e modelo preditivo."
