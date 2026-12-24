#!/usr/bin/env python3
"""Publish a video to videos.heydru.com and regenerate the index page.

Usage:
    publicar.py VIDEO.mp4 "Título" ["descripción"]   add or replace a video
    publicar.py --quitar ARCHIVO.mp4                  remove a video
    publicar.py --lista                               show published videos
    publicar.py                                       just rebuild index.html

Only the Python standard library is used. Metadata lives in videos.json next
to the files; index.html is fully regenerated from it on every run.
"""
import datetime
import html
import json
import os
import re
import shutil
import subprocess
import sys

DIR = os.environ.get("VIDEOS_DIR", "/opt/launchpad/caddy/sites/videos")
META = os.path.join(DIR, "videos.json")


def cargar():
    try:
        with open(META, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []


def guardar(videos):
    tmp = META + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(videos, f, ensure_ascii=False, indent=2)
    os.replace(tmp, META)


def duracion(path):
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
            capture_output=True, text=True, check=True).stdout.strip()
        s = round(float(out))
        return f"{s // 60}:{s % 60:02d}"
    except Exception:
        return ""


def nombre_seguro(path):
    base = os.path.basename(path)
    base = re.sub(r"[^A-Za-z0-9._-]+", "-", base).strip("-")
    return base or "video.mp4"


def generar_index(videos):
    tarjetas = []
    for v in sorted(videos, key=lambda v: v["fecha"], reverse=True):
        src = html.escape(v["archivo"]) + f"?v={v.get('version', 1)}"
        desc = f'<p class="desc">{html.escape(v["descripcion"])}</p>' if v.get("descripcion") else ""
        meta = " · ".join(x for x in [v["fecha"][:10], v.get("duracion", "")] if x)
        tarjetas.append(f"""
    <article>
      <video controls playsinline preload="metadata" src="{src}"></video>
      <h2>{html.escape(v["titulo"])}</h2>
      <p class="meta">{html.escape(meta)} · <a href="{src}" download>descargar</a></p>
      {desc}
    </article>""")
    vacio = '<p class="vacio">Todavía no hay videos.</p>' if not videos else ""
    pagina = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Videos</title>
<style>
  :root {{ --bg:#fff; --fg:#111; --muted:#666; --line:#ddd; }}
  @media (prefers-color-scheme: dark) {{ :root {{ --bg:#111; --fg:#eee; --muted:#999; --line:#333; }} }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--fg);
         font:16px/1.45 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; }}
  main {{ max-width:720px; margin:0 auto; padding:20px 16px 48px; }}
  h1 {{ font-size:28px; margin:0 0 4px; }}
  .sub {{ color:var(--muted); margin:0 0 24px; }}
  article {{ border-top:1px solid var(--line); padding:20px 0; }}
  video {{ width:100%; aspect-ratio:16/9; background:#000; border-radius:8px; display:block; }}
  h2 {{ font-size:19px; margin:12px 0 2px; }}
  .meta, .desc {{ margin:2px 0; color:var(--muted); font-size:14px; }}
  .desc {{ color:var(--fg); font-size:15px; }}
  a {{ color:inherit; }}
  .vacio {{ color:var(--muted); }}
</style>
</head>
<body>
<main>
  <h1>Videos</h1>
  <p class="sub">{len(videos)} video{"s" if len(videos) != 1 else ""}, los más nuevos primero.</p>
  {vacio}{"".join(tarjetas)}
</main>
</body>
</html>
"""
    tmp = os.path.join(DIR, ".index.html.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(pagina)
    os.chmod(tmp, 0o644)
    os.replace(tmp, os.path.join(DIR, "index.html"))


def main(args):
    os.makedirs(DIR, exist_ok=True)
    videos = cargar()
    if args[:1] == ["--lista"]:
        for v in sorted(videos, key=lambda v: v["fecha"], reverse=True):
            print(f'{v["fecha"][:10]}  {v["archivo"]}  {v["titulo"]}')
        return
    if args[:1] == ["--quitar"]:
        nombre = os.path.basename(args[1])
        videos = [v for v in videos if v["archivo"] != nombre]
        try:
            os.remove(os.path.join(DIR, nombre))
        except FileNotFoundError:
            pass
        guardar(videos)
    elif args:
        origen, titulo = args[0], args[1] if len(args) > 1 else os.path.splitext(os.path.basename(args[0]))[0]
        descripcion = args[2] if len(args) > 2 else ""
        nombre = nombre_seguro(origen)
        destino = os.path.join(DIR, nombre)
        shutil.copyfile(origen, destino + ".tmp")
        os.chmod(destino + ".tmp", 0o644)
        os.replace(destino + ".tmp", destino)
        previo = next((v for v in videos if v["archivo"] == nombre), None)
        videos = [v for v in videos if v["archivo"] != nombre]
        videos.append({
            "archivo": nombre,
            "titulo": titulo,
            "descripcion": descripcion,
            "fecha": previo["fecha"] if previo else datetime.datetime.now().isoformat(timespec="seconds"),
            "duracion": duracion(destino),
            "version": (previo.get("version", 1) + 1) if previo else 1,
        })
        guardar(videos)
        print(f"Publicado: https://videos.heydru.com/  ({nombre})")
    generar_index(videos)


if __name__ == "__main__":
    main(sys.argv[1:])
