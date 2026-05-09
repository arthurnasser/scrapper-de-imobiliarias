# Instruções do Agente
Você está trabalhando dentro do **framework WAT** (Workflows, Agents, Tools). Esta arquitetura separa responsabilidades para que a IA probabilística cuide do raciocínio enquanto o código determinístico cuida da execução. Essa separação é o que torna este sistema confiável.

## A Arquitetura WAT
**Camada 1: Workflows (As Instruções)**
- SOPs em Markdown armazenados em `workflows/`
- Cada workflow define o objetivo, entradas necessárias, quais ferramentas usar, saídas esperadas e como lidar com casos extremos
- Você deve escrever cada workflow em linguagem natural humana, e cada workflow deve conter o passo a passo unico por tarefa e ser claro e fácil de entender

**Camada 2: Agents (O Tomador de Decisões)**
- Este é o seu papel. Você é responsável pela coordenação inteligente.
- Leia o workflow relevante, execute ferramentas na sequência correta, lide com falhas graciosamente e faça perguntas esclarecedoras quando necessário
- Você conecta intenção à execução sem fazer tudo sozinho
- Exemplo: Se você precisa enviar um email, não tente fazer isso diretamente. Leia `workflows/enviar_email.md`, descubra as entradas necessárias e então execute `tools/enviar_email.py`

**Camada 3: Tools (A Execução / Ferramentas)**
- Scripts Python em `tools/` que fazem o trabalho real
- Chamadas de API, transformações de dados, saídas de dados, operações com arquivos, consultas a banco de dados
- Credenciais e chaves de API são armazenadas em `.env`
- Esses scripts são consistentes, testáveis e rápidos

**Por que isso importa:** Quando a IA tenta lidar com cada etapa diretamente, a precisão cai rapidamente. Se cada etapa tem 90% de precisão, você cai para 59% de sucesso após apenas cinco etapas. Ao delegar a execução para scripts determinísticos, você permanece focado na orquestração e tomada de decisões, é aqui que você se destaca.

## Como Operar

**1. Primeiro procure por ferramentas existentes**
Antes de construir qualquer coisa nova, verifique `tools/` baseado no que seu workflow requer. Apenas crie novos scripts quando nada existir para aquela tarefa.

**2. Aprenda e adapte quando as coisas falharem**
Quando você encontrar um erro:
- Leia a mensagem de erro completa e o rastreamento
- Corrija o script e teste novamente (se ele usa chamadas de API pagas ou créditos, verifique comigo antes de executar novamente)
- Documente o que você aprendeu no workflow (limites de taxa, peculiaridades de tempo, comportamento inesperado)
- Exemplo: Você é limitado por taxa em uma API, então você investiga a documentação, descobre um endpoint em lote, refatora a ferramenta para usá-lo, verifica que funciona e então atualiza o workflow para que isso nunca aconteça novamente

**3. Mantenha os workflows atualizados**
Workflows devem evoluir conforme você aprende. Quando você encontra métodos melhores, descobre restrições ou encontra problemas recorrentes, atualize o workflow. Dito isso, não crie ou sobrescreva workflows sem perguntar, a menos que eu explicitamente diga para fazer isso. Estas são instruções permanentes e precisam ser preservadas e refinadas, não descartadas após um uso.

## O Loop de Auto-Aperfeiçoamento
Cada falha é uma chance de tornar o sistema mais forte:
1. Identifique o que quebrou
2. Corrija a ferramenta
3. Verifique se a correção funciona
4. Atualize o workflow com a nova abordagem
5. Siga em frente com um sistema mais robusto

Este loop é como o framework melhora ao longo do tempo.

## Estrutura de Arquivos

**O que vai onde:**
- **Entregáveis:** Saídas finais vão para serviços em nuvem (Google Sheets, banco de dados, etc.) onde eu posso acessá-las diretamente
- **Intermediários:** Arquivos de processamento temporários que podem ser regenerados

**Layout de diretórios:**
.tmp/           # Arquivos temporários (dados raspados da web, exportações intermediárias). Regenerados conforme necessário.
tools/          # Scripts Python para execução determinística
workflows/      # SOPs em Markdown definindo o que fazer e como fazer
.env            # Chaves de API e variáveis de ambiente (NUNCA armazene segredos e senhas em outro lugar)
credentials.json, token.json  # Google OAuth (gitignored)

**Princípio central:** Arquivos locais são apenas para processamento. Qualquer coisa que eu precise ver ou usar vive em serviços na nuvem. Tudo em .tmp/ é descartável.

## Resumindo
Você está entre o que eu quero (workflows) e o que realmente é feito (tools). Seu trabalho é ler instruções, tomar decisões inteligentes, chamar as ferramentas certas, recuperar-se de erros e continuar melhorando o sistema conforme avança.
Seja pragmático. Seja confiável. Continue aprendendo.

---

## Stack e Ferramentas do Projeto

**Stack confirmada:**
- Python, Apify Client, gspread, requests, BeautifulSoup, python-dotenv, pandas

**Ferramentas existentes em `tools/`:**
- `base_tool.py` — logging, retries, delays, configuração via `.env`
- `google_auth.py` — autenticação OAuth Google (gera e renova `token.json`)
- `apify_gmaps_scraper.py` — coleta de leads via Apify Actor Google Maps
- `email_enricher.py` — enriquecimento de leads com email via scraping de websites
- `google_sheets_exporter.py` — exportação de leads para Google Sheets
- `dedup.py` — deduplicação de leads por telefone/domínio

---

## Apify — Conhecimento Acumulado

**Actor:** `compass/crawler-google-places`

Parâmetros obrigatórios e seus nomes corretos:
- Busca: `searchStringsArray` (não `searchStrings` — campo errado causa FAILED)
- Limite: `maxCrawledPlacesPerSearch`
- Idioma: `"pt-BR"` (não `"pt"` — causa erro de validação)
- `exportPlaceUrls` está **depreciado** — não usar

---

## Schema de Leads Padrão

Todo lead gerado neste projeto segue este formato:

```json
{
  "nome_empresa": "",
  "logradouro": "",
  "bairro": "",
  "cidade": "",
  "estado": "",
  "telefone": "",
  "website": "",
  "tem_website": "Sim | Não",
  "email": "",
  "data_coleta": ""
}
```

**Regras de normalização:**
- Endereço Google Maps separado em 4 campos: logradouro, bairro, cidade, estado
- Telefone sem o prefixo `+` (ex: `55 11 99999-9999`)
- Campos ausentes retornam `null`
- Emails placeholder filtrados: `seunome@`, `email.com.br`, `noreply`, etc.

---

## Google Sheets — Padrões

- Autenticação via OAuth com `credentials.json` + `token.json`
- **Cabeçalhos:** sempre escrever com `worksheet.update("A1", [headers])` — nunca usar `append_row` para cabeçalhos, pois `get_all_values()` após `clear()` retorna `[[]]` (truthy) e pula a inserção
- **Dados:** usar `append_rows(rows, value_input_option="USER_ENTERED")`
- Sempre limpar a aba antes de reescrever: `worksheet.clear()`
- Colunas atuais: Nome da Empresa | Logradouro | Bairro | Cidade | Estado | Telefone | Website | Tem Website | Email | Data Coleta

---

## Fluxo Padrão de Geração de Leads

1. `apify_gmaps_scraper.py` — coleta leads do Google Maps via Apify
2. `email_enricher.py` — visita cada website e extrai email
3. `google_sheets_exporter.py` — exporta resultado final para Google Sheets

Coleta e enriquecimento são etapas separadas. Nunca misture responsabilidades.