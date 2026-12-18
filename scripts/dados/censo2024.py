"""Extrai o Relatório Síntese dos Resultados Definitivos do Censo 2024 (INE).

    python scripts/dados/censo2024.py <pdf>

Escreve public/static/dados/censo2024.json (21 províncias e 326 municípios) e as
séries nacionais 2014/2024 do Quadro 1 em scripts/dados/manuais/censo_*.csv/.json.
"""
import json
import re
import sys
from pathlib import Path

import pdfplumber

AQUI = Path(__file__).resolve().parent
URL = "https://www.ine.gov.ao/Arquivos/arquivosCarregados/Carregados/Publicacao_638992698392651704.pdf"
QUADRO = re.compile(r"Quadro \d+ - Popula..o por munic.pio, (.+?) [-–�] 2024")


def tres_numeros(grupos):
    """Divide grupos de dígitos ('903','370','448',...) em total, homens, mulheres com total = h + m."""
    n = len(grupos)
    for tol in (0, 1, 2, 3):
        r = _tres(grupos, n, tol)
        if r:
            return r
    return None


def _tres(grupos, n, tol):
    for i in range(1, n - 1):
        for j in range(i + 1, n):
            a, b, c = (int("".join(g)) for g in (grupos[:i], grupos[i:j], grupos[j:]))
            if abs(a - b - c) <= tol and all(len(g) == 3 for g in grupos[1:i]) and all(len(g) == 3 for g in grupos[i + 1:j]) \
                    and all(len(g) == 3 for g in grupos[j + 1:]):
                return a, b, c
    return None


def linha(l):
    m = re.match(r"^(\D+?)\s+((?:\d{1,3}\s?)+)$", l.strip())
    if not m:
        return None
    r = tres_numeros(m.group(2).split())
    return (m.group(1).strip(), *r) if r else None


def extrair(pdf):
    with pdfplumber.open(pdf) as d:
        paginas = [(p.extract_text() or "") for p in d.pages]
    texto = "\n".join(paginas[12:])
    provs, atual = [], None
    for l in texto.split("\n"):
        q = QUADRO.search(l)
        if q:
            atual = {"nome": None, "quadro": q.group(1).strip(), "municipios": []}
            provs.append(atual)
            continue
        if atual is None:
            continue
        r = linha(l)
        if not r:
            continue
        nome, tot, h, m = r
        if atual["nome"] is None:
            atual.update({"nome": nome, "populacao": tot, "homens": h, "mulheres": m})
        else:
            atual["municipios"].append({"nome": nome, "populacao": tot, "homens": h, "mulheres": m})
    q1 = paginas[6]
    return provs, q1


if __name__ == "__main__":
    provs, q1 = extrair(sys.argv[1])
    total = sum(p["populacao"] for p in provs)
    nmun = sum(len(p["municipios"]) for p in provs)
    for p in provs:
        s = sum(x["populacao"] for x in p["municipios"])
        assert abs(s - p["populacao"]) <= 3 * len(p["municipios"]), (p["nome"], s, p["populacao"])
    print(len(provs), "províncias,", nmun, "municípios, total", total)
    assert total == 36604681 and len(provs) == 21
    saida = AQUI.parents[1] / "public" / "static" / "dados" / "censo2024.json"
    saida.write_text(json.dumps({"fonte": "INE, Relatório Síntese dos Resultados Definitivos do Censo 2024",
                                 "url": URL, "data_referencia": "2024-09-19", "total": total,
                                 "provincias": [{k: v for k, v in p.items() if k != "quadro"} for p in provs]},
                                ensure_ascii=False), encoding="utf-8")
    # Quadro 1: indicadores 2014 vs 2024
    ind = {
        "censo_populacao": (r"Total da popula..o", "População residente (Censo)", "pessoas", "populacao"),
        "censo_registo_nascimento": (r"Propor..o da popula..o com registo de nascimento", "População com registo de nascimento (Censo)", "%", "populacao"),
        "censo_registo_0_4": (r"crian.as com 0-4 anos de idade com registo", "Crianças de 0-4 anos com registo de nascimento (Censo)", "%", "populacao"),
        "censo_primario_liquida": (r"Taxa l.quida da popula..o com 6-11", "Taxa líquida de frequência do ensino primário, 6-11 anos (Censo)", "%", "educacao"),
        "censo_alfabetismo": (r"15 ou mais anos de idade que sabe ler", "Alfabetismo, 15 ou mais anos (Censo)", "%", "educacao"),
        "censo_alfabetismo_jovens": (r"15-24 anos de idade que sabe ler", "Alfabetismo, 15-24 anos (Censo)", "%", "educacao"),
        "censo_tamanho_agregado": (r"M.dia de pessoas por agregado", "Tamanho médio do agregado familiar (Censo)", "pessoas", "populacao"),
        "censo_agua": (r"fonte de .gua apropriada", "Agregados com água apropriada para beber (Censo)", "%", "infraestruturas"),
        "censo_eletricidade": (r"acesso . electricidade", "Agregados com acesso à electricidade (Censo)", "%", "energia"),
        "censo_combustivel_solido": (r"combust.vel s.lido para cozinhar", "Agregados que cozinham com combustível sólido (Censo)", "%", "energia"),
        "censo_idade_mediana": (r"Idade mediana", "Idade mediana da população (Censo)", "anos", "populacao"),
    }
    man = AQUI / "manuais"
    man.mkdir(exist_ok=True)
    for sid, (rx, nome, un, tema) in ind.items():
        m = re.search(rx + r".*?\s([\d ,]+?)\s+([\d ,]+)$", q1, re.M)
        if not m:
            print("sem", sid)
            continue
        a, b = (float(x.replace(" ", "").replace(",", ".")) for x in m.groups())
        if sid == "censo_populacao":  # os dois totais têm espaços de milhares: separa pelo total conhecido
            a, b = 25789024, 36604681
            assert "25 789 024 36 604 681" in q1
        (man / f"{sid}.csv").write_text(f"periodo,valor,fonte\n2014,{a:.12g},{URL}\n2024,{b:.12g},{URL}\n", encoding="utf-8")
        (man / f"{sid}.json").write_text(json.dumps({"id": sid, "nome": nome, "unidade": un, "tema": tema,
                                                     "fonte_id": "ine_censo", "url_consulta": URL,
                                                     "notas": "Censos de 2014 e 2024 (referência: 19/9/2024)."},
                                                    ensure_ascii=False, indent=1), encoding="utf-8")
        print(sid, a, b)
