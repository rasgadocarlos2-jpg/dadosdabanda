"""Fontes que não vêm de API: OGE (PDF do MINFIN já extraídos), INE (Excel) e séries
manuais tiradas de documentos oficiais angolanos (scripts/dados/manuais/*.csv)."""
import csv
import json
import sys
from datetime import datetime
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
EXTR = RAIZ / "scripts" / "oge" / "extraido"
OGE_URL = "https://www.minfin.gov.ao/oge/oge-passados"
CGE_URL = "https://www.minfin.gov.ao/oge/conta-geral-do-estado"
NOTA_2027 = ("2027: proposta do Executivo (30/10/2026) aprovada pela Assembleia Nacional a 15/12/2026. "
             "Confirmar com a Lei publicada no Diário da República.")

FUNCOES = {"servicos_publicos": ("oge_servicos_publicos", "Serviços Públicos Gerais (sem dívida)"),
           "defesa": ("oge_defesa", "Defesa"), "seguranca": ("oge_seguranca", "Segurança e Ordem Pública"),
           "educacao": ("oge_educacao", "Educação"), "saude": ("oge_saude", "Saúde"),
           "protecao_social": ("oge_protecao_social", "Protecção Social"),
           "habitacao": ("oge_habitacao", "Habitação e Serviços Comunitários"),
           "recreacao": ("oge_recreacao", "Recreação, Cultura e Religião"),
           "economico": ("oge_setor_economico", "Assuntos Económicos"),
           "ambiente": ("oge_ambiente", "Protecção Ambiental")}


def _j(nome):
    return json.loads((EXTR / nome).read_text(encoding="utf-8"))


