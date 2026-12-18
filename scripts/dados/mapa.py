"""Mapa das 21 províncias de Angola (divisão de 2024) em paths SVG.

Fonte das fronteiras: OpenStreetMap (© contribuidores do OpenStreetMap, licença ODbL),
relações administrativas de nível 4, já com Icolo e Bengo, Cuando, Cubango e Moxico Leste.

Uso:
  python scripts/dados/mapa.py                 # descarrega do Overpass
  python scripts/dados/mapa.py fronteiras.json # usa um ficheiro "out geom" já descarregado

Escreve public/static/angola-provincias.json:
  {viewBox, fonte, provincias: {id: {nome, d, cx, cy, area, ipcn, antiga}}}
`ipcn` é a série do IPC provincial do INE que cobre a província (o INE ainda publica 18);
`antiga` é a província de antes de 2024 de onde a nova saiu.
"""
from __future__ import annotations

import json
import math
import sys
import unicodedata
from pathlib import Path

import httpx

RAIZ = Path(__file__).resolve().parents[2]
SAIDA = RAIZ / "public" / "static" / "angola-provincias.json"
LARG, ALT, MARGEM = 800, 900, 12
TOLERANCIA = 0.6  # em unidades do viewBox, para simplificar as linhas

QUERY = ('[out:json][timeout:270];area["ISO3166-1"="AO"][admin_level=2]->.a;'
         'rel(area.a)["boundary"="administrative"]["admin_level"="4"];out geom;')

# id estável → (nome oficial no Censo 2024, série IPCN do INE, província antiga)
PROV = {
    "cabinda": ("Cabinda", "ine_ipcn_cabinda", None),
    "zaire": ("Zaire", "ine_ipcn_zaire", None),
    "uige": ("Uíge", "ine_ipcn_uige", None),
    "bengo": ("Bengo", "ine_ipcn_bengo", None),
    "luanda": ("Luanda", "ine_ipcn_luanda", None),
    "icolo_bengo": ("Icolo e Bengo", "ine_ipcn_luanda", "Luanda"),
    "cuanza_norte": ("Cuanza-Norte", "ine_ipcn_c_norte", None),
    "cuanza_sul": ("Cuanza-Sul", "ine_ipcn_c_sul", None),
    "malanje": ("Malanje", "ine_ipcn_malanje", None),
    "lunda_norte": ("Lunda Norte", "ine_ipcn_l_norte", None),
    "lunda_sul": ("Lunda Sul", "ine_ipcn_l_sul", None),
    "moxico": ("Moxico", "ine_ipcn_moxico", None),
    "moxico_leste": ("Moxico Leste", "ine_ipcn_moxico", "Moxico"),
    "bie": ("Bié", "ine_ipcn_bie", None),
    "huambo": ("Huambo", "ine_ipcn_huambo", None),
    "benguela": ("Benguela", "ine_ipcn_benguela", None),
    "namibe": ("Namibe", "ine_ipcn_namibe", None),
    "huila": ("Huíla", "ine_ipcn_huila", None),
    "cunene": ("Cunene", "ine_ipcn_cunene", None),
    "cubango": ("Cubango", "ine_ipcn_c_cubango", "Cuando Cubango"),
    "cuando": ("Cuando", "ine_ipcn_c_cubango", "Cuando Cubango"),
}


def chave(nome: str) -> str:
    s = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode().lower()
    s = s.replace("provincia de ", "").replace("-", " ").replace("icolo", "icolo")
    return " ".join(s.split())


ALIAS = {chave(v[0]): k for k, v in PROV.items()}
ALIAS.update({"cuanza norte": "cuanza_norte", "cuanza sul": "cuanza_sul", "icolo e bengo": "icolo_bengo"})


def aneis(rel) -> list[list[tuple[float, float]]]:
    """Junta os "ways" exteriores de uma relação em anéis fechados."""
    segs = [[(p["lon"], p["lat"]) for p in m["geometry"]]
            for m in rel["members"] if m["type"] == "way" and m.get("role", "outer") in ("outer", "") and m.get("geometry")]
    out = []
    while segs:
        anel = segs.pop(0)
        mudou = True
        while anel[0] != anel[-1] and mudou:
            mudou = False
            for i, s in enumerate(segs):
                if s[0] == anel[-1]:
                    anel += s[1:]
                elif s[-1] == anel[-1]:
                    anel += s[::-1][1:]
                elif s[-1] == anel[0]:
                    anel = s[:-1] + anel
                elif s[0] == anel[0]:
                    anel = s[::-1][:-1] + anel
                else:
                    continue
                segs.pop(i)
                mudou = True
                break
        if len(anel) > 3:
            out.append(anel)
    return out


