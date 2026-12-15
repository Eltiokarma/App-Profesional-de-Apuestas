"""Arma ids.json y marcas.json de la ventana, y baja el espejo del ciego y el
resumen de lecciones. Uso: DESDE=2026-12-16 HASTA=2026-12-22 python listar.py
(desde la carpeta de trabajo; las credenciales en SAD_API_BASE y SAD_TOKEN_COWORK)."""
import json, os, sys
from datetime import date, timedelta
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from api import get

d0, d1 = date.fromisoformat(os.environ["DESDE"]), date.fromisoformat(os.environ["HASTA"])
fixtures, marcas = {}, {}
d = d0
while d <= d1:
    fx = get("/fixtures", fecha=d.isoformat(), limit=500)
    fx = fx if isinstance(fx, list) else (fx.get("fixtures") or fx.get("items") or [])
    for i in range(0, len(fx), 100):
        lote = fx[i:i + 100]
        m = (get("/analisis/cowork/marcas", ids=",".join(str(f["id"]) for f in lote)) or {}).get("partes") or {}
        for f in lote:
            if str(f["id"]) in m:
                fixtures[str(f["id"])] = f
                marcas[str(f["id"])] = m[str(f["id"])]
    d += timedelta(days=1)
json.dump({"marcas": marcas, "fixtures": fixtures}, open("marcas.json", "w"), ensure_ascii=False)
json.dump(sorted(fixtures), open("ids.json", "w"))
json.dump(get("/analisis/cowork/ciego/espejo"), open("espejo.json", "w"), ensure_ascii=False)
json.dump(get("/analisis/cowork/lecciones", resumen="true", limite=2000), open("lecciones_resumen_2000.json", "w"), ensure_ascii=False)
print(len(fixtures), "partes en la ventana")
