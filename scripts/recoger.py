"""Recoge del canal ntfy los avisos de visitas de las apps y los guarda en datos/visitas.json.
ntfy solo guarda los mensajes unas 12 horas, por eso esto se ejecuta cada hora."""
import json, urllib.request, pathlib

TEMA = "visitas-lorenzito-9b95865c"
F = pathlib.Path(__file__).resolve().parent.parent / "datos" / "visitas.json"

datos = json.loads(F.read_text(encoding="utf-8"))
url = f"https://ntfy.sh/{TEMA}/json?poll=1&since=all"   # todo lo que ntfy aún guarda; los repetidos se descartan por id
with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "visitas-lorenzito"}), timeout=60) as r:
    lineas = r.read().decode("utf-8").splitlines()

vistos = {x[0] for x in datos["v"][-5000:]}
nuevos = 0
for l in lineas:
    try:
        m = json.loads(l)
    except ValueError:
        continue
    if m.get("event") != "message":
        continue
    datos["ultimo"] = m["id"]
    try:
        c = json.loads(m.get("message", ""))
    except ValueError:
        continue
    if not isinstance(c, dict) or not c.get("a") or m["id"] in vistos:
        continue
    # [id, hora unix, app, evento, aparato, sistema, navegador, instalada, idioma, segundos, ip, ciudad, operador]
    datos["v"].append([m["id"], m["time"], str(c.get("a"))[:20], str(c.get("e"))[:12], str(c.get("d"))[:12],
                       str(c.get("so"))[:10], str(c.get("n"))[:10], 1 if c.get("i") else 0,
                       str(c.get("l"))[:10], int(c.get("s") or 0),
                       str(c.get("ip") or "")[:45], str(c.get("ci") or "")[:40], str(c.get("op") or "")[:40]])
    nuevos += 1

F.write_text(json.dumps(datos, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print("nuevos:", nuevos, "total:", len(datos["v"]))