def dp(pts, tol):
    """Douglas-Peucker; um anel fechado é partido ao meio para os extremos não coincidirem."""
    if len(pts) > 4 and pts[0] == pts[-1]:
        m = len(pts) // 2
        return _dp(pts[:m + 1], tol)[:-1] + _dp(pts[m:], tol)
    return _dp(pts, tol)


def _dp(pts, tol):
    if len(pts) < 3:
        return pts
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    pilha = [(0, len(pts) - 1)]
    while pilha:
        a, b = pilha.pop()
        (x1, y1), (x2, y2) = pts[a], pts[b]
        dx, dy = x2 - x1, y2 - y1
        n = math.hypot(dx, dy) or 1e-9
        idx, dmax = None, tol
        for i in range(a + 1, b):
            x, y = pts[i]
            d = abs(dy * x - dx * y + x2 * y1 - y2 * x1) / n
            if d > dmax:
                idx, dmax = i, d
        if idx is not None:
            keep[idx] = True
            pilha += [(a, idx), (idx, b)]
    return [p for p, k in zip(pts, keep) if k]


def area(pts):
    return abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]))) / 2


def centroide(pts):
    a = cx = cy = 0.0
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        f = x1 * y2 - x2 * y1
        a += f
        cx += (x1 + x2) * f
        cy += (y1 + y2) * f
    if abs(a) < 1e-9:
        return pts[0]
    return cx / (3 * a), cy / (3 * a)


def main():
    if len(sys.argv) > 1:
        dados = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    else:
        r = httpx.post("https://overpass-api.de/api/interpreter", data={"data": QUERY}, timeout=300,
                       headers={"User-Agent": "DadosDaBanda/1.0"})
        r.raise_for_status()
        dados = r.json()

    geo = {}
    for rel in dados["elements"]:
        k = ALIAS.get(chave(rel["tags"].get("name", "")))
        if not k:
            print("ignorada:", rel["tags"].get("name"), file=sys.stderr)
            continue
        geo[k] = aneis(rel)
    falta = set(PROV) - set(geo)
    if falta:
        sys.exit(f"faltam províncias no OSM: {sorted(falta)}")

    # projecção equirectangular com correcção do cosseno à latitude média
    todos = [p for an in geo.values() for anel in an for p in anel]
    lon0, lon1 = min(p[0] for p in todos), max(p[0] for p in todos)
    lat0, lat1 = min(p[1] for p in todos), max(p[1] for p in todos)
    k = math.cos(math.radians((lat0 + lat1) / 2))
    w, h = (lon1 - lon0) * k, (lat1 - lat0)
    esc = min((LARG - 2 * MARGEM) / w, (ALT - 2 * MARGEM) / h)
    ox = (LARG - w * esc) / 2
    oy = (ALT - h * esc) / 2

    def proj(p):
        return ((p[0] - lon0) * k * esc + ox, (lat1 - p[1]) * esc + oy)

    out = {}
    for pid, (nome, ipcn, antiga) in PROV.items():
        partes, maior, amax = [], None, 0
        for anel in geo[pid]:
            pts = dp([proj(p) for p in anel], TOLERANCIA)
            a = area(pts)
            if a < 2:  # ilhéus minúsculos
                continue
            partes.append("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z")
            if a > amax:
                maior, amax = pts, a
        cx, cy = centroide(maior)
        out[pid] = {"nome": nome, "d": "".join(partes), "cx": round(cx, 1), "cy": round(cy, 1),
                    "area": round(sum(area(dp([proj(p) for p in an], TOLERANCIA)) for an in geo[pid])),
                    "ipcn": ipcn, "antiga": antiga}

    SAIDA.write_text(json.dumps({
        "viewBox": f"0 0 {LARG} {ALT}",
        "fonte": "Fronteiras: © contribuidores do OpenStreetMap (ODbL). Divisão político-administrativa de 2024 (Lei n.º 14/24).",
        "provincias": out}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{len(out)} províncias → {SAIDA} ({SAIDA.stat().st_size // 1024} KB)", file=sys.stderr)


if __name__ == "__main__":
    main()
