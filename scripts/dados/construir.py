"""Constrói a camada de dados estática do site: public/static/dados/.

    python scripts/dados/construir.py            # tudo
    python scripts/dados/construir.py wb owid    # só algumas fontes

Cada série vira public/static/dados/s/<id>.json. O catálogo (metadados e último
valor de cada série) fica em public/static/dados/catalogo.json. Quando um valor
já publicado muda, a alteração fica registada em "revisoes" do ficheiro da série,
para nada ser reescrito em silêncio.
"""
import csv
import io
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import httpx

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import defs_api as D  # noqa: E402
import fontes as F  # noqa: E402

RAIZ = AQUI.parents[1]
SAIDA = RAIZ / "public" / "static" / "dados"
SERIES_DIR = SAIDA / "s"
AGORA = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
UA = {"User-Agent": "DadosDaBanda/1.0 (dados abertos sobre Angola)"}
cliente = httpx.Client(timeout=60, headers=UA, follow_redirects=True)


def get(url, params=None, tentativas=3):
    for n in range(tentativas):
        try:
            r = cliente.get(url, params=params)
            if r.status_code in (429, 500, 502, 503, 504):
                raise httpx.HTTPStatusError(str(r.status_code), request=r.request, response=r)
            r.raise_for_status()
            return r
        except httpx.HTTPError:
            if n == tentativas - 1:
                raise
            time.sleep(2 * 2 ** n)


# ---------- recolectores: devolvem lista de (periodo, valor) ----------

def rec_wb(codigo, fonte_wb=None):
    params = {"format": "json", "per_page": 500, "date": "1960:2030"}
    if fonte_wb:
        params["source"] = fonte_wb
    d = get(f"https://api.worldbank.org/v2/country/AGO/indicator/{codigo}", params).json()
    if not isinstance(d, list) or len(d) < 2 or not d[1]:
        return []
    return sorted((str(r["date"]), float(r["value"])) for r in d[1] if r.get("value") is not None)


def rec_imf(codigo):
    d = get(f"https://www.imf.org/external/datamapper/api/v1/{codigo}/AGO").json()
    v = (d.get("values") or {}).get(codigo, {}).get("AGO", {})
    return sorted((str(a), float(x)) for a, x in v.items() if x is not None)


def rec_owid(slug):
    t = get(f"https://ourworldindata.org/grapher/{slug}.csv", {"country": "AGO", "useColumnShortNames": "true"}).text
    linhas = list(csv.reader(io.StringIO(t)))
    if not linhas or linhas[0][:3] != ["entity", "code", "year"] and linhas[0][:3] != ["Entity", "Code", "Year"]:
        return []
    saida = []
    for l in linhas[1:]:
        if len(l) < 4 or l[1] != "AGO":
            continue
        for p in l[3:]:
            try:
                saida.append((str(int(l[2])), float(p)))
                break
            except ValueError:
                continue
    return sorted(saida)


def rec_who(codigo):
    d = get(f"https://ghoapi.azureedge.net/api/{codigo}", {"$filter": "SpatialDim eq 'AGO'"}).json()
    por_ano = {}
    for r in d.get("value", []):
        if r.get("NumericValue") is None or r.get("TimeDim") is None:
            continue
        dims = {r.get("Dim1"), r.get("Dim2"), r.get("Dim3")} - {None}
        if dims and not dims & {"SEX_BTSX", "BTSX", "RESIDENCEAREATYPE_TOTL", "AGEGROUP_YEARS18-PLUS"}:
            if any(x and x.startswith("SEX_") for x in dims):
                continue
        por_ano.setdefault(str(r["TimeDim"]), float(r["NumericValue"]))
    return sorted(por_ano.items())


def rec_ilo(indicador, filtros):
    t = get("https://rplumber.ilo.org/data/indicator/", {"id": indicador, "ref_area": "AGO", "format": ".csv",
                                                          "type": "code", **filtros}).text
    por_ano = {}
    for r in csv.DictReader(io.StringIO(t)):
        if any(r.get(k) and r.get(k) != v for k, v in filtros.items()):
            continue
        try:
            por_ano.setdefault(str(r["time"])[:4], float(r["obs_value"]))
        except (KeyError, ValueError, TypeError):
            continue
    return sorted(por_ano.items())


