# Workflow: Google Maps Scraping

## Objetivo

Coletar leads de empresas no Google Maps com base em categoria e localização.

## Entradas Necessárias

| Parâmetro    | Descrição                          | Exemplo                        |
|--------------|------------------------------------|--------------------------------|
| `query`      | Termo de busca                     | "Imobiliárias em São Paulo"    |
| `max_results`| Limite de resultados               | 500                            |
| `output`     | Caminho do arquivo de saída        | output/imobiliarias_sp.csv     |

## Ferramentas Utilizadas

- `tools/google_maps_scraper.py` — coleta inicial de leads
- `tools/dedup.py` — deduplicação por telefone/domínio
- `tools/enricher.py` — enriquecimento (email, redes sociais)

## Etapas

1. Validar entradas
2. Executar scraper com `--query` e `--max-results`
3. Salvar incrementalmente em `.tmp/raw_results/`
4. Deduplicar resultado final
5. Exportar para `output/`

## Critérios de Parada

- `max_results` atingido
- Sem novos resultados após 3 páginas consecutivas
- Erro irrecuperável após `MAX_RETRIES`

## Tratamento de Erros

| Erro              | Ação                                              |
|-------------------|---------------------------------------------------|
| CAPTCHA           | Salvar screenshot, aguardar, retomar              |
| Timeout           | Retry com backoff exponencial                     |
| Seletor quebrado  | Log, screenshot, fallback selector                |
| Rate limit        | Delay aleatório + retry                           |

## Saídas Esperadas

```json
{
  "empresa": "",
  "categoria": "",
  "telefone": "",
  "website": "",
  "email": "",
  "endereco": "",
  "cidade": "",
  "estado": "",
  "rating": "",
  "reviews": "",
  "google_maps_url": "",
  "capturado_em": ""
}
```

## Edge Cases

- Empresa sem telefone → `null`, manter lead se tiver website
- Empresa sem website → `null`, manter lead se tiver telefone
- Duplicata detectada → descartar silenciosamente, logar contagem
- CAPTCHA persistente → pausar, notificar, aguardar input

---

_Atualizado após aprendizados: registrar data e motivo abaixo._
