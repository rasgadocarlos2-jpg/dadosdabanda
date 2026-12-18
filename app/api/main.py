import csv
import io
import re
import time
from pathlib import Path

from fastapi import Body, Depends, FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles

from .. import dados
from ..supa import Supa, get_supa
from . import ficha
from .auth import Limitador, chave_opcional, criar_chave

app = FastAPI(
    title="Dados da Banda API",
    version="0.9.0",
    description="Dados abertos sobre Angola. Cada valor traz a fonte, a data de recolha e o endereço de consulta.",
)
app.state.limitador = Limitador()

# CORS — API pública para leitura
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "X-API-Key"],
    max_age=86400,
)

# Limites duráveis de criação de chaves: contados na BD, não em memória.
LIMITE_CHAVES_EMAIL_HORA = 3
LIMITE_CHAVES_GLOBAL_HORA = 100


def _verifica_limite_chaves(supa: Supa, email: str) -> None:
    desde = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 3600))
    recentes = supa.select("chaves_api", columns="email", limit=LIMITE_CHAVES_GLOBAL_HORA + 1,
                           filters={"criada_em": f"gte.{desde}"})
    if len(recentes) >= LIMITE_CHAVES_GLOBAL_HORA:
        raise HTTPException(429, "Muitas chaves criadas na última hora. Tenta mais tarde.",
                            headers={"Retry-After": "3600"})
    if sum(1 for r in recentes if r.get("email") == email) >= LIMITE_CHAVES_EMAIL_HORA:
        raise HTTPException(429, "Este e-mail já criou várias chaves na última hora. Tenta mais tarde.",
                            headers={"Retry-After": "3600"})


# Handler global — IDs malformados → 400 (não 500)
@app.exception_handler(Exception)
async def _global_handler(request: Request, exc: Exception):
    # HTTPException passa pela rota padrão
    if isinstance(exc, HTTPException):
        return JSONResponse({"detail": exc.detail}, status_code=exc.status_code, headers=getattr(exc, "headers", None))
    # Tudo o resto: devolvemos 500 genérico sem leak de stack trace
    return JSONResponse({"detail": "Erro interno. Tenta de novo ou reporta em /contacto.html."}, status_code=500)

WEB_DIR = Path(__file__).resolve().parents[2] / "web"
PUBLIC_DIR = Path(__file__).resolve().parents[2] / "public"

AVISO_COMPARACAO = ("As diferenças entre fontes podem refletir metodologias, revisões ou datas de "
                    "publicação diferentes. Não indicam qual das fontes está certa.")

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
SERIE_ID_RE = re.compile(r"^[a-z0-9_]{2,80}$")


def _valida_id(serie_id: str) -> str:
    if not SERIE_ID_RE.match(serie_id):
        raise HTTPException(400, "ID de série inválido. Usa apenas letras minúsculas, dígitos e _.")
    return serie_id

import os
CRON_SECRET = os.environ.get("CRON_SECRET", "")


@app.get("/cron/atualizar", include_in_schema=False)
def cron_atualizar(request: Request):
    """Mantido por compatibilidade. Os dados são reconstruídos por scripts/dados/construir.py
    (GitHub Actions semanal) e publicados como ficheiros estáticos."""
    import hmac
    if not CRON_SECRET:
        raise HTTPException(503, "CRON_SECRET não configurado")
    auth = request.headers.get("authorization", "")
    if not hmac.compare_digest(auth.encode(), f"Bearer {CRON_SECRET}".encode()):
        raise HTTPException(401, "Unauthorized")
    return {"estado": "sem efeito", "atualizado": dados.catalogo()["atualizado"]}


def _ler_serie(serie_id: str) -> dict:
    s = dados.serie(serie_id)
    if s is None:
        raise HTTPException(404, f"Série '{serie_id}' não encontrada.")
    return s


@app.get("/saude")
def saude():
    c = dados.catalogo()
    return {"estado": "ok", "series": len(c["series"]), "atualizado": c["atualizado"]}


@app.post("/v1/chaves", status_code=201)
def gerar_chave(payload: dict = Body(...), supa: Supa = Depends(get_supa)):
    email = (payload.get("email") or "").strip().lower()
    if not EMAIL_RE.match(email) or len(email) > 200:
        raise HTTPException(400, "E-mail inválido.")
    try:
        _verifica_limite_chaves(supa, email)
        chave = criar_chave(supa, email)
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(503, "A criação de chaves está temporariamente indisponível. A API funciona sem chave.")
    return {"chave": chave, "email": email, "limite_por_minuto": 60,
            "aviso": "Guarda esta chave agora. Não a voltamos a mostrar."}


CACHE = {"Cache-Control": "public, s-maxage=3600, stale-while-revalidate=86400"}


@app.get("/v1/fontes")
def listar_fontes():
    return JSONResponse(dados.catalogo()["fontes"], headers=CACHE)


@app.get("/v1/series", dependencies=[Depends(chave_opcional)])
def listar_series(fonte: str | None = None, tema: str | None = None, q: str | None = None):
    series = dados.catalogo()["series"]
    if fonte:
        series = [s for s in series if s["fonte_id"] == fonte]
    if tema:
        series = [s for s in series if s.get("tema") == tema]
    if q:
        series = [s for s in series if q.lower() in s["nome"].lower()]
    return JSONResponse(series, headers=CACHE)


