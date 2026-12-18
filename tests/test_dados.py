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
    assert o["2026"] == 33.2408 and o["2027"] == 37.3373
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
