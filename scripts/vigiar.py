"""Vigia as fontes: o que deixou de ser publicado, o que mudou e onde o site ficou para trás.

Escreve public/static/dados/alertas.json, que alimenta a página /estado.html.
Com --novos FICHEIRO compara com uma versão anterior do alertas.json e escreve em
markdown só os alertas novos (o workflow semanal abre um issue no GitHub com eles).

Uso: python scripts/vigiar.py [--novos alertas_anteriores.json]
"""
import json
import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DADOS = RAIZ / "public" / "static" / "dados"
SAIDA = DADOS / "alertas.json"
HOJE = date.today()
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto",
         "setembro", "outubro", "novembro", "dezembro"]

# Quanto tempo depois do fim do período é normal ainda não haver publicação (meses).
TOLERANCIA_DOCS = {"mensal": 3, "trimestral": 7, "semestral": 10, "anual": 20}
TOLERANCIA_SERIES = {"mensal": 3, "trimestral": 6, "anual": 36, "quinquenal": 66}
# Séries do site que dependem de uma colecção de documentos: se a colecção já tem um período
# mais recente do que a série, o site ficou para trás.
SERIE_COLECCAO = {"ine_ipcn_": ("ine", "Índice de Preços no Consumidor Nacional (IPCN)"),
                  "ine_iea_": ("ine", "Inquérito ao Emprego em Angola (IEA)")}
DIAS_REVISOES = 120


def fim_periodo(rotulo: str) -> date | None:
    """'Novembro 2026' → 2026-11-30; '2.º trimestre 2026' → 2026-06-30; '2026-09' → 2026-09-30; '2025' → 2025-12-31."""
    s = str(rotulo).strip().lower()
    if m := re.fullmatch(r"(\d{4})-(\d{2})(?:-\d{2})?", s):
        a, mm = int(m.group(1)), int(m.group(2))
    elif m := re.fullmatch(r"(\d)\.º trimestre (\d{4})", s):
        a, mm = int(m.group(2)), int(m.group(1)) * 3
    elif m := re.fullmatch(r"(\d)\.º semestre (\d{4})", s):
        a, mm = int(m.group(2)), int(m.group(1)) * 6
    elif m := re.fullmatch(r"([a-zç]+) (\d{4})", s):
        if m.group(1) not in MESES:
            return None
        a, mm = int(m.group(2)), MESES.index(m.group(1)) + 1
    elif re.fullmatch(r"\d{4}", s):
        a, mm = int(s), 12
    else:
        return None
    seguinte = date(a + (mm == 12), mm % 12 + 1, 1)
    return date.fromordinal(seguinte.toordinal() - 1)


def meses_desde(d: date) -> int:
    return (HOJE.year - d.year) * 12 + HOJE.month - d.month


