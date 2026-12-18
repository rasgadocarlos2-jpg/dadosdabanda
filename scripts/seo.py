"""Escreve as metas de SEO no HTML estático de cada página.

Os motores de busca executam JavaScript com atraso e os robôs de IA (GPTBot, ClaudeBot,
PerplexityBot) e as pré-visualizações sociais não o executam. Por isso a descrição,
o canonical, o Open Graph, o Twitter Card e o JSON-LD ficam no próprio HTML, entre
os marcadores <!-- seo --> e <!-- /seo -->. Correr de novo substitui o bloco.

Uso: python scripts/seo.py
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
PUB = RAIZ / "public"
SITE = "https://dadosdabanda.vercel.app"
DADOS = PUB / "static" / "dados"


def numeros():
    cat = json.loads((DADOS / "catalogo.json").read_text(encoding="utf-8"))
    doc = json.loads((DADOS / "documentos.json").read_text(encoding="utf-8"))
    fontes_com = len({s["fonte_id"] for s in cat["series"] if s.get("fonte_id")}) if cat["series"] and "fonte_id" in cat["series"][0] \
        else sum(1 for f in cat["fontes"] if f.get("series"))
    return {"series": len(cat["series"]), "fontes": fontes_com, "docs": doc["total"],
            "orgs": len(doc["fontes"]), "data": doc["atualizado"], "minfin": next(f["total"] for f in doc["fontes"] if f["id"] == "minfin")}


def paginas(n):
    s, d = n["series"], f'{n["docs"]:,}'.replace(",", " ")
    return {
        "index": ("Dados da Banda: dados abertos sobre Angola",
                  f"Os dados oficiais de Angola num só sítio: {s} séries (inflação, câmbio, PIB, dívida, OGE 2011-2027, Censo 2024) e {d} documentos oficiais, cada valor com fonte e data.",
                  "WebSite"),
        "painel": ("Painel macroeconómico de Angola",
                   "Inflação, câmbio do kwanza, taxa BNA, crescimento do PIB, dívida pública e OGE de Angola num painel. Dados do INE, BNA, FMI e Banco Mundial, com fonte em cada série.",
                   "WebPage"),
        "orcamento": ("Orçamento Geral do Estado de Angola 2011-2027",
                      "Para onde vai o dinheiro público de Angola: OGE de 2011 à proposta de 2027 por função, execução real (Conta Geral do Estado), dívida, receita petrolífera e despesa por província.",
                      "Dataset"),
        "regional": ("Angola por província: população, OGE e inflação",
                     "Mapa das 21 províncias de Angola (divisão de 2024): população do Censo 2024, despesa do OGE 2027 por província e por habitante, e inflação provincial do INE.",
                     "Dataset"),
        "documentos": ("Documentos oficiais de Angola",
                       f"{d} documentos oficiais de Angola com pesquisa: OGE, Conta Geral do Estado, publicações do INE, relatórios do BNA, boletins da dívida, Diário da República. Mostra também o que falta publicar.",
                       "DataCatalog"),
        "pdfs": ("Documentos do MINFIN: OGE, REOGE e Conta Geral do Estado",
                 f"{n['minfin']} PDFs oficiais do Ministério das Finanças de Angola: Lei e Relatório de Fundamentação do OGE 2010-2027, mapas da receita e despesa, REOGE trimestral e Conta Geral do Estado 2014-2025.",
                 "CollectionPage"),
        "fontes": ("Fontes de dados sobre Angola",
                   "Inventário das fontes de dados sobre Angola (INE, BNA, MINFIN, Banco Mundial, FMI, OMS, OIT e outras): o que já está no site, o que está só em documentos e o que falta.",
                   "CollectionPage"),
        "series": ("Catálogo de séries estatísticas sobre Angola",
                   f"As {s} séries estatísticas sobre Angola disponíveis no Dados da Banda, agrupadas por tema, com fonte, unidade, periodicidade e ligação para a ficha de cada uma.",
                   "DataCatalog"),
        "comparar": ("Comparar séries sobre Angola",
                     "Põe duas séries sobre Angola lado a lado, por exemplo inflação do INE e do FMI, e vê onde divergem.",
                     "WebPage"),
        "api": ("API de dados abertos sobre Angola",
                f"API pública e gratuita com {s} séries sobre Angola em JSON ou CSV, com fonte, unidade e data de recolha em cada valor. Sem registo para uso básico.",
                "WebAPI"),
        "metodologia": ("Metodologia do Dados da Banda",
                        "Como o Dados da Banda recolhe, verifica e publica os dados oficiais de Angola: fontes, conversões de unidades, revisões e limites conhecidos.",
                        "WebPage"),
        "legislacao": ("Legislação de Angola",
                       "Onde consultar a legislação angolana: Diário da República (I Série gratuita), Imprensa Nacional e bases jurídicas. Base própria em preparação.",
                       "WebPage"),
        "sobre": ("Sobre o Dados da Banda",
                  "Projecto independente de dados abertos sobre Angola: porque existe, como funciona, código aberto e como contribuir.",
                  "AboutPage"),
        "faq": ("Perguntas frequentes",
                "Perguntas frequentes sobre o Dados da Banda: de onde vêm os dados, como usar a API, como citar e como reportar erros.",
                "FAQPage"),
        "contacto": ("Contacto", "Contactar o Dados da Banda para reportar erros, sugerir séries ou propor colaboração.", "ContactPage"),
        "privacidade": ("Privacidade", "Política de privacidade do Dados da Banda: o que guardamos e o que não guardamos.", "WebPage"),
        "estatuto": ("Estatuto editorial", "Estatuto editorial do Dados da Banda: independência, rigor, correcções e relação com as fontes.", "WebPage"),
        "correcoes": ("Registo de correcções", "Erros confirmados nos dados e nos textos do Dados da Banda, do mais recente para o mais antigo.", "WebPage"),
        "eleicoes": ("Eleições gerais de 2022 em Angola: resultados oficiais", "Votos, percentagens e deputados de cada partido nas eleições gerais de Angola de 24 de Agosto de 2022, segundo a acta da CNE. Participação de 44,82%.", "Dataset"),
        "estado": ("Estado das fontes de dados de Angola", "Que publicações oficiais de Angola deixaram de sair, onde o site ficou atrás da fonte e que números já publicados foram revistos. Verificado todas as semanas.", "WebPage"),
        "economico": ("Modo económico", "Versão leve do Dados da Banda, sem gráficos nem imagens, para ligações lentas ou pacotes de dados limitados.", "WebPage"),
        "diploma": ("Diploma", "Página de diploma legal do Dados da Banda.", "WebPage"),
    }


ORG = {"@type": "Organization", "@id": f"{SITE}/#org", "name": "Dados da Banda", "url": SITE + "/",
       "logo": f"{SITE}/favicon.svg", "sameAs": ["https://github.com/rasgadocarlos2-jpg/dadosdabanda"]}


def jsonld(pag, titulo, desc, tipo, url, n):
    base = {"@context": "https://schema.org"}
    if tipo == "WebSite":
        return base | {"@graph": [ORG, {"@type": "WebSite", "@id": f"{SITE}/#site", "url": SITE + "/", "name": "Dados da Banda",
                                         "description": desc, "inLanguage": "pt-AO", "publisher": {"@id": f"{SITE}/#org"}},
                                  {"@type": "DataCatalog", "name": "Séries estatísticas sobre Angola", "url": f"{SITE}/series.html",
                                   "description": f"{n['series']} séries sobre Angola com fonte e data.", "publisher": {"@id": f"{SITE}/#org"},
                                   "spatialCoverage": {"@type": "Country", "name": "Angola"}}]}
    no = {"@type": tipo, "@id": url, "url": url, "name": titulo, "description": desc, "inLanguage": "pt-AO",
          "isPartOf": {"@id": f"{SITE}/#site"}, "publisher": {"@id": f"{SITE}/#org"}, "dateModified": n["data"]}
    if tipo in ("Dataset", "DataCatalog"):
        no["spatialCoverage"] = {"@type": "Country", "name": "Angola"}
        no["isAccessibleForFree"] = True
        no["license"] = "https://creativecommons.org/licenses/by/4.0/"
        no["creator"] = {"@id": f"{SITE}/#org"}
    if pag == "orcamento":
        no["temporalCoverage"] = "2011/2027"
        no["distribution"] = [{"@type": "DataDownload", "encodingFormat": "application/json",
                               "contentUrl": f"{SITE}/static/dados/s/oge_despesa_total.json"}]
    if pag == "regional":
        no["distribution"] = [{"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{SITE}/static/dados/censo2024.json"},
                              {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{SITE}/static/dados/oge-2027-local.json"}]
    if pag == "documentos":
        no["distribution"] = [{"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{SITE}/static/dados/documentos.json"}]
    if pag == "api":
        no["documentation"] = f"{SITE}/docs"
    return base | no


def bloco(pag, titulo, desc, tipo, n):
    url = SITE + "/" if pag == "index" else f"{SITE}/{pag}.html"
    e = lambda s: html.escape(s, quote=True)
    t = titulo if pag == "index" else f"{titulo} · Dados da Banda"
    linhas = [
        f'<meta name="description" content="{e(desc)}">',
        f'<link rel="canonical" href="{url}">',
        '<meta property="og:site_name" content="Dados da Banda">',
        '<meta property="og:locale" content="pt_AO">',
        '<meta property="og:type" content="website">',
        f'<meta property="og:title" content="{e(t)}">',
        f'<meta property="og:description" content="{e(desc)}">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:image" content="{SITE}/og-image.png">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{e(t)}">',
        f'<meta name="twitter:description" content="{e(desc)}">',
        f'<meta name="twitter:image" content="{SITE}/og-image.png">',
        '<link rel="icon" type="image/svg+xml" href="/favicon.svg">',
        '<meta name="theme-color" content="#14274E">',
        f'<script type="application/ld+json">{json.dumps(jsonld(pag, titulo, desc, tipo, url, n), ensure_ascii=False)}</script>',
    ]
    if pag == "404":
        linhas = ['<meta name="robots" content="noindex">']
    return "<!-- seo -->\n" + "\n".join(linhas) + "\n<!-- /seo -->\n"


def main():
    n = numeros()
    pags = paginas(n)
    pags["404"] = ("Página não encontrada", "Página não encontrada.", "WebPage")
    for f in sorted(PUB.glob("*.html")):
        pag = f.stem
        if pag not in pags:
            print("sem metas:", f.name)
            continue
        titulo, desc, tipo = pags[pag]
        assert len(desc) <= 300, f.name
        t = f.read_text(encoding="utf-8")
        t = re.sub(r"<!-- seo -->.*?<!-- /seo -->\n?", "", t, flags=re.S)
        # metas antigas soltas que o bloco substitui
        t = re.sub(r'\s*<meta name="description"[^>]*>', "", t)
        t = re.sub(r'\s*<link rel="canonical"[^>]*>', "", t)
        t = t.replace("</title>\n", "</title>\n" + bloco(pag, titulo, desc, tipo, n), 1) if "</title>\n" in t \
            else t.replace("</title>", "</title>\n" + bloco(pag, titulo, desc, tipo, n), 1)
        f.write_text(t, encoding="utf-8")
    llms(n)
    print(f"metas escritas: {n}")


def llms(n):
    """public/llms.txt: resumo do site para assistentes de IA (proposta llmstxt.org)."""
    cat = json.loads((DADOS / "catalogo.json").read_text(encoding="utf-8"))
    doc = json.loads((DADOS / "documentos.json").read_text(encoding="utf-8"))
    def ultimo(sid):
        try:
            s = json.loads((DADOS / "s" / f"{sid}.json").read_text(encoding="utf-8"))
            o = s["observacoes"][-1]
            v = f"{o['valor']:,.10g}".replace(",", " ").replace(".", ",")
            return f"{v} {s.get('unidade', '')} ({o['periodo']}, {s.get('fonte', '')})".replace("  ", " ")
        except Exception:
            return None
    factos = [(r, ultimo(i)) for r, i in [
        ("Inflação mensal nacional (IPCN)", "ine_ipcn_variacao_mensal"),
        ("Inflação homóloga (IPCN)", "ine_ipcn_homologa"),
        ("Câmbio USD/AOA", "bna_cambio_usd"),
        ("Taxa BNA", "bna_taxa_diretora"),
        ("Despesa total do OGE", "oge_despesa_total"),
        ("População residente, Censo 2024", "censo_populacao"),
    ]]
    temas = {}
    for s in cat["series"]:
        temas[s.get("tema") or "outros"] = temas.get(s.get("tema") or "outros", 0) + 1
    L = [
        "# Dados da Banda",
        "",
        f"> Dados abertos sobre Angola. {n['series']} séries estatísticas oficiais e {n['docs']} documentos de {n['orgs']} organismos do Estado, "
        "cada valor com fonte, unidade e data de recolha. Projecto independente, código aberto, em português.",
        "",
        "Para citar: \"Dados da Banda, a partir de <fonte original>, consultado em <data>\". A fonte original de cada série vem na ficha e na API.",
        f"Catálogo actualizado em {cat['atualizado'][:10]}.",
        "",
        "## Valores recentes",
        "",
    ] + [f"- {r}: {v}" for r, v in factos if v] + [
        "",
        "## Páginas",
        "",
        f"- [Painel macroeconómico]({SITE}/painel.html): inflação, câmbio, taxa BNA, PIB, dívida e OGE",
        f"- [Orçamento Geral do Estado 2011-2027]({SITE}/orcamento.html): despesa por função, execução (Conta Geral do Estado), dívida, receita petrolífera, OGE 2027 por província",
        f"- [Angola por província]({SITE}/regional.html): 21 províncias, população do Censo 2024, OGE 2027 por habitante, inflação provincial",
        f"- [Documentos oficiais]({SITE}/documentos.html): {n['docs']} documentos (MINFIN, INE, BNA, UGD, Diário da República, Tribunal de Contas) e o que falta publicar",
        f"- [Catálogo de séries]({SITE}/series.html): as {n['series']} séries por tema",
        f"- [Fontes]({SITE}/fontes.html): inventário das fontes de dados sobre Angola",
        f"- [Metodologia]({SITE}/metodologia.html): recolha, unidades, revisões e limites",
        f"- [Correcções]({SITE}/correcoes.html): erros confirmados e corrigidos",
        "",
        "## Dados em ficheiro (JSON, sem chave)",
        "",
        f"- [Catálogo de séries]({SITE}/static/dados/catalogo.json)",
        f"- Uma série: {SITE}/static/dados/s/<id>.json (ex.: [inflação mensal]({SITE}/static/dados/s/ine_ipcn_variacao_mensal.json))",
        f"- Ficha legível de uma série: {SITE}/serie/<id>",
        f"- [Catálogo de documentos]({SITE}/static/dados/documentos.json)",
        f"- [Censo 2024 por província e município]({SITE}/static/dados/censo2024.json)",
        f"- [OGE 2027 por província]({SITE}/static/dados/oge-2027-local.json)",
        "",
        "## API",
        "",
        f"- [Documentação]({SITE}/api.html) e [OpenAPI]({SITE}/openapi.json)",
        f"- {SITE}/v1/series, {SITE}/v1/series/<id>/observacoes?de=AAAA-MM&formato=csv",
        "",
        "## Séries por tema",
        "",
    ] + [f"- {t}: {k}" for t, k in sorted(temas.items(), key=lambda x: -x[1])] + [""]
    (PUB / "llms.txt").write_text("\n".join(L), encoding="utf-8")


if __name__ == "__main__":
    main()