def oge(escrever):
    fv, dv, pet, fr, ex = (_j(n) for n in ("funcoes_v3.json", "divida_v2.json", "petro.json", "fontes_rec.json",
                                           "exec_v4.json"))
    corr = _j("correccao_2011_2013.json")
    o27 = _j("oge_2027.json")
    f27 = o27["funcoes"]
    por = {}  # serie_id -> {ano: valor}

    def pon(sid, ano, v, casas=2):
        if v is not None:
            por.setdefault(sid, {})[str(ano)] = round(v, casas)

    for a, v in fv.items():
        pon("oge_despesa_total", a, v["total_geral"] / 1e9, 1)
        for k, (sid, _) in FUNCOES.items():
            if v.get(k) and v[k] >= 1e9:
                pon(sid, a, v[k] / 1e9)
    for a, v in dv.items():
        if v:
            pon("oge_encargos_financeiros", a, v["encargos_ou_divida"] / 1e9)
            pon("oge_divida_interna", a, v["divida_interna"] / 1e9)
            pon("oge_divida_externa", a, v["divida_externa"] / 1e9)
    for a, v in corr.items():  # 2011–2013: separa a dívida dos Serviços Públicos Gerais
        for sid, x in v.items():
            pon(sid, a, x)
    # 2027
    pon("oge_despesa_total", 2027, f27["total_geral"] / 1e9, 1)
    for k, (sid, _) in FUNCOES.items():
        pon(sid, 2027, f27[k] / 1e9)
    pon("oge_encargos_financeiros", 2027, f27["encargos"] / 1e9)
    pon("oge_divida_interna", 2027, f27["divida_interna"] / 1e9)
    pon("oge_divida_externa", 2027, f27["divida_externa"] / 1e9)

    # Subfunções dos Assuntos Económicos: só extraídas para 2027 (o PDF de 2027 traz o detalhe)
    for k, sid in (("agricultura", "oge_agricultura"), ("transportes", "oge_transportes"), ("energia", "oge_energia")):
        pon(sid, 2027, f27[k] / 1e9)

    # Receita (mesma regra do script 08)
    for a, v in pet.items():
        pon("oge_receita_petroleo", a, v["petroleo"])
        pon("oge_receita_correntes", a, v["correntes"])
    r27 = o27["receita"]
    pon("oge_receita_petroleo", 2027, r27["petroleo"] / 1e9)
    pon("oge_receita_correntes", 2027, r27["correntes"] / 1e9)
    grupos = {"tesouro": ("oge_fonte_tesouro", "Recursos Ordinários do Tesouro", ("Ordin",)),
              "fin_int": ("oge_fonte_fin_interno", "Financiamentos Internos", ("Financiamentos Internos",)),
              "fin_ext": ("oge_fonte_fin_externo", "Financiamentos Externos", ("Financiamentos Externos",)),
              "proprios": ("oge_fonte_proprios", "Recursos Próprios", ("Recursos Pr",)),
              "consig": ("oge_fonte_consignados", "Recursos Consignados", ("Consignados",))}
    for a in sorted(fv):
        alvo = fv[a]["total_geral"] / 1e9
        cands = [v for k, v in fr.items() if k.startswith(a) and v["total"] and abs(v["total"] - alvo) < 1]
        if not cands:
            continue
        linhas, tot = cands[0]["linhas"], cands[0]["total"]
        pon("oge_receita_total", a, tot)
        soma = 0
        for _, (sid, _, pads) in grupos.items():
            x = round(sum(l[1] for l in linhas if any(p in l[0] for p in pads)), 2)
            pon(sid, a, x)
            soma += x
        pon("oge_fonte_outros", a, tot - soma)
    f27f = {k: v / 1e9 for k, v in o27["fontes"].items()}
    pon("oge_receita_total", 2027, f27f["Total Geral"])
    soma = 0
    for _, (sid, _, pads) in grupos.items():
        x = sum(v for k, v in f27f.items() if any(p.lower() in k.lower() for p in pads))
        pon(sid, 2027, x)
        soma += round(x, 2)
    pon("oge_fonte_outros", 2027, f27f["Total Geral"] - soma)
    # Saldo fiscal global: MINFIN, Framework do OGE 2025, Tabela 6
    for a, v in {"2022": 536.1, "2023": -1760.5, "2024": -1169.9}.items():
        pon("oge_saldo_fiscal", a, v)

    nomes = {sid: f"OGE — {n}" for _, (sid, n) in FUNCOES.items()}
    nomes.update({
        "oge_despesa_total": "OGE — Despesa total aprovada",
        "oge_encargos_financeiros": "OGE — Serviço da dívida pública (encargos financeiros)",
        "oge_divida_interna": "OGE — Serviço da dívida interna", "oge_divida_externa": "OGE — Serviço da dívida externa",
        "oge_receita_total": "OGE — Receita total (inclui financiamentos)",
        "oge_receita_correntes": "OGE — Receitas correntes", "oge_receita_petroleo": "OGE — Receita petrolífera prevista",
        "oge_fonte_outros": "OGE — Fonte de recurso: outras (doações e consignados locais)",
        "oge_saldo_fiscal": "OGE — Saldo fiscal global",
        "oge_agricultura": "OGE — Agricultura, silvicultura, pesca e caça",
        "oge_transportes": "OGE — Transportes", "oge_energia": "OGE — Combustíveis e energia",
    })
    for _, (sid, n, _) in grupos.items():
        nomes[sid] = f"OGE — Fonte de recurso: {n}"
    ids = []
    for sid, vals in por.items():
        un = "mil milhões Kz"  # em Angola diz-se "mil milhões", não "biliões"
        notas = NOTA_2027 if "2027" in vals else None
        if sid in ("oge_agricultura", "oge_transportes", "oge_energia"):
            notas = "Subfunção dos Assuntos Económicos. Por agora só 2027; os anos anteriores estão nos PDF do MINFIN e serão extraídos. " + NOTA_2027
        if sid == "oge_saldo_fiscal":
            notas = "MINFIN, Quadro Fiscal de Médio Prazo no OGE 2025, Tabela 6."
        escrever({"id": sid, "nome": nomes[sid], "unidade": un, "tema": "orcamento", "fonte_id": "minfin",
                  "url_consulta": OGE_URL, "notas": notas}, sorted(vals.items()))
        ids.append(sid)

    # Execução (Conta Geral do Estado, Anexo 11)
    escrever({"id": "oge_executado_total", "nome": "OGE — Despesa paga (Conta Geral do Estado)",
              "unidade": "mil milhões Kz", "tema": "orcamento", "fonte_id": "minfin_cge", "url_consulta": CGE_URL},
             sorted((a, round(v["total"]["pago"], 1)) for a, v in ex.items()))
    ids.append("oge_executado_total")
    rotulos = {"total": "Total", "servicos_publicos": "Serviços Públicos Gerais", "defesa": "Defesa",
               "seguranca": "Segurança e Ordem Pública", "educacao": "Educação", "saude": "Saúde",
               "protecao_social": "Protecção Social", "habitacao": "Habitação e Serviços Comunitários",
               "economico": "Assuntos Económicos", "divida": "Serviço da dívida"}
    fases = {"orc": "dotação inicial", "liq": "liquidado", "pago": "pago"}
    for k, rot in rotulos.items():
        for fase, nome_fase in fases.items():
            sid = f"cge_{fase}_{k}"
            escrever({"id": sid, "nome": f"CGE — {rot}: {nome_fase}", "unidade": "mil milhões Kz", "tema": "orcamento",
                      "fonte_id": "minfin_cge", "url_consulta": CGE_URL,
                      "notas": "Conta Geral do Estado, Anexo 11 (execução por função)."},
                     sorted((a, v[k][fase]) for a, v in ex.items() if k in v))
            ids.append(sid)

    # OGE 2027 por província (ficheiro próprio para a página Províncias)
    loc = {k: round(v / 1e9, 2) for k, v in o27["local"].items() if k != "Total Geral"}
    (RAIZ / "public" / "static" / "dados" / "oge-2027-local.json").write_text(json.dumps(
        {"fonte": "MINFIN, Resumo da Despesa por Local, Proposta de OGE 2027", "url": o27["assets"]["local"],
         "unidade": "mil milhões Kz", "total": round(o27["local"]["Total Geral"] / 1e9, 2), "valores": loc},
        ensure_ascii=False), encoding="utf-8")
    return ids