@app.get("/v1/series/{serie_id}", dependencies=[Depends(chave_opcional)])
def ver_serie(serie_id: str):
    return dados.meta(_ler_serie(_valida_id(serie_id)))


@app.get("/v1/series/{serie_id}/observacoes", dependencies=[Depends(chave_opcional)])
def observacoes(serie_id: str, de: str | None = None, ate: str | None = None,
                formato: str = Query("json", pattern="^(json|csv)$")):
    serie_id = _valida_id(serie_id)
    s = _ler_serie(serie_id)
    obs = dados.filtra(s["observacoes"], de, ate)
    meta = dados.meta(s)
    if formato == "csv":
        saida = io.StringIO()
        w = csv.writer(saida)
        w.writerow(["periodo", "valor", "unidade", "fonte", "recolhido_em", "url_consulta"])
        for o in obs:
            w.writerow([o["periodo"], o["valor"], meta["unidade"], meta["fonte"], s.get("recolhido_em", ""), meta["url_consulta"] or ""])
        return Response(saida.getvalue(), media_type="text/csv; charset=utf-8",
                        headers={**CACHE, "Content-Disposition": f'attachment; filename="{serie_id}.csv"'})
    return JSONResponse({**meta, "revisoes": s.get("revisoes", []),
                         "observacoes": [{**o, "recolhido_em": s.get("recolhido_em")} for o in obs]}, headers=CACHE)


@app.get("/serie/{serie_id}", include_in_schema=False)
def ficha_serie(serie_id: str):
    if not SERIE_ID_RE.match(serie_id):
        return RedirectResponse("/series.html", status_code=302)
    s = dados.serie(serie_id)
    if s is None:
        return RedirectResponse("/series.html", status_code=302)
    obs = [{**o, "recolhido_em": s.get("recolhido_em")} for o in s["observacoes"]]
    revisoes = sorted(s.get("revisoes", []), key=lambda r: r["periodo"], reverse=True)
    return HTMLResponse(ficha.pagina(s, obs, revisoes), headers=CACHE)


@app.get("/v1/lote", dependencies=[Depends(chave_opcional)])
def lote(series: list[str] = Query(..., min_length=1, max_length=60), de: str | None = None):
    """Várias séries num só pedido, para páginas que mostram muitos indicadores."""
    corpo = {}
    for sid in dict.fromkeys(_valida_id(s) for s in series):
        s = dados.serie(sid)
        corpo[sid] = {"observacoes": dados.filtra(s["observacoes"], de) if s else []}
    return JSONResponse(corpo, headers=CACHE)


@app.get("/v1/comparar", dependencies=[Depends(chave_opcional)])
def comparar(series: list[str] = Query(..., min_length=2, max_length=4), de: str | None = None,
             ate: str | None = None):
    series = [_valida_id(s) for s in series]
    metas, por_serie = [], {}
    for sid in series:
        s = _ler_serie(sid)
        metas.append(dados.meta(s))
        por_serie[sid] = {o["periodo"]: o["valor"] for o in dados.filtra(s["observacoes"], de, ate)}
    periodos = sorted(set().union(*[set(v) for v in por_serie.values()]))
    linhas = []
    for p in periodos:
        valores = {sid: por_serie[sid].get(p) for sid in series}
        linha = {"periodo": p, "valores": valores}
        if len(series) == 2 and all(v is not None for v in valores.values()):
            linha["diferenca"] = round(valores[series[1]] - valores[series[0]], 6)
        linhas.append(linha)
    return {"series": metas, "linhas": linhas, "aviso": AVISO_COMPARACAO}


# Páginas estáticas (só em desenvolvimento local — na Vercel o CDN serve diretamente de /public).
_STATIC = PUBLIC_DIR if PUBLIC_DIR.exists() else WEB_DIR
if _STATIC.exists() and (_STATIC / "static").exists():
    app.mount("/static", StaticFiles(directory=_STATIC / "static"), name="static")

    PAGES = {"", "index", "painel", "api", "metodologia", "contacto", "privacidade",
             "legislacao", "orcamento", "economico", "diploma", "sobre", "faq",
             "comparar", "series", "regional", "pdfs", "estatuto", "correcoes", "fontes", "documentos", "embed", "estado", "eleicoes", "404"}

    @app.get("/", include_in_schema=False)
    def _home():
        return FileResponse(_STATIC / "index.html")

    @app.get("/{page}.html", include_in_schema=False)
    def _page(page: str):
        f = _STATIC / f"{page}.html"
        if page in PAGES and f.exists():
            return FileResponse(f)
        nf = _STATIC / "404.html"
        if nf.exists():
            return FileResponse(nf, status_code=404)
        # Na Vercel a função só leva public/static/dados: o 404.html não está no pacote.
        return HTMLResponse('<!doctype html><meta charset="utf-8"><title>Página não encontrada · Dados da Banda</title>'
                            '<meta name="robots" content="noindex"><p>Página não encontrada. '
                            '<a href="/">Voltar ao início</a>.</p>', status_code=404)