def rec_frankfurter():
    d = get("https://api.frankfurter.dev/v2/rates", {"base": "aoa", "providers": "bna", "from": "2004-01-01",
                                                      "group": "month"}).json()
    por = {}
    for r in d:
        if r.get("rate"):
            por.setdefault(r["quote"], []).append((str(r["date"])[:7], round(1 / float(r["rate"]), 4)))
    return por


# ---------- escrita ----------

def escrever(meta, obs):
    """meta: id, nome, unidade, tema, fonte_id, url_consulta, periodicidade, notas."""
    SERIES_DIR.mkdir(parents=True, exist_ok=True)
    f = SERIES_DIR / f"{meta['id']}.json"
    anterior = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    velho = {o["periodo"]: o["valor"] for o in anterior.get("observacoes", [])}
    revisoes = anterior.get("revisoes", [])
    for p, v in obs:
        if p in velho and abs(velho[p] - v) > max(1e-6, abs(velho[p]) * 1e-6):
            revisoes.append({"periodo": p, "antes": velho[p], "depois": v, "data": AGORA[:10]})
    mudou = {p: v for p, v in obs} != velho
    fonte = F.POR_ID[meta["fonte_id"]]
    corpo = {
        "id": meta["id"], "nome": meta["nome"], "unidade": meta["unidade"],
        "periodicidade": meta.get("periodicidade") or ("mensal" if obs and len(obs[0][0]) == 7 else "anual"),
        "tema": meta["tema"], "fonte_id": meta["fonte_id"], "fonte": fonte["nome"],
        "url_consulta": meta.get("url_consulta") or fonte["url"], "notas": meta.get("notas"),
        "recolhido_em": AGORA if mudou or not anterior else anterior.get("recolhido_em", AGORA),
        "observacoes": [{"periodo": p, "valor": v} for p, v in obs],
        "revisoes": revisoes[-200:],
    }
    f.write_text(json.dumps(corpo, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return corpo


def correr(tarefas):
    """tarefas: lista de (meta, função sem argumentos). Corre em paralelo."""
    ok, vazias, erros = [], [], []

    def um(t):
        meta, fn = t
        try:
            obs = fn()
        except Exception as e:  # noqa: BLE001
            return meta, None, str(e)[:160]
        return meta, obs, None

    with ThreadPoolExecutor(max_workers=8) as ex:
        for meta, obs, erro in ex.map(um, tarefas):
            if erro:
                erros.append((meta["id"], erro))
            elif not obs:
                vazias.append(meta["id"])
            else:
                escrever(meta, obs)
                ok.append(meta["id"])
    return ok, vazias, erros


def tarefas_api(quais):
    t = []
    if "wb" in quais:
        for i, c, n, u, tema in D.WB:
            t.append(({"id": i, "nome": n, "unidade": u, "tema": tema, "fonte_id": "banco_mundial",
                       "url_consulta": f"https://data.worldbank.org/indicator/{c}?locations=AO"},
                      (lambda c=c: [(a, round(v / 1e9, 9)) for a, v in rec_wb(c)]) if i == "wb_pib_kz"
                      else (lambda c=c: rec_wb(c))))
        for i, c, n, u, tema in D.WGI:
            t.append(({"id": i, "nome": n, "unidade": u, "tema": tema, "fonte_id": "wgi",
                       "url_consulta": "https://www.worldbank.org/en/publication/worldwide-governance-indicators"},
                      lambda c=c: rec_wb(c, 3)))
        for i, c, n, u, tema in D.IDS:
            t.append(({"id": i, "nome": n, "unidade": u, "tema": tema, "fonte_id": "wb_ids",
                       "url_consulta": "https://datatopics.worldbank.org/debt/ids/country/AGO"},
                      lambda c=c: rec_wb(c, 6)))
    if "imf" in quais:
        for i, c, n, u, tema in D.IMF:
            t.append(({"id": i, "nome": n, "unidade": u, "tema": tema, "fonte_id": "fmi",
                       "url_consulta": f"https://www.imf.org/external/datamapper/{c}@WEO/AGO",
                       "notas": "Os anos mais recentes são projecções do FMI."},
                      lambda c=c: rec_imf(c)))
    if "owid" in quais:
        for i, c, n, u, tema in D.OWID:
            t.append(({"id": i, "nome": n, "unidade": u, "tema": tema, "fonte_id": "our_world_in_data",
                       "url_consulta": f"https://ourworldindata.org/grapher/{c}?country=AGO"},
                      lambda c=c: rec_owid(c)))
    if "who" in quais:
        for i, c, n, u, tema in D.WHO:
            t.append(({"id": i, "nome": n, "unidade": u, "tema": tema, "fonte_id": "oms",
                       "url_consulta": f"https://www.who.int/data/gho/data/indicators/indicator-details/GHO/{c}"},
                      lambda c=c: rec_who(c)))
    if "ilo" in quais:
        for i, c, filtros, n, u, tema in D.ILO:
            t.append(({"id": i, "nome": n, "unidade": u, "tema": tema, "fonte_id": "oit",
                       "url_consulta": "https://ilostat.ilo.org/data/country-profiles/",
                       "notas": "Estimativas modeladas da OIT; os anos mais recentes são projecções."},
                      lambda c=c, f=filtros: rec_ilo(c, f)))
    return t


def construir_frankfurter():
    por = rec_frankfurter()
    ids = []
    for moeda, sid in [("USD", "bna_cambio_usd"), ("EUR", "bna_cambio_eur"), ("CNY", "bna_cambio_cny"),
                       ("ZAR", "bna_cambio_zar")]:
        if por.get(moeda):
            escrever({"id": sid, "nome": f"Câmbio de referência {moeda}/AOA (BNA)", "unidade": f"Kz por {moeda}",
                      "tema": "moeda", "fonte_id": "frankfurter_bna", "periodicidade": "mensal",
                      "notas": "Média mensal das taxas de referência do BNA, republicadas pela Frankfurter."},
                     sorted(por[moeda]))
            ids.append(sid)
    return ids


def catalogo():
    """Junta os metadados de todas as séries (sem observações) e a lista de fontes."""
    series = []
    for f in sorted(SERIES_DIR.glob("*.json")):
        s = json.loads(f.read_text(encoding="utf-8"))
        o = s["observacoes"]
        series.append({k: s[k] for k in ("id", "nome", "unidade", "periodicidade", "tema", "fonte_id", "fonte",
                                         "url_consulta", "recolhido_em")}
                      | {"inicio": o[0]["periodo"], "fim": o[-1]["periodo"], "ultimo": o[-1]["valor"],
                         "n": len(o), "revisoes": len(s.get("revisoes", []))})
    usadas = {s["fonte_id"] for s in series}
    fontes = [{**f, "series": sum(1 for s in series if s["fonte_id"] == f["id"]),
               "no_site": f.get("no_site") or ("sim" if f["id"] in usadas else "nao")} for f in F.FONTES]
    corpo = {"atualizado": AGORA, "series": series, "fontes": fontes, "temas": F.TEMAS}
    (SAIDA / "catalogo.json").write_text(json.dumps(corpo, ensure_ascii=False, separators=(",", ":")),
                                         encoding="utf-8")
    return len(series)


def sitemap():
    """Reescreve as entradas /serie/ do sitemap a partir do catálogo, mantendo as páginas."""
    f = RAIZ / "public" / "sitemap.xml"
    linhas = [l for l in f.read_text(encoding="utf-8").splitlines() if "<url>" in l and "/serie/" not in l]
    c = json.loads((SAIDA / "catalogo.json").read_text(encoding="utf-8"))
    linhas += [f'  <url><loc>https://dadosdabanda.vercel.app/serie/{s["id"]}</loc><lastmod>{s["recolhido_em"][:10]}</lastmod>'
               f'<priority>0.6</priority></url>' for s in sorted(c["series"], key=lambda s: s["id"])]
    f.write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                 + "\n".join(linhas) + "\n</urlset>\n", encoding="utf-8")


if __name__ == "__main__":
    import extra  # noqa: E402  (fontes angolanas e OGE)
    quais = set(sys.argv[1:]) or {"wb", "imf", "owid", "who", "ilo", "fx", "oge", "ine", "manuais"}
    ok, vazias, erros = correr(tarefas_api(quais))
    if "fx" in quais:
        try:
            ok += construir_frankfurter()
        except Exception as e:  # noqa: BLE001
            erros.append(("frankfurter", str(e)[:160]))
    ok += extra.construir(quais, escrever)
    n = catalogo()
    sitemap()
    print(f"séries escritas nesta corrida: {len(ok)}; catálogo com {n} séries")
    if vazias:
        print("sem dados para Angola (descartadas):", ", ".join(vazias))
    for i, e in erros:
        print("ERRO", i, e)
