"""Extrai o OGE 2027 dos resumos oficiais do MINFIN (proposta de 30/10/2026, aprovada a 15/12/2026).

    python scripts/oge/10_extrair_2027.py <pasta com os PDF>

Espera na pasta: funcao_a.pdf, rec_natureza.pdf, rec_fonte.pdf, local.pdf
(ver os endereços em ASSETS). Escreve scripts/oge/extraido/oge_2027.json.
"""
import json
import re
import sys
from pathlib import Path

import pdfplumber

ASSETS = {
    "funcao_a": "ae91ab0a-3fc3-496d-b64f-f38378899f4c",
    "rec_natureza": "5e0f90b2-cdba-4f9f-a063-47a513d2df2e",
    "rec_fonte": "8e6273bc-1396-48db-b89b-f66d579ecf8e",
    "local": "7d92c8a4-8838-49f2-804f-a1ef4baacf1e",
}
NUM = re.compile(r"(\d{1,3}(?:\.\d{3})+,\d{2})")


def texto(p):
    with pdfplumber.open(p) as d:
        return "\n".join((pg.extract_text() or "") for pg in d.pages)


def linhas(p):
    """(rótulo, valor em Kz) para cada linha com um valor."""
    for l in texto(p).split("\n"):
        m = NUM.search(l)
        if m:
            rot = l[:m.start()].strip()
            rot = re.sub(r"\s+[A-Z]$", "", rot)  # letra solta da marca de água "ANTEPROPOSTA"
            yield rot, float(m.group(1).replace(".", "").replace(",", "."))


def sem_acentos(s):
    return re.sub(r"[^a-z0-9 ,.]", ".", s.lower())


def funcoes(p):
    topo = {
        "servicos_publicos": r"^servi.os p.blicos gerais$", "defesa": r"^defesa$",
        "seguranca": r"^seguran.a e ordem p.blica$", "educacao": r"^educa..o$", "saude": r"^sa.de$",
        "protecao_social": r"^protec..o social$", "habitacao": r"^habita..o e servi.os comunit.rios$",
        "recreacao": r"^recrea..o, cultura e religi.o$", "economico": r"^assuntos econ.micos$",
        "ambiente": r"^protec..o ambiental$", "encargos": r"^encargos financeiros$",
        "divida_interna": r"^opera..es da d.vida p.blica interna$",
        "divida_externa": r"^opera..es da d.vida p.blica externa$",
        "agricultura": r"^agricultura, sivicultura, pesca e ca.a$", "transportes": r"^transportes$",
        "energia": r"^combustiveis e energia$", "total_geral": r"^total geral.$",
    }
    out = {}
    for rot, v in linhas(p):
        r = sem_acentos(rot)
        for k, rx in topo.items():
            if k not in out and re.match(rx, r):
                out[k] = v
    return out


def receita(p):
    out = {"comp": {}}
    pad = {"rend": r"imp.*rendimentos? .*petr", "trans": r"transa.*petr", "prod": r"imp.*prod.*petr",
           "part": r"partilha d. produ|rendimentos das concess"}
    for rot, v in linhas(p):
        r = sem_acentos(rot)
        if "total" not in out and r.startswith("total geral"):
            out["total"] = v
        if "correntes" not in out and r.startswith("receitas correntes"):
            out["correntes"] = v
        if re.search(r"derivados|diamant", r):
            continue
        for k, rx in pad.items():
            if k not in out["comp"] and re.search(rx, r):
                out["comp"][k] = v
    out["petroleo"] = sum(out["comp"].values())
    return out


def fontes(p):
    return {rot.rstrip(":"): v for rot, v in linhas(p)}


def local(p):
    return {rot.rstrip(":"): v for rot, v in linhas(p)}


if __name__ == "__main__":
    pasta = Path(sys.argv[1])
    res = {"fonte": "MINFIN, Proposta de OGE 2027 (resumos SIGFE de 30/10/2026), aprovada a 15/12/2026",
           "assets": {k: f"https://cms.minfin.gov.ao/api/assets/portal-minfin/{u}/" for k, u in ASSETS.items()},
           "funcoes": funcoes(pasta / "funcao_a.pdf"), "receita": receita(pasta / "rec_natureza.pdf"),
           "fontes": fontes(pasta / "rec_fonte.pdf"), "local": local(pasta / "local.pdf")}
    f = res["funcoes"]
    soma = sum(f[k] for k in ("servicos_publicos", "defesa", "seguranca", "educacao", "saude", "protecao_social",
                              "habitacao", "recreacao", "economico", "ambiente", "encargos"))
    print("total", f["total_geral"] / 1e9, "soma das funções", round(soma / 1e9, 2))
    assert abs(soma - f["total_geral"]) < 1e9, "as funções não somam o total"
    assert abs(sum(v for k, v in res["fontes"].items() if not k.startswith("Total")) - f["total_geral"]) < 1e6
    assert abs(sum(v for k, v in res["local"].items() if not k.startswith("Total")) - f["total_geral"]) < 1e6
    out = Path(__file__).parent / "extraido" / "oge_2027.json"
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print({k: round(v / 1e9, 1) for k, v in f.items()})
    print("receita", {k: (round(v / 1e9, 1) if isinstance(v, float) else v) for k, v in res["receita"].items()})
