#!/usr/bin/env python3
"""Arma un video de palitos en blanco y negro a partir de un guion JSON.

Uso:
    python3 hacer_video.py CARPETA/guion.json             # crea el MP4 junto al guion
    python3 hacer_video.py CARPETA/guion.json --publicar  # y lo sube a videos.heydru.com

Cada escena es un cuadro fijo. Si la escena tiene "texto", se muestra en un globo
y se lee en voz alta con Piper (texto a voz local). La duración de la escena sale
del audio: pausa_antes + voz + pausa_despues. Opcionalmente suena música de fondo.
El formato del guion está en README.md y en plantilla-guion.json.
Solo usa la librería estándar de Python, ffmpeg y Piper.
"""
import hashlib
import json
import os
import subprocess
import sys
import wave

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "lib"))
import musica  # noqa: E402
import palitos as P  # noqa: E402

PIPER_DIR = os.environ.get("PIPER_DIR", os.path.expanduser("~/.local/share/piper"))

PROPS_ATRAS = {
    "ventana_noche": lambda p: P.ventana_noche(p.get("x", 470), p.get("y", 36)),
    "frutero": lambda p: P.frutero_atras(p["x"], p.get("ancho", 230)),
    "cuchillo": lambda p: P.cuchillo(p["x"], mira=p.get("mira", -1)),
}
PROPS_DELANTE = {
    "frutero": lambda p: P.frutero_delante(p["x"], p.get("ancho", 230)),
    "pina_grande": lambda p: P.pina_grande(p["x"], p.get("cara", "dormido"), p.get("gorro", True)),
}


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], check=True)


def duracion_wav(ruta):
    with wave.open(ruta) as f:
        return f.getnframes() / f.getframerate()


def voz(texto, cfg, cache):
    """Genera (o reutiliza) el WAV de una frase. Devuelve la ruta."""
    modelo = cfg.get("modelo", "es_MX-claude-high")
    tono = float(cfg.get("tono", 1.0))
    lento = float(cfg.get("lentitud", 1.0))
    clave = hashlib.sha1(json.dumps([texto, modelo, tono, lento]).encode()).hexdigest()[:16]
    final = os.path.join(cache, f"voz-{clave}.wav")
    if os.path.exists(final):
        return final
    crudo = final + ".crudo.wav"
    onnx = os.path.join(PIPER_DIR, "voces", modelo + ".onnx")
    if not os.path.exists(onnx):
        sys.exit(f"Falta la voz {onnx}. Corre ./instalar-dependencias.sh")
    subprocess.run([os.path.join(PIPER_DIR, "piper", "piper"), "--model", onnx, "--length_scale", str(lento),
                    "--output_file", crudo], input=texto.encode(), check=True, capture_output=True)
    # Sube el tono sin cambiar la velocidad (voz más "de fruta").
    filtro = f"asetrate=22050*{tono},aresample=44100,atempo={1/tono:.5f}" if tono != 1.0 else "aresample=44100"
    ffmpeg("-i", crudo, "-af", filtro, "-ac", "1", final)
    os.remove(crudo)
    return final


def dibujar(esc):
    c = []
    for p in esc.get("props", []):
        if p["tipo"] in PROPS_ATRAS:
            c += PROPS_ATRAS[p["tipo"]](p)
    for q in esc.get("personajes", []):
        c += P.personaje(q["fruta"], q["x"], q.get("cara", "feliz"), q.get("brazos", "abajo"),
                         q.get("mira", 1), q.get("nombre"), q.get("accesorios"))
    for p in esc.get("props", []):
        if p["tipo"] in PROPS_DELANTE:
            c += PROPS_DELANTE[p["tipo"]](p)
    if esc.get("texto") and esc.get("globo", True):
        habla = esc.get("habla", esc["personajes"][0]["x"] if esc.get("personajes") else P.W / 2)
        c += P.globo(esc["texto"], habla, ancho=esc.get("ancho_globo", 280))[0]
    if esc.get("narrador"):
        c += P.narrador(esc["narrador"])[0]
    return P.svg(c)


