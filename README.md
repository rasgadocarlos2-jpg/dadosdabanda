# Dados da Banda

**Os dados oficiais de Angola, finalmente legíveis.**

🌐 **Site:** [dadosdabanda.vercel.app](https://dadosdabanda.vercel.app)
📡 **API:** [dadosdabanda.vercel.app/api.html](https://dadosdabanda.vercel.app/api.html) · documentação interactiva em [/docs](https://dadosdabanda.vercel.app/docs)

Projecto independente de dados abertos sobre Angola. Os números oficiais estão espalhados por dezenas de portais, em PDFs de centenas de páginas e folhas de Excel difíceis de ler. O Dados da Banda junta-os num só lugar, com gráficos, comparações, downloads e uma API aberta. **Cada valor identifica a sua fonte original** e a data de recolha.

Feito pela **PlutoLab**.

---

## Índice

- [O que tem o site](#o-que-tem-o-site)
- [Números](#números)
- [Fontes](#fontes)
- [Usar a API](#usar-a-api)
- [Incorporar um gráfico](#incorporar-um-gráfico)
- [Confiança e correcções](#confiança-e-correcções)
- [Arquitectura](#arquitectura)
- [Estrutura do repositório](#estrutura-do-repositório)
- [Desenvolvimento local](#desenvolvimento-local)
- [Actualizar os dados](#actualizar-os-dados)
- [Deploy](#deploy)
- [Licença dos dados](#licença-dos-dados)
- [Segurança](#segurança)

---

## O que tem o site

| Página | O que faz |
|---|---|
| [Início](https://dadosdabanda.vercel.app) | Pesquisa, indicadores do momento e "Sabias que?" com curiosidades calculadas a partir dos dados |
| [Painel](https://dadosdabanda.vercel.app/painel.html) | Gráfico de qualquer série, com período à escolha |
| [Orçamento](https://dadosdabanda.vercel.app/orcamento.html) | O OGE desmontado: 2011 a 2027, por função, ministério e província, com a execução |
| [Províncias](https://dadosdabanda.vercel.app/regional.html) | Mapa das 21 províncias com o Censo 2024, OGE por habitante e inflação provincial |
| [Comparar](https://dadosdabanda.vercel.app/comparar.html) | Até 4 indicadores no mesmo gráfico, com escala logarítmica e zona de previsões |
| [Séries](https://dadosdabanda.vercel.app/series.html) | Catálogo completo, por tema |
| [Documentos](https://dadosdabanda.vercel.app/documentos.html) | Documentos oficiais do MINFIN, INE, BNA, UGD, Diário da República e Tribunal de Contas, pesquisáveis |
| [Eleições 2022](https://dadosdabanda.vercel.app/eleicoes.html) | Votos e deputados por partido, segundo a acta da CNE |
| [Estado das fontes](https://dadosdabanda.vercel.app/estado.html) | O que deixou de ser publicado, onde o site ficou atrás da fonte e que números foram revistos |
| [Modo económico](https://dadosdabanda.vercel.app/economico.html) | Versão leve, sem gráficos, para ligações lentas |

Todos os gráficos se descarregam em **PNG, SVG e CSV**. Os valores escrevem-se como em Angola: "mil milhões", nunca "biliões".

## Números

| | |
|---|---|
| Séries de dados | **283** |
| Documentos oficiais catalogados | **1 697** |
| Organismos com documentos | **6** (MINFIN, INE, BNA, UGD, Diário da República, Tribunal de Contas) |
| Províncias no mapa | **21** |
| Orçamentos do Estado | **2011 a 2027** |
| Actualização automática | todas as segundas-feiras |

Temas: orçamento, saúde, economia, preços, população, moeda, governação, trabalho, educação, energia, petróleo, comércio, finanças, infra-estruturas, agricultura, ambiente, pobreza, dívida, ajuda externa e empresas.

## Fontes

| Fonte | O que vem de lá |
|---|---|
| **INE Angola** | Inflação nacional e das 18 províncias (IPCN), emprego trimestral (IEA), Censo 2024 e 2014 |
| **MINFIN** | Orçamento Geral do Estado e Conta Geral do Estado |
| **BNA** | Taxa básica de juro; câmbios de referência (via Frankfurter) |
| **CNE** | Resultados das eleições gerais de 2022 |
| **Banco Mundial** | World Development Indicators e Worldwide Governance Indicators |
| **FMI** | World Economic Outlook, com previsões |
| **OIT** | ILOSTAT, emprego e desemprego |
| **OMS** | Global Health Observatory |
| **Our World in Data** | Energia, ambiente e outros |
| **OpenStreetMap** | Fronteiras das 21 províncias |

A lista completa, com ligações, está em [/fontes.html](https://dadosdabanda.vercel.app/fontes.html), e o método em [/metodologia.html](https://dadosdabanda.vercel.app/metodologia.html).

## Usar a API

A API é pública e gratuita. Devolve JSON ou CSV.

```bash
# Todas as séries (filtros opcionais: fonte, tema, q)
curl "https://dadosdabanda.vercel.app/v1/series?tema=precos"

# Metadados de uma série
curl "https://dadosdabanda.vercel.app/v1/series/ine_ipcn_homologa"

# Observações, com período e em CSV
curl "https://dadosdabanda.vercel.app/v1/series/ine_ipcn_homologa/observacoes?de=2024-01&formato=csv"

# Várias séries de uma vez (até 60)
curl "https://dadosdabanda.vercel.app/v1/lote?series=wb_inflacao&series=bna_cambio_usd"

# Comparar 2 a 4 séries, alinhadas por período
curl "https://dadosdabanda.vercel.app/v1/comparar?series=wb_inflacao&series=imf_inflacao&de=2010"

# Lista de fontes
curl "https://dadosdabanda.vercel.app/v1/fontes"
```

Cada série tem também uma ficha legível em `/serie/<id>`, por exemplo [/serie/ine_iea_desemprego](https://dadosdabanda.vercel.app/serie/ine_iea_desemprego). Os ficheiros brutos estão em `/static/dados/s/<id>.json` e o índice em [/static/dados/catalogo.json](https://dadosdabanda.vercel.app/static/dados/catalogo.json).

Para modelos de linguagem há um resumo em [/llms.txt](https://dadosdabanda.vercel.app/llms.txt).

## Incorporar um gráfico

Na ficha de cada série e no painel há um botão **Incorporar**. Ele dá um código para colar num blog, num site de jornal ou numa aula:

```html
<iframe src="https://dadosdabanda.vercel.app/embed.html?s=ine_ipcn_homologa"
        width="100%" height="420" loading="lazy"
        style="border:1px solid #E3E6EA;border-radius:8px;max-width:760px"
        title="Gráfico: Dados da Banda"></iframe>
```

O gráfico actualiza-se sozinho e mostra o último valor, a fonte e um link de volta para o site. O parâmetro opcional `de` escolhe o início, por exemplo `&de=2020`.

## Confiança e correcções

- **Revisões guardadas:** quando uma fonte muda um valor já publicado, a série regista a mudança em `revisoes` (período, valor antigo, valor novo e data), e a ficha mostra-a.
- **Robô vigilante:** `scripts/vigiar.py` corre todas as semanas e gera `alertas.json` com:
  - colecções oficiais que deixaram de sair;
  - séries do site que ficaram atrás da fonte;
  - valores revistos;
  - séries sem dados recentes.

  Quando aparece um alerta novo, abre-se automaticamente um aviso (*issue*) neste repositório. O resultado é público em [/estado.html](https://dadosdabanda.vercel.app/estado.html).
- **Registo de correcções:** erros confirmados ficam em [/correcoes.html](https://dadosdabanda.vercel.app/correcoes.html), do mais recente para o mais antigo.
- **Estatuto editorial:** independência e regras em [/estatuto.html](https://dadosdabanda.vercel.app/estatuto.html).

Encontraste um erro? Abre uma [issue](https://github.com/rasgadocarlos2-jpg/dadosdabanda/issues) ou usa a página de [contacto](https://dadosdabanda.vercel.app/contacto.html).

## Arquitectura

| Peça | Tecnologia | Onde |
|---|---|---|
| Site | HTML, CSS e JavaScript, sem passo de build | `public/` |
| API | FastAPI numa função serverless da Vercel | `api/index.py` → `app/api/` |
| Dados | Um ficheiro JSON por série, mais um catálogo | `public/static/dados/` |
| Construção dos dados | Um script Python por fonte | `scripts/dados/` |
| Vigilância das fontes | Script Python | `scripts/vigiar.py` |
| SEO | Metas estáticas, JSON-LD, sitemap e `llms.txt` | `scripts/seo.py` |
| Recolha automática | GitHub Actions, todas as segundas às 04:00 UTC | `.github/workflows/dados.yml` |
| Chaves de API (opcional) | Supabase (PostgREST) | `app/supa.py` |
| Extracção do OGE | Scripts locais com pdfplumber | `scripts/oge/` |

```
fontes oficiais ──► scripts/dados (semanal) ──► public/static/dados/*.json ──┬─► site (public/)
                                                                            ├─► API (/v1)
                         scripts/vigiar.py ──► alertas.json + issue ────────┘
```

O site e a API lêem os mesmos ficheiros estáticos, sem base de dados no caminho de leitura. Por isso o site é rápido, barato e fácil de auditar.

## Estrutura do repositório

```
api/                 ponto de entrada da Vercel (encaminha para a app FastAPI)
app/api/             rotas da API, chaves opcionais, ficha HTML de cada série
app/ingest/          clientes das fontes (Banco Mundial, FMI, OWID, Frankfurter)
app/supa.py          cliente mínimo do PostgREST
public/              páginas do site
public/static/       JavaScript partilhado, estilos e dados
  dados/s/           uma série por ficheiro JSON
  dados/catalogo.json      índice das séries
  dados/documentos.json    catálogo dos documentos oficiais
  dados/alertas.json       resultado do robô vigilante
scripts/dados/       construção das séries, documentos, mapa e Censo (não vai para produção)
scripts/dados/manuais/     séries tiradas de documentos: CSV com a fonte de cada valor + JSON de metadados
scripts/oge/         descarga e extracção dos PDFs do MINFIN (não vai para produção)
scripts/seo.py       metas de SEO de cada página
scripts/vigiar.py    alertas de fontes paradas, atrasos e revisões
marca/               símbolos SVG e cores (o manual completo é interno)
tests/               testes com pytest
vercel.json          rotas e cabeçalhos de segurança
```

## Desenvolvimento local

Precisa de Python 3.12, a mesma versão que o robô semanal usa.

```bash
git clone https://github.com/rasgadocarlos2-jpg/dadosdabanda.git
cd dadosdabanda
python -m venv .venv
.venv/Scripts/activate          # Windows; em Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # opcional, só para as chaves de API
uvicorn app.api.main:app --reload
```

Abre <http://localhost:8000>. Para correr os testes:

```bash
pytest -q
```

## Actualizar os dados

```bash
python scripts/dados/construir.py                 # todas as fontes
python scripts/dados/construir.py wb imf          # só algumas: wb imf owid who ilo fx oge ine manuais
python scripts/dados/documentos.py                # catálogo de documentos oficiais
python scripts/dados/mapa.py                      # mapa das 21 províncias (OpenStreetMap)
python scripts/vigiar.py                          # alertas das fontes
python scripts/seo.py                             # metas de SEO, sitemap e llms.txt
```

- **Inflação do INE:** põe o Excel mais recente do IPCN na raiz com o nome `ine_ipcn_<mês><ano>.xlsx` e corre `construir.py ine`. O ficheiro não vai para o repositório.
- **Valores tirados de documentos** (Censo, eleições, taxa do BNA, emprego, pressupostos do OGE): edita os CSV em `scripts/dados/manuais/`, sempre com a fonte de cada valor, e corre `construir.py manuais`.

## Deploy

Cada push para `main` publica automaticamente na Vercel. As variáveis `SUPABASE_URL` e `SUPABASE_KEY` só servem para as chaves de API, que são opcionais. Definem-se no painel da Vercel, nunca no código. O `.vercelignore` deixa `scripts/`, `marca/`, `tests/` e os dados locais fora do pacote publicado.

## Licença dos dados

Os dados pertencem às fontes originais (INE, MINFIN, BNA, CNE, Banco Mundial, FMI, OIT, OMS, Our World in Data, entre outras), identificadas em cada série. A redistribuição segue os termos de cada fonte. As fronteiras provinciais são © contribuidores do OpenStreetMap, licença ODbL.

## Segurança

Para reportar uma vulnerabilidade, vê [SECURITY.md](SECURITY.md).

---

<p align="center"><a href="https://dadosdabanda.vercel.app"><strong>dadosdabanda.vercel.app</strong></a><br>Feito pela PlutoLab 🇦🇴</p>