PROV_INE = {"00. LUANDA": "luanda", "01.CABINDA": "cabinda", "02.ZAIRE": "zaire", "03.UIGE": "uige",
            "05.C NORTE": "c_norte", "06.C SUL": "c_sul", "07.MALANJE": "malanje", "08.L.NORTE": "l_norte",
            "09. BENGUELA": "benguela", "10. HUAMBO": "huambo", "11.BIE": "bie", "12.MOXICO": "moxico",
            "13.C.CUBANGO": "c_cubango", "14. NAMIBE": "namibe", "15. HUILA": "huila", "16. CUNENE": "cunene",
            "17. L. SUL": "l_sul", "18. BENGO": "bengo"}
NOMES_PROV = {"luanda": "Luanda", "cabinda": "Cabinda", "zaire": "Zaire", "uige": "Uíge", "c_norte": "Cuanza Norte",
              "c_sul": "Cuanza Sul", "malanje": "Malanje", "l_norte": "Lunda Norte", "benguela": "Benguela",
              "huambo": "Huambo", "bie": "Bié", "moxico": "Moxico", "c_cubango": "Cuando Cubango",
              "namibe": "Namibe", "huila": "Huíla", "cunene": "Cunene", "l_sul": "Lunda Sul", "bengo": "Bengo"}
INE_IPC = "https://www.ine.gov.ao/publicacoes/categoria/indice-de-precos-no-consumidor"


def _folha(ws):
    """Linhas (AAAA-MM, índice, var. mensal, var. homóloga) de uma folha do IPC do INE."""
    out = []
    for r in ws.iter_rows(values_only=True):
        d = next((c for c in r[:4] if isinstance(c, datetime)), None)
        if d is None:
            continue
        i = r.index(d)
        vals = list(r[i + 1:i + 5]) + [None] * 4
        if isinstance(vals[0], (int, float)):
            out.append((f"{d.year}-{d.month:02d}", vals[0], vals[1], vals[3]))
    return out


IPCN_GRUPO = "Índice de Preços no Consumidor Nacional (IPCN)"


def _ipcn_remoto():
    """Descarrega o Excel do IPCN mais recente que o catálogo de documentos (documentos.py) encontrou no INE."""
    import tempfile
    import urllib.request
    docs = json.loads((RAIZ / "public" / "static" / "dados" / "documentos.json").read_text(encoding="utf-8"))["docs"]
    cand = [x for x in docs if x["f"] == "ine" and x["g"] == IPCN_GRUPO
            and any(u.lower().endswith(".xlsx") for u in (x.get("x") or []))]
    if not cand:
        return None
    novo = max(cand, key=lambda x: x.get("d") or "")
    url = next(u for u in novo["x"] if u.lower().endswith(".xlsx"))
    if not url.startswith("https://www.ine.gov.ao/"):
        return None
    pedido = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (dados-da-banda)"})
    with urllib.request.urlopen(pedido, timeout=120) as r:
        dados = r.read()
    if not dados.startswith(b"PK"):  # um .xlsx é um zip
        return None
    f = Path(tempfile.mkdtemp()) / "ine_ipcn.xlsx"
    f.write_bytes(dados)
    print("IPCN:", novo["t"], file=sys.stderr)
    return f


