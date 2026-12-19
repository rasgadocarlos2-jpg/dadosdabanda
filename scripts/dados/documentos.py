"""Catálogo de documentos oficiais de todas as fontes, com contagens e lacunas.

Recolhe as listas públicas de publicações de:
  - MINFIN (a partir de public/static/minfin-pdfs.json, já mantido no repositório)
  - INE (www.ine.gov.ao/publicacoes/Todas, todas as páginas, mais o ficheiro de cada publicação)
  - BNA (serviço de pesquisa do portal: lista "Relatórios")
  - UGD (CMS do MINFIN, portal-ugd)
  - Diário da República (portal DRO: edições em consulta gratuita)
  - Tribunal de Contas (páginas institucionais com PDF)

Escreve public/static/dados/documentos.json. Nada é descarregado além das páginas
de listagem; os PDFs ficam nos sites oficiais e o catálogo aponta para eles.

Uso: python scripts/dados/documentos.py            # lê os portais
     python scripts/dados/documentos.py --offline  # recalcula colecções e lacunas do último ficheiro
"""
from __future__ import annotations

import html
import json
import re
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from urllib.parse import unquote

import httpx

RAIZ = Path(__file__).resolve().parents[2]
SAIDA = RAIZ / "public" / "static" / "dados" / "documentos.json"
MINFIN = RAIZ / "public" / "static" / "minfin-pdfs.json"
UA = {"User-Agent": "Mozilla/5.0 (compatible; DadosDaBanda/1.0; +https://dadosdabanda.vercel.app/sobre)"}
c = httpx.Client(timeout=60, headers=UA, follow_redirects=True)

MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
         "agosto", "setembro", "outubro", "novembro", "dezembro"]
ORD = {"i": 1, "1": 1, "primeiro": 1, "ii": 2, "2": 2, "segundo": 2,
       "iii": 3, "3": 3, "terceiro": 3, "iv": 4, "4": 4, "quarto": 4}


def limpa(t: str) -> str:
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t or ""))).strip(" >-–|")


def periodo(titulo: str, ano_fallback: int | None = None):
    """Extrai o período de referência do título: ('M', ano, mês), ('T', ano, n), ('S', ano, n) ou ('A', ano)."""
    t = titulo.lower().replace("º", "").replace("°", "")
    anos = [int(a) for a in re.findall(r"\b(20[0-3]\d|199\d)\b", t)]
    ano = anos[-1] if anos else ano_fallback
    if ano is None:
        return None
    for i, m in enumerate(MESES):
        if re.search(rf"\b{m}\b", t):
            return ("M", ano, i + 1)
    m = re.search(r"\b(i{1,3}|iv|[1-4]|primeiro|segundo|terceiro|quarto)\s*trimestre", t)
    if m:
        return ("T", ano, ORD[m.group(1)])
    m = re.search(r"\b(i{1,2}|[12]|primeiro|segundo)\s*semestre", t)
    if m:
        return ("S", ano, ORD[m.group(1)])
    return ("A", ano)


def rotulo(p) -> str:
    if p[0] == "M":
        return f"{MESES[p[2]-1].capitalize()} {p[1]}"
    if p[0] == "T":
        return f"{p[2]}.º trimestre {p[1]}"
    if p[0] == "S":
        return f"{p[2]}.º semestre {p[1]}"
    return str(p[1])


def esperados(tipo: str, ini, fim):
    out = []
    if tipo == "A":
        return [("A", a) for a in range(ini[1], fim[1] + 1)]
    n = {"M": 12, "T": 4, "S": 2}[tipo]
    a, k = ini[1], ini[2]
    while (a, k) <= (fim[1], fim[2]):
        out.append((tipo, a, k))
        k += 1
        if k > n:
            a, k = a + 1, 1
    return out


