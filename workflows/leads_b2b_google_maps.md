# Workflow: Geração de Leads B2B via Google Maps (Apify)

## Objetivo

Buscar empresas locais no Google Maps usando o Apify Actor `compass/crawler-google-places`, gerar uma lista qualificada de leads B2B para agências de marketing e exportar os resultados para o Google Sheets.

## Entradas Necessárias

| Parâmetro      | Descrição                                      | Exemplo                        |
|----------------|------------------------------------------------|--------------------------------|
| `segmento`     | Tipo de negócio a buscar                       | "clínicas odontológicas"       |
| `cidade`       | Cidade e estado                                | "São Paulo, SP"                |
| `quantidade`   | Número máximo de leads desejados               | 100                            |

## Ferramentas Utilizadas

- `tools/apify_gmaps_scraper.py` — executa o Actor no Apify e retorna os leads
- `tools/google_sheets_exporter.py` — exporta o dataset para o Google Sheets
- `tools/google_auth.py` — autenticação OAuth com o Google

## Passo a Passo

1. Receber os parâmetros: `segmento`, `cidade`, `quantidade`
2. Montar a query de busca: `"{segmento} em {cidade}"`
3. Chamar o Apify Actor `compass/crawler-google-places` com os parâmetros
4. Aguardar a conclusão do run (polling com timeout de 10 minutos)
5. Baixar o dataset gerado pelo Actor
6. Normalizar os campos conforme o schema de saída
7. Calcular campo `tem_website` (sim/não)
8. Exportar para o Google Sheets na aba `Dados`
9. Logar resumo: total coletado, com website, sem website

## Schema de Saída

| Coluna           | Tipo    | Fonte                        |
|------------------|---------|------------------------------|
| nome_empresa     | string  | `title`                      |
| endereco         | string  | `address`                    |
| telefone         | string  | `phone`                      |
| website          | string  | `website` ou null            |
| tem_website      | string  | "Sim" / "Não"                |
| data_coleta      | string  | datetime atual (ISO)         |

## Critérios de Parada

- `quantidade` de leads válidos atingida
- Timeout de 10 minutos no Apify run
- Erro irrecuperável na API do Apify após 3 retries

## Tratamento de Erros

> **Notas do Actor `compass/crawler-google-places`:**
> - Campo correto para busca: `searchStringsArray` (não `searchStrings`)
> - Campo `language` aceita apenas códigos específicos: usar `"pt-BR"` (não `"pt"`)
> - Campo `exportPlaceUrls` está depreciado — remover do input

| Erro                        | Ação                                              |
|-----------------------------|---------------------------------------------------|
| Apify run falhou            | Log do erro, raise exception                      |
| Campo ausente no resultado  | Preencher com `null`                              |
| Falha no Google Sheets      | Salvar backup em `.tmp/raw_results/` como JSON    |
| Token Apify inválido        | Log claro pedindo para verificar `APIFY_TOKEN`    |

## Edge Cases

- Empresa sem website → `tem_website = "Não"`, manter lead
- Empresa sem telefone → `telefone = null`, manter lead se tiver endereço
- Query sem resultados → log de warning, encerrar sem erro

## Variáveis de Ambiente Necessárias

```env
APIFY_TOKEN=...
GOOGLE_SHEETS_ID=...
GOOGLE_SHEETS_TAB=Dados
```
