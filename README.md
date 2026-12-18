# Dados da Banda

Projecto independente de dados abertos sobre Angola: indicadores macroeconómicos, Orçamento Geral do Estado (2011–2027) com execução, Censo 2024, dados provinciais, eleições e um catálogo pesquisável dos documentos do MINFIN. Cada série identifica a fonte original e guarda a data de recolha.

## Arquitectura

| Peça | Tecnologia | Onde |
|---|---|---|
| Site estático | HTML, CSS e JavaScript sem build | `public/` |
| API pública | FastAPI em função serverless no Vercel | `api/index.py` → `app/api/` |
| Dados | Um ficheiro JSON por série, mais um catálogo | `public/static/dados/` |
| Construção dos dados | Script Python por fonte | `scripts/dados/construir.py` |
| Recolha automática | GitHub Actions semanal | `.github/workflows/dados.yml` |
| Chaves de API (opcional) | Supabase (PostgREST) | `app/supa.py` |
| Extracção do OGE | Scripts locais com pdfplumber | `scripts/oge/` |
| Símbolos e cores da marca | SVG e tokens em Python | `marca/` |

O site e a API leem os mesmos ficheiros estáticos; não há base de dados no caminho de leitura. Quando uma fonte revê um valor, o ficheiro da série regista a alteração em `revisoes` (período, valor antigo, valor novo e data), visível na ficha de cada série.

Para reconstruir os dados:

```bash
python scripts/dados/construir.py                 # todas as fontes
python scripts/dados/construir.py wb imf          # só algumas: wb imf owid who ilo fx oge ine manuais
python scripts/dados/documentos.py                # catálogo de documentos (MINFIN, INE, BNA, UGD, DR, Tribunal de Contas)
python scripts/dados/mapa.py                      # mapa das 21 províncias a partir do OpenStreetMap
python scripts/seo.py                             # metas de SEO no HTML de cada página e public/llms.txt
```

O catálogo de documentos fica em `public/static/dados/documentos.json`, com as colecções de cada organismo e os períodos em falta. O GitHub Action semanal corre `construir.py`, `documentos.py` e `seo.py`.

As séries tiradas de documentos (Censo, eleições, Taxa BNA, pressupostos do OGE) estão em `scripts/dados/manuais/`, um CSV com a fonte de cada valor e um JSON com os metadados. O inventário de fontes está em `scripts/dados/fontes.py`.

## Estrutura

```
api/             ponto de entrada do Vercel (reescreve o caminho para a app FastAPI)
app/api/         rotas da API, autenticação por chave, ficha HTML de cada série
app/ingest/      clientes das fontes (Banco Mundial, FMI, OWID, Frankfurter) e gravação
app/supa.py      cliente mínimo do PostgREST
public/          páginas do site e ficheiros estáticos
scripts/dados/   construção das séries e inventário das fontes (não vai para produção)
scripts/oge/     descarga e extracção dos PDF do MINFIN (não vai para produção)
marca/           símbolos SVG e tokens de cor (o manual completo é interno)
tests/           testes com pytest
schema.sql       esquema da base de dados
vercel.json      rotas e cabeçalhos de segurança
```

## Desenvolvimento local

```bash
python -m venv .venv
.venv/Scripts/activate        # Windows; em Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # preenche com os teus valores
uvicorn app.api.main:app --reload
```

Testes:

```bash
pytest -q
```

## Deploy

O Vercel publica a partir deste repositório. As variáveis `SUPABASE_URL` e `SUPABASE_KEY` (só para as chaves de API, que são opcionais) são definidas no painel do Vercel, nunca no código. O ficheiro `.vercelignore` exclui `scripts/`, `marca/`, `tests/` e dados locais do pacote publicado.

## Fontes e licença dos dados

Os dados pertencem às fontes originais (Banco Mundial, FMI, MINFIN, BNA, INE, Our World in Data, entre outras), identificadas em cada série e na página de metodologia. A redistribuição segue os termos de cada fonte. As fronteiras do mapa provincial são © contribuidores do OpenStreetMap, licença ODbL.

## Segurança

Ver [SECURITY.md](SECURITY.md).