def cobertura(docs: list[dict], tipo_forcado: str | None = None):
    """Para uma colecção periódica, devolve o intervalo coberto e os períodos em falta."""
    ps = [d["_p"] for d in docs if d.get("_p")]
    if len(ps) < 4:
        return None
    tipos = Counter(p[0] for p in ps)
    tipo, n = tipos.most_common(1)[0]
    # Se a fonte mudou de ritmo (ex.: BNA passou o Boletim Oficial de trimestral a semestral),
    # vale o ritmo das publicações mais recentes, e a cobertura conta só a partir dessa mudança.
    fim_mes = {"M": lambda p: p[2], "T": lambda p: p[2] * 3, "S": lambda p: p[2] * 6, "A": lambda p: 12}
    recentes = sorted(set(ps), key=lambda p: (p[1], fim_mes[p[0]](p)))[-4:]
    tipo_rec, n_rec = Counter(p[0] for p in recentes).most_common(1)[0]
    if not tipo_forcado and tipo_rec != tipo and n_rec >= 3 and tipo_rec != "A":
        tipo, n = tipo_rec, len(ps)
        ultimo_outro = max(((p[1], fim_mes[p[0]](p)) for p in ps if p[0] != tipo_rec), default=(0, 0))
        ps = [p for p in ps if p[0] == tipo_rec and (p[1], fim_mes[p[0]](p)) > ultimo_outro]
        if len(ps) < 2:
            return None
    if tipo_forcado:
        tipo = tipo_forcado
    elif n / len(ps) < 0.6:
        return None
    sel = sorted({p for p in ps if p[0] == tipo})
    if tipo == "M" and not tipo_forcado:
        meses = {p[2] for p in sel}
        if meses <= {3, 6, 9, 12}:  # publicações trimestrais com o nome do último mês
            tipo, sel = "T", sorted({("T", p[1], p[2] // 3) for p in sel})
        elif meses <= {6, 12}:
            tipo, sel = "S", sorted({("S", p[1], p[2] // 6) for p in sel})
    if len(sel) < (2 if tipo == "S" else 4):
        return None
    esp = esperados(tipo, sel[0], sel[-1])
    if not tipo_forcado and len(sel) / len(esp) < 0.3:
        return None  # sem ritmo regular claro: contar "faltas" seria inventar
    falta = [p for p in esp if p not in set(sel)]
    return {
        "periodicidade": {"M": "mensal", "T": "trimestral", "S": "semestral", "A": "anual"}[tipo],
        "de": rotulo(sel[0]), "ate": rotulo(sel[-1]),
        "esperados": len(esp), "presentes": len(esp) - len(falta),
        "faltam": [rotulo(p) for p in falta],
    }


# ---------------------------------------------------------------- MINFIN
CAT_MINFIN = {
    "lei": "Lei do OGE", "fundamentacao": "Relatório de Fundamentação",
    "despesa": "Mapas da despesa", "receita": "Mapas da receita",
    "estrategia": "Estratégia fiscal", "reoge": "Relatório de Execução (REOGE)",
    "cge": "Conta Geral do Estado", "outro": "Outros",
}


def minfin():
    d = json.loads(MINFIN.read_text(encoding="utf-8"))
    docs = []
    for p in d["pdfs"]:
        titulo = re.sub(r"\.pdf$", "", p["nome"], flags=re.I)
        per = periodo(titulo, p["ano"]) if p["cat"] == "reoge" else ("A", p["ano"])
        docs.append({"f": "minfin", "g": CAT_MINFIN.get(p["cat"], p["cat"]), "t": titulo,
                     "a": p["ano"], "u": p["url"], "_p": per})
    return docs


# ---------------------------------------------------------------- INE
SIGLAS_INE = {
    "IPCN": "Índice de Preços no Consumidor Nacional (IPCN)",
    "IPC": "Índice de Preços no Consumidor de Luanda (IPC)",
    "IPG": "Índice de Preços Grossista (IPG)",
    "IPP": "Índice de Preços no Produtor (IPP)",
    "IPMC": "Índice de Preços dos Materiais de Construção (IPMC)",
    "IPI": "Índice de Produção Industrial (IPI)",
    "IPEI": "Índice de Preços de Exportação e Importação (IPEI)",
    "ICC": "Inquérito de Conjuntura no Consumidor (ICC)",
    "ICE": "Inquérito de Conjuntura às Empresas (ICE)",
    "ECE": "Estatística do Comércio Externo (ECE)",
    "IEA": "Inquérito ao Emprego em Angola (IEA)",
    "ILACE": "Licenças Aprovadas para Construção de Edifícios (ILACE)",
}


REGRAS_INE = [
    (r"consumidor nacional|\bIPCN\b", "IPCN"),
    (r"pre[çc]os? (no |de |do )?grossist|pre[çc]os no grossita|\bIPG\b", "IPG"),
    (r"pre[çc]os? (no |do )?produtor|\bIPP\b", "IPP"),
    (r"materia(l|is) de constru|\bIPMC\b", "IPMC"),
    (r"exporta[çc][ãa]o e importa|\bIPEI\b", "IPEI"),
    (r"produ[çc][ãa]o industrial|\bIPI\b", "IPI"),
    (r"conjuntura no consumidor|\bICC\b", "ICC"),
    (r"conjuntura (econ[óo]mica )?[àa]s empresas|\bICE\b", "ICE"),
    (r"estat[íi]stica do com[ée]rcio externo|\bECE\b", "ECE"),
    (r"emprego em angola|\bIEA\b", "IEA"),
    (r"licen[çc]as aprovadas|\bILACE\b", "ILACE"),
]
OUTROS_INE = [
    (r"edif[íi]cios em (processo de )?constru|ITAEPC|IAEC", "Edifícios em construção (ITAEPC / IAEC)"),
    (r"recenseamento geral da popula[çc][ãa]o.*prov[íi]ncia", "Censo 2024: resultados por província"),
    (r"ICAPP|agro-?pecu[áa]ri", "Inquérito Contínuo Agro-Pecuário e Pescas (ICAPP)"),
    (r"IIMS", "Inquérito de Indicadores Múltiplos e de Saúde (IIMS)"),
    (r"com[ée]rcio externo", "Comércio Externo"),
    (r"contas nacionais|produto interno bruto|\bPIB\b", "Contas Nacionais (PIB)"),
    (r"estat[íi]sticas das empresas", "Estatísticas das Empresas"),
]


def grupo_ine(titulo: str) -> str:
    """Junta variantes do mesmo produto (ex.: "IPCN", "Índice de Preço do Consumidor Nacional - IPCN")."""
    sufixo = ""
    if re.search(r"(?i)nota (de|a|à) imprensa|folha de informa", titulo):
        sufixo = " — notas de imprensa"
    elif re.search(r"(?i)nota metodol", titulo):
        sufixo = " — notas metodológicas"
    for rx, sigla in REGRAS_INE:
        if re.search(rx, titulo, re.I if not rx.startswith("\\b") else 0):
            return SIGLAS_INE[sigla] + sufixo
    for rx, nome in OUTROS_INE:
        if re.search(rx, titulo, re.I):
            return nome + sufixo
    base = titulo.split(",")[0].strip() if "," in titulo else re.sub(r"\s*\b(19|20)\d\d\b.*$", "", titulo).strip()
    return (base.rstrip(" -–") or titulo) + sufixo


def ine():
    docs, vistos = [], set()
    for pag in range(1, 300):
        t = c.get("https://www.ine.gov.ao/publicacoes/Todas",
                  params={"pagina": pag, "titulo": "", "titulo2": "", "categori": "",
                          "tip": "", "anoreferencia": "", "periodo": ""}).text
        t = t.replace("ODI3Ng%3D%3D", "")  # ligação fixa do menu, não é publicação
        blocos = re.findall(r'<h5>\s*<a[^>]*detalhes/([A-Za-z0-9%]{4,})"[^>]*>(.*?)</a>.*?Publicado em:\s*(?:<[^>]+>\s*)*'
                            r'([0-9]{1,2}/[0-9]{1,2}/[0-9]{4})', t, re.S | re.I)
        if not blocos:
            break
        for cid, meio, data in blocos:
            if cid in vistos:
                continue
            vistos.add(cid)
            dd, mm, aa = data.split("/")
            docs.append({"id": cid, "t": limpa(meio), "d": f"{aa}-{int(mm):02d}-{int(dd):02d}"})
        time.sleep(0.3)
    print(f"  INE: {len(docs)} publicações na listagem", file=sys.stderr)

    def ficheiro(d):
        for _ in range(3):
            try:
                t = c.get(f"https://www.ine.gov.ao/publicacoes/detalhes/{d['id']}").text
                # só o bloco "Link para download" é desta publicação; o resto da página lista outras
                i = t.find("Link para download")
                if i < 0:
                    return []
                t = t[i:i + 3000]
                t = t[:t.find("<table")] if "<table" in t else t
                fs = re.findall(r'href="(/Arquivos/arquivosCarregados/[^"]+\.(?:pdf|xlsx?|zip))"', t, re.I)
                return sorted({"https://www.ine.gov.ao" + re.sub(r"/{2,}", "/", f) for f in fs})
            except httpx.HTTPError:
                time.sleep(2)
        return []

    with ThreadPoolExecutor(6) as ex:
        fichs = list(ex.map(ficheiro, docs))
    out = []
    for d, fs in zip(docs, fichs):
        titulo = d["t"]
        grupo = grupo_ine(titulo)
        pdf = next((f for f in fs if f.lower().endswith(".pdf")), fs[0] if fs else None)
        out.append({"f": "ine", "g": grupo, "t": titulo, "d": d["d"],
                    "u": pdf, "p": f"https://www.ine.gov.ao/publicacoes/detalhes/{d['id']}",
                    "x": [f for f in fs if f != pdf] or None, "_p": periodo(titulo)})
    return out


# ---------------------------------------------------------------- BNA
SLUG_BNA = {
    "Boletins Económicos": "boletins", "Boletins Estatísticos": "boletins", "Boletins Oficial": "boletins",
    "Relatório Anuais e Contas": "relatorio-anual-contas",
    "Relatorio de Supervisao da Conduta Financeira": "supervisao-conduta-financeira",
    "Relatório Bankita": "relatorio-bankita",
    "Relatório Da Actividade Sancionatória": "relatorio-atividade-sancionatoria",
    "Relatório da Evolução do Mercado Cambial": "relatorio-evolucao-mercado-cambial",
    "Relatório de Governação Corp. do B. Nacional": "relatorio-de-governacao",
    "Relatório dos Activos Externos": "relatorios-dos-activos-externos",
    "Relatórios de Análise de Conjuntura": "relatorios-de-analise-de-conjuntura",
    "Relatório da Balança de Pagamentos": "relatorio-balanca-pagamentos",
    "Relatório de Estabilidade Financeira": "relatorios-de-estabilidade-financeira",
    "RELATÓRIO SOBRE AS REMESSAS": "relatorios-remessas-outras-transferencias-pessoais",
    "Relatório das Reclamações apresentadas": "relatorio-reclamacoes-apresentadas-bna",
    "Estudos da Central de Balanços": "estudo-central-balanco",
    "Caderno de Inflação": "caderno-inflaccao",
    "Relatório do Fundo de Garantia de Depósitos": "relatorio-fundo-garantia-depositos",
    "Relatório sobre Cooperação Institucional": "relatorio_sobre_cooperacao_institucional",
}
NOME_BNA = {"Boletins Oficial": "Boletim Oficial", "Relatório Anuais e Contas": "Relatório Anual e Contas",
            "RELATÓRIO SOBRE AS REMESSAS": "Relatório sobre as Remessas",
            "Relatorio de Supervisao da Conduta Financeira": "Relatório de Supervisão da Conduta Financeira",
            "Relatório Da Actividade Sancionatória": "Relatório da Actividade Sancionatória",
            "Relatório de Governação Corp. do B. Nacional": "Relatório de Governação Corporativa"}


def bna():
    r = c.post("https://www.bna.ao/service/rest/generic/sharepoint/v2/search",
               json={"url": "Relatórios", "parameters": {
                   "$top": 5000, "$orderby": "DataDePublicacao desc",
                   "$filter": "Visualizar eq 1 and Idioma eq 'Português'"}})
    r.raise_for_status()
    out = []
    for x in r.json():
        cat = x.get("Categoria") or "Outros"
        slug = SLUG_BNA.get(cat)
        pagina = (f"https://www.bna.ao/#/pt/publicacoes-e-media/relatorios/{slug}/detalhe/{x['ID']}"
                  if slug else "https://www.bna.ao/#/pt/publicacoes-e-media/relatorios/boletins")
        ano = int(x["Ano"]) if x.get("Ano") else None
        titulo = limpa(x.get("Title") or "") or f"{NOME_BNA.get(cat, cat)} {ano or ''}".strip()
        out.append({"f": "bna", "g": NOME_BNA.get(cat, cat), "t": titulo,
                    "d": (x.get("DataDePublicacao") or "")[:10] or None,
                    "u": None, "p": pagina, "_p": periodo(titulo, ano)})
    return out


# ---------------------------------------------------------------- UGD
UGD = {
    "boletins-da-divida-publica": "Boletim Estatístico da Dívida Pública",
    "plano-anual-de-endividamento": "Plano Anual de Endividamento",
    "estrategia-de-endividamento": "Estratégia de Médio Prazo de Endividamento",
    "relatorios-de-titulos": "Relatório de Títulos do Tesouro",
    "relatorios-de-portal-do-investidor": "Relatório do Portal do Investidor",
    "leiloes": "Resultados de leilões de títulos",
    "diversos": "Diversos",
}


def ugd():
    out = []
    for esquema, grupo in UGD.items():
        r = c.get(f"https://cms.minfin.gov.ao/api/content/portal-ugd/{esquema}", params={"$top": 1000})
        if r.status_code != 200:
            continue
        for it in r.json().get("items", []):
            dd = it.get("data", {})
            titulo = limpa((dd.get("titulo") or {}).get("pt") or "")
            if esquema == "relatorios-de-titulos" and re.fullmatch(r"\d{4}", titulo):
                titulo = f"Relatório de Títulos do Tesouro {titulo}"
            fich = ((dd.get("ficheiro") or {}).get("iv") or [])
            data = ((dd.get("dataEmissao") or {}).get("iv") or it.get("created") or "")[:10] or None
            url = f"https://cms.minfin.gov.ao/api/assets/portal-ugd/{fich[0]}/" if fich else None
            out.append({"f": "ugd", "g": grupo, "t": titulo, "d": data, "u": url,
                        "p": f"https://ugd.minfin.gov.ao/publicacoes/{esquema}",
                        "_p": periodo(titulo, int(data[:4]) if data else None)})
    return out


# ---------------------------------------------------------------- Diário da República
def dr():
    t = c.get("https://diariodarepublica.gov.ao/").text
    eds = sorted({(int(a), int(n)) for a, n in re.findall(r"/dr/i-serie/(\d{4})/(\d+)", t)}, reverse=True)
    out = []
    for ano, n in eds:
        p = c.get(f"https://diariodarepublica.gov.ao/dr/i-serie/{ano}/{n}").text
        txt = limpa(p)
        m = re.search(r"N\.º\s*\d+\s*de\s*(\d{2})-(\d{2})-(\d{4})", txt)
        pg = re.search(r"PDF · ([\d,]+ [KM]B) · (\d+) páginas", txt)
        out.append({"f": "dr", "g": "Diário da República — I Série", "t": f"Diário da República, I Série, n.º {n}/{ano}",
                    "d": f"{m.group(3)}-{m.group(2)}-{m.group(1)}" if m else None,
                    "u": f"https://diariodarepublica.gov.ao/dr/i-serie/{ano}/{n}/pdf",
                    "p": f"https://diariodarepublica.gov.ao/dr/i-serie/{ano}/{n}",
                    "n": f"{pg.group(2)} páginas, {pg.group(1)}" if pg else None, "_ed": (ano, n)})
    return out


# ---------------------------------------------------------------- Tribunal de Contas
def tcontas():
    vistos, out = set(), []
    for pag in ["", "relatorios-e-contas-tca/", "documentos-institucionais/", "revistas/", "jurisprudencia/"]:
        t = c.get(f"https://tcontas.ao/{pag}").text
        for u in re.findall(r'href="(https://tcontas\.ao/wp-content/uploads/[^"]+\.pdf)"', t, re.I):
            if u in vistos:
                continue
            vistos.add(u)
            m = re.search(r"/uploads/(\d{4})/(\d{2})/", u)
            nome = unquote(u.rsplit("/", 1)[-1])[:-4].replace("-", " ").replace("_", " ")
            nome = re.sub(r"\s+", " ", nome).strip()
            if "PLANO ESTRAT" in nome.upper():
                nome = "Plano Estratégico do Tribunal de Contas"
            elif "FLUXOS CORTE" in nome.upper():
                k = re.search(r"CORTE (\d)", nome.upper())
                nome = f"Revista Fluxos da Corte, {k.group(1)}.ª edição" if k else "Revista Fluxos da Corte"
            elif "Revista" in nome:
                nome = "Revista Fluxos da Corte, 1.ª edição"
            out.append({"f": "tcontas", "g": "Publicações institucionais", "t": nome,
                        "d": f"{m.group(1)}-{m.group(2)}-01" if m else None, "u": u, "p": "https://tcontas.ao/documentos-institucionais/"})
    return out


FONTES = [
    {"id": "minfin", "sigla": "MINFIN", "nome": "Ministério das Finanças", "url": "https://www.minfin.gov.ao",
     "fn": minfin, "nota": "OGE aprovado (lei, fundamentação, mapas), propostas, REOGE e Conta Geral do Estado."},
    {"id": "ine", "sigla": "INE", "nome": "Instituto Nacional de Estatística", "url": "https://www.ine.gov.ao/Publicacoes/Todas",
     "fn": ine, "nota": "Todas as publicações listadas no portal do INE: índices de preços, inquéritos, censo, contas nacionais, anuários."},
    {"id": "bna", "sigla": "BNA", "nome": "Banco Nacional de Angola", "url": "https://www.bna.ao/#/pt/publicacoes-e-media/relatorios/boletins",
     "fn": bna, "nota": "Relatórios e boletins do BNA. O portal abre cada documento num visualizador; a ligação leva à página do documento."},
    {"id": "ugd", "sigla": "UGD", "nome": "Unidade de Gestão da Dívida Pública", "url": "https://ugd.minfin.gov.ao/publicacoes/boletins-da-divida-publica",
     "fn": ugd, "nota": "Boletins estatísticos da dívida, planos e estratégia de endividamento, leilões de títulos."},
    {"id": "dr", "sigla": "DR", "nome": "Diário da República (I Série)", "url": "https://diariodarepublica.gov.ao",
     "fn": dr, "nota": "O portal público mostra só as edições mais recentes da I Série. As edições antigas e as II e III Séries são pagas (JURISNET)."},
    {"id": "tcontas", "sigla": "TC", "nome": "Tribunal de Contas", "url": "https://tcontas.ao",
     "fn": tcontas, "nota": "Só publica revistas e o plano estratégico. Os pareceres sobre a Conta Geral do Estado e os acórdãos não estão no portal."},
]

# Fontes com documentos públicos que ainda não estão no catálogo (lacunas conhecidas, para a página).
POR_RECOLHER = [
    {"sigla": "ANPG", "nome": "Agência Nacional de Petróleo, Gás e Biocombustíveis", "url": "https://anpg.co.ao",
     "nota": "Relatórios anuais e estatísticas de produção. Portal sem lista estruturada."},
    {"sigla": "AGT", "nome": "Administração Geral Tributária", "url": "https://agt.minfin.gov.ao",
     "nota": "Estatísticas de cobrança e relatórios de actividade."},
    {"sigla": "CNE", "nome": "Comissão Nacional Eleitoral", "url": "https://www.cne.ao",
     "nota": "Actas de apuramento e resultados por província (2008, 2012, 2017, 2022)."},
    {"sigla": "AN", "nome": "Assembleia Nacional", "url": "https://www.parlamento.ao",
     "nota": "Pareceres das comissões sobre o OGE e a Conta Geral do Estado."},
    {"sigla": "IGAPE", "nome": "Instituto de Gestão de Activos e Participações do Estado", "url": "https://igape.minfin.gov.ao",
     "nota": "Relatórios do sector empresarial público e das privatizações (PROPRIV)."},
]

# Colecções com um número esperado conhecido que a regra automática não cobre.
ESPERADOS_FIXOS = {
    ("tcontas", "Pareceres sobre a Conta Geral do Estado"): {
        "periodicidade": "anual", "de": "2014", "ate": "2025", "esperados": 12, "presentes": 0,
        "faltam": [str(a) for a in range(2014, 2026)],
        "nota": "O Tribunal emite um parecer por cada CGE (Constituição, art. 162.º). Nenhum está publicado no portal."},
}


def offline(fid):
    """Relê os documentos de uma fonte do último documentos.json (sem rede), para recalcular colecções e lacunas."""
    antigos = json.loads(SAIDA.read_text(encoding="utf-8"))["docs"]
    out = []
    for d in antigos:
        if d["f"] != fid:
            continue
        d = dict(d)
        if fid == "minfin":
            d["_p"] = periodo(d["t"], d.get("a")) if d["g"] == CAT_MINFIN["reoge"] else ("A", d.get("a"))
        elif fid == "dr":
            m = re.search(r"n\.º (\d+)/(\d{4})", d["t"])
            d["_ed"] = (int(m.group(2)), int(m.group(1)))
        else:
            if fid == "ine":
                d["g"] = grupo_ine(d["t"])
            d["_p"] = periodo(d["t"], int(d["d"][:4]) if d.get("d") else None)
        out.append(d)
    return out


def main():
    sem_rede = "--offline" in sys.argv
    todos, fontes_out = [], []
    for f in FONTES:
        print(f"{f['sigla']}…", file=sys.stderr)
        try:
            docs = offline(f["id"]) if sem_rede else f["fn"]()
        except Exception as e:  # uma fonte em baixo não deita o catálogo abaixo
            print(f"  falhou: {e}", file=sys.stderr)
            antigos = json.loads(SAIDA.read_text(encoding="utf-8")) if SAIDA.exists() else {"docs": []}
            docs = [d for d in antigos["docs"] if d["f"] == f["id"]]
        grupos = defaultdict(list)
        for d in docs:
            grupos[d["g"]].append(d)
        gout = []
        for g, ds in sorted(grupos.items(), key=lambda kv: -len(kv[1])):
            item = {"nome": g, "total": len(ds)}
            cob = cobertura(ds, "A" if f["id"] == "minfin" and g != "Relatório de Execução (REOGE)" else None)
            if f["id"] == "minfin" and g in ("Mapas da despesa", "Mapas da receita", "Outros", "Estratégia fiscal"):
                cob = None  # vários mapas por ano: contar anos não diz o que falta
            if cob:
                item["cobertura"] = cob
            datas = sorted(d["d"] for d in ds if d.get("d"))
            if datas:
                item["ultimo"] = datas[-1]
            gout.append(item)
        extra = {}
        if f["id"] == "dr" and docs:
            ano, ult = max(d["_ed"] for d in docs)
            extra = {"edicoes_ano": ult, "ano": ano, "online": len(docs)}
            gout[0]["cobertura"] = {
                "periodicidade": "diária", "de": f"n.º 1/{ano}", "ate": f"n.º {ult}/{ano}",
                "esperados": ult, "presentes": len(docs), "faltam": [],
                "nota": f"Saíram {ult} edições da I Série em {ano}; o portal gratuito mostra {len(docs)}."}
        for (fid, g), cob in ESPERADOS_FIXOS.items():
            if fid == f["id"]:
                gout.append({"nome": g, "total": 0, "cobertura": cob})
        fontes_out.append({k: v for k, v in f.items() if k != "fn"} | {"total": len(docs), "grupos": gout} | extra)
        todos.extend(docs)

    for d in todos:
        for k in [k for k in d if k.startswith("_")]:
            d.pop(k)
        for k in [k for k, v in d.items() if v is None]:
            d.pop(k)
    todos.sort(key=lambda d: (d.get("d") or f"{d.get('a', 0)}-00-00"), reverse=True)

    faltam = sum(len(g["cobertura"]["faltam"]) for f in fontes_out for g in f["grupos"] if g.get("cobertura"))
    dr_fora = next((f["edicoes_ano"] - f["online"] for f in fontes_out if f["id"] == "dr" and "edicoes_ano" in f), 0)
    saida = {
        "atualizado": date.today().isoformat(),
        "total": len(todos),
        "com_ficheiro": sum(1 for d in todos if d.get("u")),
        "faltam_colecoes": faltam,
        "dr_fora_do_portal": dr_fora,
        "fontes": fontes_out,
        "por_recolher": POR_RECOLHER,
        "docs": todos,
    }
    SAIDA.write_text(json.dumps(saida, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{len(todos)} documentos, {faltam} em falta em colecções periódicas → {SAIDA}", file=sys.stderr)


if __name__ == "__main__":
    main()