def armar(ruta_guion, publicar=False):
    carpeta = os.path.dirname(os.path.abspath(ruta_guion))
    with open(ruta_guion, encoding="utf-8") as f:
        g = json.load(f)
    cuadros = os.path.join(carpeta, "cuadros")
    os.makedirs(cuadros, exist_ok=True)
    salida = os.path.join(carpeta, g["salida"])
    cfg_voz = g.get("voz", {})
    antes_def, despues_def = g.get("pausa_antes", 0.8), g.get("pausa_despues", 1.5)

    # 1) voces y duraciones
    tramos, t = [], 0.0
    for i, esc in enumerate(g["escenas"]):
        antes, despues = esc.get("pausa_antes", antes_def), esc.get("pausa_despues", despues_def)
        wav = voz(esc["texto"], {**cfg_voz, **esc.get("voz", {})}, cuadros) if esc.get("texto") else None
        dur = antes + (duracion_wav(wav) if wav else 0) + despues
        dur = round(max(dur, esc.get("segundos", 0)), 2)
        tramos.append((i, wav, t + antes, dur))
        t += dur
    total = round(t, 2)

    # 2) cuadros
    lista = os.path.join(cuadros, "lista.txt")
    with open(lista, "w") as f:
        for i, _, _, dur in tramos:
            base = os.path.join(cuadros, f"esc{i:02d}")
            with open(base + ".svg", "w", encoding="utf-8") as s:
                s.write(dibujar(g["escenas"][i]))
            ffmpeg("-i", base + ".svg", base + ".png")
            f.write(f"file '{base}.png'\nduration {dur}\n")
        f.write(f"file '{base}.png'\n")

    # 3) audio: voces en su momento + música de fondo
    entradas, filtros, etiquetas = [], [], []
    voces = [(w, ini) for _, w, ini, _ in tramos if w]
    for k, (w, ini) in enumerate(voces):
        entradas += ["-i", w]
        ms = int(ini * 1000)
        filtros.append(f"[{k}:a]adelay={ms}|{ms}[v{k}]")
        etiquetas.append(f"[v{k}]")
    m = g.get("musica")
    if m:
        wav_m = os.path.join(cuadros, "musica.wav")
        musica.generar(wav_m, total, m.get("melodia", "noche_de_paz"))
        entradas += ["-i", wav_m]
        filtros.append(f"[{len(voces)}:a]volume={m.get('volumen', 0.18)}[m]")
        etiquetas.append("[m]")
    audio = os.path.join(cuadros, "audio.wav")
    if etiquetas:
        filtros.append("".join(etiquetas) + f"amix=inputs={len(etiquetas)}:duration=longest:normalize=0,"
                       f"apad,atrim=0:{total},alimiter=limit=0.95[a]")
        ffmpeg(*entradas, "-filter_complex", ";".join(filtros), "-map", "[a]", "-ar", "44100", "-ac", "2", audio)
    else:
        ffmpeg("-f", "lavfi", "-i", f"anullsrc=r=44100:cl=stereo", "-t", str(total), audio)

    # 4) video final
    ffmpeg("-f", "concat", "-safe", "0", "-i", lista, "-i", audio,
           "-vf", "fps=25,format=yuv420p", "-c:v", "libx264", "-tune", "stillimage", "-crf", "23",
           "-c:a", "aac", "-b:a", "96k", "-shortest", "-movflags", "+faststart", salida)
    print(f"Listo: {salida}  ({len(tramos)} escenas, {total:.1f} s)", flush=True)

    if publicar:
        subprocess.run([sys.executable, os.path.join(AQUI, "web", "publicar.py"), salida,
                        g.get("titulo", g["salida"]), g.get("descripcion", "")], check=True)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        sys.exit(__doc__)
    armar(args[0], publicar="--publicar" in sys.argv)