def construir() -> dict:
    cat = json.loads((DADOS / "catalogo.json").read_text(encoding="utf-8"))
    docs = json.loads((DADOS / "documentos.json").read_text(encoding="utf-8"))
    ano_atual = HOJE.year

    # 1. Documentos: colecções regulares que deixaram de sair
    paradas = []
    for f in docs["fontes"]:
        for g in f["grupos"]:
            c = g.get("cobertura")
            if not c or c["periodicidade"] not in TOLERANCIA_DOCS:
                continue
            fim = fim_periodo(c["ate"])
            if not fim:
                continue
            atraso = meses_desde(fim)
            tol = TOLERANCIA_DOCS[c["periodicidade"]]
            # Se a fonte publicou algo da colecção há pouco tempo, não está parada: o título é que não
            # tem período legível (ex.: "Relatório da Balança de Pagamentos" sem trimestre).
            ultimo = g.get("ultimo")
            if ultimo and re.fullmatch(r"\d{4}-\d{2}-\d{2}", ultimo) and meses_desde(date.fromisoformat(ultimo)) <= tol:
                continue
            if atraso > tol:
                paradas.append({"fonte": f["sigla"], "fonte_id": f["id"], "coleccao": g["nome"],
                                "periodicidade": c["periodicidade"], "ultimo_periodo": c["ate"],
                                "meses": atraso, "ultima_publicacao": g.get("ultimo")})
    paradas.sort(key=lambda x: -x["meses"])

    # 2. Séries do site que ficaram para trás da própria fonte
    coleccoes = {(f["id"], g["nome"]): g for f in docs["fontes"] for g in f["grupos"]}
    para_tras = []
    for s in cat["series"]:
        for pref, chave in SERIE_COLECCAO.items():
            g = coleccoes.get(chave)
            if not s["id"].startswith(pref) or not g or not g.get("cobertura"):
                continue
            na_fonte, no_site = fim_periodo(g["cobertura"]["ate"]), fim_periodo(s["fim"])
            if na_fonte and no_site and na_fonte > no_site:
                para_tras.append({"id": s["id"], "nome": s["nome"], "coleccao": chave[1], "no_site": s["fim"],
                                  "na_fonte": g["cobertura"]["ate"], "fonte": s["fonte"]})
    # Muitas séries com o mesmo atraso (IPC das províncias): um alerta só, com a contagem.
    agrupados = {}
    for x in para_tras:
        k = (x["no_site"], x["na_fonte"], x["fonte"])
        agrupados.setdefault(k, []).append(x)
    para_tras = [{**v[0], "nome": v[0]["nome"] if len(v) == 1 else v[0]["coleccao"], "series": len(v),
                  "ids": [y["id"] for y in v]} for v in agrupados.values()]

    # 3. Séries sem dados novos há muito tempo (fonte parada ou com grande atraso)
    antigas = []
    for s in cat["series"]:
        tol = TOLERANCIA_SERIES.get(s["periodicidade"])
        fim = fim_periodo(s["fim"])
        if not tol or not fim or int(str(s["fim"])[:4]) > ano_atual:
            continue
        atraso = meses_desde(fim)
        if atraso > tol:
            antigas.append({"id": s["id"], "nome": s["nome"], "fonte": s["fonte"], "ultimo_periodo": s["fim"],
                            "periodicidade": s["periodicidade"], "meses": atraso})
    antigas.sort(key=lambda x: -x["meses"])

    # 4. Valores já publicados que a fonte mudou
    revisoes = []
    for f in sorted((DADOS / "s").glob("*.json")):
        s = json.loads(f.read_text(encoding="utf-8"))
        for r in s.get("revisoes", []):
            try:
                dias = (HOJE - date.fromisoformat(r["data"])).days
            except (KeyError, ValueError):
                continue
            if dias <= DIAS_REVISOES:
                revisoes.append({"id": s["id"], "nome": s["nome"], "fonte": s.get("fonte"), **r})
    revisoes.sort(key=lambda x: (x["data"], x["id"]), reverse=True)

    return {"gerado": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "regras": {"documentos_meses": TOLERANCIA_DOCS, "series_meses": TOLERANCIA_SERIES,
                       "revisoes_dias": DIAS_REVISOES},
            "coleccoes_paradas": paradas, "site_atrasado": para_tras,
            "series_antigas": antigas, "revisoes": revisoes[:300]}


def chaves(a: dict) -> set:
    return ({("parada", x["fonte_id"], x["coleccao"]) for x in a.get("coleccoes_paradas", [])}
            | {("atrasado", x["id"], x["na_fonte"]) for x in a.get("site_atrasado", [])}
            | {("revisao", x["id"], x["periodo"], x.get("data")) for x in a.get("revisoes", [])})


def resumo_novos(atual: dict, anterior: dict) -> str:
    novos = chaves(atual) - chaves(anterior)
    if not novos:
        return ""
    linhas = ["Alertas novos desta semana (ver https://dadosdabanda.vercel.app/estado.html):", ""]
    for x in atual["site_atrasado"]:
        if ("atrasado", x["id"], x["na_fonte"]) in novos:
            linhas.append(f"- **Site atrasado:** {x['nome']} ({x['series']} séries) está em {x['no_site']}, "
                          f"mas a fonte já publicou {x['na_fonte']}.")
    for x in atual["coleccoes_paradas"]:
        if ("parada", x["fonte_id"], x["coleccao"]) in novos:
            linhas.append(f"- **Colecção parada:** {x['fonte']}, {x['coleccao']}: último período {x['ultimo_periodo']} "
                          f"({x['meses']} meses).")
    for x in atual["revisoes"]:
        if ("revisao", x["id"], x["periodo"], x.get("data")) in novos:
            linhas.append(f"- **Valor revisto:** {x['nome']} ({x['periodo']}): {x['antes']} → {x['depois']}.")
    return "\n".join(linhas) + "\n"


def main():
    atual = construir()
    if "--novos" in sys.argv:
        caminho = Path(sys.argv[sys.argv.index("--novos") + 1])
        anterior = json.loads(caminho.read_text(encoding="utf-8")) if caminho.exists() and caminho.stat().st_size else {}
        sys.stdout.write(resumo_novos(atual, anterior))
    SAIDA.write_text(json.dumps(atual, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{len(atual['coleccoes_paradas'])} colecções paradas, {len(atual['site_atrasado'])} atrasos do site, "
          f"{len(atual['series_antigas'])} séries antigas, {len(atual['revisoes'])} revisões → {SAIDA}", file=sys.stderr)


if __name__ == "__main__":
    main()