def ine(escrever):
    import openpyxl
    ids = []
    # 1.º o Excel mais recente publicado pelo INE; se falhar, o que estiver na raiz (ine_ipcn_<mes><ano>.xlsx)
    try:
        f = _ipcn_remoto()
    except Exception as e:  # portal em baixo: segue com o ficheiro local, se houver
        print("IPCN remoto falhou:", e, file=sys.stderr)
        f = None
    if f is None:
        fs = sorted(RAIZ.glob("ine_ipcn_*.xlsx"), key=lambda p: p.stat().st_mtime)
        if not fs:
            return ids
        f = fs[-1]
    wb = openpyxl.load_workbook(f, data_only=True, read_only=True)
    folha = next((n for n in wb.sheetnames if n.startswith("Serie_IPCN")), None)
    if folha is None:
        print("IPCN: o Excel mudou de formato, séries mantidas", file=sys.stderr)
        return ids
    nac = _folha(wb[folha])
    actual = RAIZ / "public" / "static" / "dados" / "s" / "ine_ipcn_indice.json"
    if actual.exists() and nac:
        fim = json.loads(actual.read_text(encoding="utf-8"))["observacoes"][-1]["periodo"]
        if nac[-1][0] < fim:  # nunca andar para trás
            print("IPCN: Excel mais antigo do que o site, séries mantidas", file=sys.stderr)
            return ids
    base = {"tema": "precos", "fonte_id": "ine", "url_consulta": INE_IPC, "periodicidade": "mensal"}
    escrever({**base, "id": "ine_ipcn_indice", "nome": "Índice de Preços no Consumidor Nacional (Dez. 2020 = 100)",
              "unidade": "índice"}, [(p, round(i, 3)) for p, i, _, _ in nac])
    escrever({**base, "id": "ine_ipcn_variacao_mensal", "nome": "Inflação mensal (IPC Nacional)", "unidade": "%"},
             [(p, round(m, 2)) for p, _, m, _ in nac if isinstance(m, (int, float))])
    escrever({**base, "id": "ine_ipcn_homologa", "nome": "Inflação homóloga (IPC Nacional, 12 meses)", "unidade": "%"},
             [(p, round(h, 2)) for p, _, _, h in nac if isinstance(h, (int, float))])
    ids += ["ine_ipcn_indice", "ine_ipcn_variacao_mensal", "ine_ipcn_homologa"]
    for folha, cod in PROV_INE.items():
        if folha not in wb.sheetnames:
            continue
        linhas = [(p, round(m, 2)) for p, _, m, _ in _folha(wb[folha]) if isinstance(m, (int, float)) and p >= "2015"]
        sid = f"ine_ipcn_{cod}"
        escrever({**base, "id": sid, "nome": f"Inflação mensal — {NOMES_PROV[cod]} (IPC provincial)", "unidade": "%"},
                 linhas)
        ids.append(sid)
    return ids


def manuais(escrever):
    """Cada CSV em manuais/ tem cabeçalho: periodo,valor,fonte. O .json com o mesmo nome tem os metadados."""
    ids = []
    for meta_f in sorted((AQUI / "manuais").glob("*.json")):
        meta = json.loads(meta_f.read_text(encoding="utf-8"))
        linhas = list(csv.DictReader((meta_f.with_suffix(".csv")).open(encoding="utf-8")))
        obs = sorted((l["periodo"], float(l["valor"])) for l in linhas if l["valor"].strip())
        escrever(meta, obs)
        ids.append(meta["id"])
    return ids


def construir(quais, escrever):
    ids = []
    if "oge" in quais:
        ids += oge(escrever)
    if "ine" in quais:
        ids += ine(escrever)
    if "manuais" in quais:
        ids += manuais(escrever)
    return ids
