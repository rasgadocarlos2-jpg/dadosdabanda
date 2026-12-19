import json
from pathlib import Path
"""A API e o site leem os ficheiros estáticos em public/static/dados."""
from fastapi.testclient import TestClient

from app.api.auth import Limitador
from app.api.main import app

app.state.limitador = Limitador()
c = TestClient(app)


def test_saude_conta_series():
    r = c.get("/saude").json()
    assert r["estado"] == "ok" and r["series"] > 200


def test_fontes_e_series():
    fontes = {f["id"]: f for f in c.get("/v1/fontes").json()}
    assert "minfin" in fontes and fontes["minfin"]["series"] > 0
    ids = {s["id"] for s in c.get("/v1/series").json()}
    assert {"oge_despesa_total", "ine_ipcn_variacao_mensal", "bna_cambio_usd", "censo_populacao"} <= ids


def test_oge_2027_soma_e_unidades():
    o = {x["periodo"]: x["valor"] for x in c.get("/v1/series/oge_despesa_total/observacoes").json()["observacoes"]}
    assert o["2026"] == 33240.8 and o["2027"] == 37337.3  # mil milhões Kz, como as restantes séries do OGE
    enc = c.get("/v1/series/oge_encargos_financeiros/observacoes?de=2027").json()["observacoes"]
    assert enc == [{"periodo": "2027", "valor": 16393.17, "recolhido_em": enc[0]["recolhido_em"]}]


def test_filtro_csv_e_erros():
    r = c.get("/v1/series/oge_educacao/observacoes?formato=csv&de=2025")
    assert r.headers["content-type"].startswith("text/csv")
    assert len(r.text.strip().splitlines()) == 4
    assert c.get("/v1/series/nao_existe/observacoes").status_code == 404
    assert c.get("/v1/series/ERRADO!/observacoes").status_code in (400, 404)


def test_lote_comparar_e_ficha():
    l = c.get("/v1/lote?series=oge_saude&series=nao_existe&de=2026").json()
    assert [o["periodo"] for o in l["oge_saude"]["observacoes"]] == ["2026", "2027"] and l["nao_existe"]["observacoes"] == []
    comp = c.get("/v1/comparar?series=wb_inflacao&series=imf_inflacao").json()
    assert len(comp["series"]) == 2 and comp["linhas"]
    f = c.get("/serie/oge_despesa_total")
    assert f.status_code == 200 and "Despesa total" in f.text


def test_erro_interno_nao_mostra_detalhe():
    assert "ref:" not in c.get("/v1/series/x/observacoes").text


def test_catalogo_de_documentos():
    import json
    from pathlib import Path
    d = json.loads(Path("public/static/dados/documentos.json").read_text(encoding="utf-8"))
    ids = {f["id"] for f in d["fontes"]}
    assert {"minfin", "ine", "bna", "ugd", "dr", "tcontas"} <= ids
    assert d["total"] == len(d["docs"]) == sum(f["total"] for f in d["fontes"])
    assert all(x["t"] and x["f"] in ids and (x.get("u") or x.get("p")) for x in d["docs"])
    assert all(u.startswith("https://") for x in d["docs"] for u in (x.get("u"), x.get("p")) if u)
    for f in d["fontes"]:
        for g in f["grupos"]:
            cob = g.get("cobertura")
            if cob:
                assert 0 <= cob["presentes"] <= cob["esperados"]


def test_mapa_21_provincias_liga_a_dados():
    import json
    from pathlib import Path
    m = json.loads(Path("public/static/angola-provincias.json").read_text(encoding="utf-8"))["provincias"]
    assert len(m) == 21
    censo = {p["nome"] for p in json.loads(Path("public/static/dados/censo2024.json").read_text(encoding="utf-8"))["provincias"]}
    assert {p["nome"] for p in m.values()} == censo
    assert all(Path(f"public/static/dados/s/{p['ipcn']}.json").exists() and p["d"].startswith("M") for p in m.values())


def test_paginas_tem_metas_estaticas():
    from pathlib import Path
    for f in Path("public").glob("*.html"):
        t = f.read_text(encoding="utf-8")
        if f.stem in ("diploma", "embed"):  # embed: vai dentro de outros sites, noindex
            continue
        assert "<!-- seo -->" in t, f.name
        if f.stem != "404":
            assert '<meta name="description"' in t and '<link rel="canonical"' in t and "application/ld+json" in t, f.name


def test_eleicoes_2022_totais_batem():
    d = json.loads(Path("public/static/dados/eleicoes-2022.json").read_text(encoding="utf-8"))
    assert sum(p[1] for p in d["partidos"]) == d["validos"]
    assert d["validos"] + d["brancos"] + d["nulos"] == d["votantes"]
    assert sum(p[2] for p in d["partidos"]) == 220


def test_alertas_e_emprego():
    a = json.loads(Path("public/static/dados/alertas.json").read_text(encoding="utf-8"))
    assert {"coleccoes_paradas", "site_atrasado", "series_antigas", "revisoes"} <= set(a)
    e = json.loads(Path("public/static/dados/s/ine_iea_desemprego.json").read_text(encoding="utf-8"))
    assert e["periodicidade"] == "trimestral" and e["observacoes"][-1]["periodo"] == "2026-09"


def test_execucao_provincias_soma_o_total():
    d = json.loads(Path("public/static/dados/oge-execucao-provincias.json").read_text(encoding="utf-8"))
    for ano, a in d["anos"].items():
        soma = sum(v["pago"] for v in a["provincias"].values()) + sum(v["pago"] for v in a["fora_das_provincias"].values())
        assert abs(soma - a["total"]["pago"]) < 1, ano
        assert len(a["provincias"]) == 18, ano


def test_cobertura_segue_o_ritmo_recente():
    import sys
    sys.path.insert(0, "scripts/dados")
    import documentos as D
    titulos = [f"Boletim {n}.º trimestre {a}" for a in (2018, 2019) for n in (1, 2, 3, 4)] + \
              [f"Boletim {s} semestre {a}" for a in (2022, 2023, 2024) for s in ("I", "II")]
    c = D.cobertura([{"_p": D.periodo(t)} for t in titulos])
    assert c["periodicidade"] == "semestral" and c["ate"] == "2.º semestre 2024"
