"""Leitura dos dados estáticos (public/static/dados), gerados por scripts/dados/construir.py.

O site e a API leem os mesmos ficheiros: não há base de dados no caminho de leitura."""
import json
from functools import lru_cache
from pathlib import Path

DADOS = Path(__file__).resolve().parents[1] / "public" / "static" / "dados"
META = ("id", "nome", "unidade", "periodicidade", "tema", "fonte", "fonte_id", "url_consulta", "notas")


@lru_cache(maxsize=1)
def catalogo() -> dict:
    return json.loads((DADOS / "catalogo.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=512)
def serie(serie_id: str) -> dict | None:
    f = DADOS / "s" / f"{serie_id}.json"
    if not f.is_file():
        return None
    return json.loads(f.read_text(encoding="utf-8"))


def meta(s: dict) -> dict:
    return {k: s.get(k) for k in META}


def filtra(obs: list[dict], de: str | None = None, ate: str | None = None) -> list[dict]:
    return [o for o in obs if (de is None or o["periodo"] >= de) and (ate is None or o["periodo"] <= ate)]
