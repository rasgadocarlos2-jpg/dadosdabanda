"""Execução da despesa por província: Conta Geral do Estado, Anexo 12 (2023 e 2024).

Uso: python scripts/oge/11_extrair_execucao_provincias.py 2023 cge_2023_prov.pdf 2024 cge_2024_prov.pdf
Escreve public/static/dados/oge-execucao-provincias.json (valores em mil milhões de Kz).
A CGE de 2025 deixou de trazer este anexo.
"""
import json
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path

import pdfplumber

RAIZ = Path(__file__).resolve().parents[2]
URLS = {"2023": "https://cms.minfin.gov.ao/api/assets/portal-minfin/1023aef6-26a2-41e0-a2fc-855a5e0cb6d3/",
        "2024": "https://cms.minfin.gov.ao/api/assets/portal-minfin/261d4c8e-4af2-4afa-a09b-df8e16c45f54/"}
# Censo 2024 já usa a divisão de 2024; a CGE usa as 18 províncias antigas.
CENSO_ANTIGAS = {"Luanda": ["Luanda", "Icolo e Bengo"], "Moxico": ["Moxico", "Moxico Leste"],
                 "Cuando Cubango": ["Cuando", "Cubango"], "Cuanza Norte": ["Cuanza-Norte"], "Cuanza Sul": ["Cuanza-Sul"]}
NAO_PROV = {"Dívida Pública", "Estrutura Central", "Exterior"}
num = lambda s: float(s.replace(".", "").replace(",", "."))
mm = lambda v: round(v / 1e9, 2)


def norm(s):
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c)).lower()
    return {"malange": "malanje"}.get(s, s)


def ler(f):
    out, cur = {}, None
    with pdfplumber.open(f) as d:
        for p in d.pages:
            for l in (p.extract_text() or "").split("\n"):
                n = re.findall(r"-?\d[\d.]*,\d{2}", l)
                if len(n) != 8:
                    continue
                v = [num(x) for x in n]
                linha = {"orcado": mm(v[0]), "liquidado": mm(v[4]), "pago": mm(v[6])}
                if l.startswith("Prov:"):
                    cur = l[5:l.index(n[0])].strip()
                    out[cur] = dict(linha)
                elif cur and l.startswith("Despesas De Capital") and "investimento_pago" not in out[cur]:
                    out[cur]["investimento_orcado"], out[cur]["investimento_pago"] = mm(v[0]), mm(v[6])
                elif l.startswith("Total Geral"):
                    out["__total"] = linha
    return out


def main(args):
    censo = json.loads((RAIZ / "public/static/dados/censo2024.json").read_text(encoding="utf-8"))
    pop_nova = {norm(p["nome"]): p["populacao"] for p in censo["provincias"]}
    anos = {}
    for ano, f in zip(args[::2], args[1::2]):
        bruto = ler(f)
        total = bruto.pop("__total")
        soma = round(sum(v["pago"] for v in bruto.values()), 2)
        assert abs(soma - total["pago"]) < 0.5, (ano, soma, total)
        provs, outros = {}, {}
        for nome, v in bruto.items():
            # nome com acentos mal descodificados no PDF: usa o nome do Censo quando existe
            chave = norm(nome)
            nome_ok = next((k for k in CENSO_ANTIGAS if norm(k) == chave), None) or \
                next((p["nome"] for p in censo["provincias"] if norm(p["nome"]) == chave), nome)
            (outros if any(norm(x) == chave for x in NAO_PROV) else provs)[nome_ok] = v
        for nome, v in provs.items():
            partes = CENSO_ANTIGAS.get(nome, [nome])
            pop = sum(pop_nova[norm(p)] for p in partes)
            v["populacao_censo_2024"] = pop
            v["kz_por_habitante_pago"] = round(v["pago"] * 1e9 / pop)
            v["execucao_pct"] = round(100 * v["pago"] / v["orcado"], 1) if v["orcado"] else None
        anos[ano] = {"total": total, "provincias": dict(sorted(provs.items())),
                     "fora_das_provincias": outros,
                     "fonte_url": URLS.get(ano)}
    saida = {"fonte": "MINFIN, Conta Geral do Estado, Anexo 12: Execução da Despesa por Província",
             "unidade": "mil milhões Kz", "divisao": "18 províncias anteriores à divisão de 2024",
             "nota": "Pago = despesa efectivamente paga no ano. Investimento = Despesas de Capital. "
                     "A população é a do Censo 2024, somando as províncias novas às antigas: " +
                     "; ".join(f"{k} = {' + '.join(v)}" for k, v in CENSO_ANTIGAS.items() if len(v) > 1) + ".",
             "gerado": date.today().isoformat(), "anos": anos}
    destino = RAIZ / "public/static/dados/oge-execucao-provincias.json"
    destino.write_text(json.dumps(saida, ensure_ascii=False, indent=1), encoding="utf-8")
    print("escrito", destino)


if __name__ == "__main__":
    main(sys.argv[1:])
