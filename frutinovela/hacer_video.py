#!/usr/bin/env python3
"""Frutinovela: escenas fijas en blanco y negro con frutas de palitos.

Genera un SVG por escena, ffmpeg lo convierte a PNG y luego une todo en un MP4
de 640x360. Solo usa la libreria estandar de Python + ffmpeg.

Para editar la historia, cambia la lista ESCENAS al final del archivo.
"""
import os
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "lib"))
from palitos import FUENTE, H, W, escape, globo, grito, narrador, personaje, segundos, svg  # noqa: E402

CUADROS = os.path.join(AQUI, "cuadros")
SALIDA = os.path.join(AQUI, "frutinovela_cap1.mp4")


# ---------- la historia ----------
P = lambda *a, **k: ("p", a, k)  # noqa: E731


def escena(personajes, texto=None, tipo="globo", habla=None, segs=None):
    return dict(personajes=personajes, texto=texto, tipo=tipo, habla=habla, segs=segs)


def titulo():
    c = [
        f'<text x="{W/2}" y="62" font-family="{FUENTE}" font-size="50" font-weight="bold" text-anchor="middle">FRUTINOVELA</text>',
        f'<text x="{W/2}" y="92" font-family="{FUENTE}" font-size="18" font-style="italic" text-anchor="middle">Capítulo 1: Amor en el frutero</text>',
    ]
    for fruta, x in [("manzana", 110), ("platano", 250), ("fresa", 390), ("pina", 530)]:
        c += personaje(fruta, x, "feliz", "abajo")
    return svg(c), 4.5


def fin():
    c = [f'<text x="{W/2}" y="{H/2+10}" font-family="{FUENTE}" font-size="40" font-style="italic" '
         f'fill="white" text-anchor="middle">Continuará...</text>']
    return svg(c, fondo="black"), 3.5


ESCENAS = [
    escena([("platano", 220, "feliz", "abajo", 1, "Plátano"), ("fresa", 420, "feliz", "abajo", -1, "Fresa")],
           "En un frutero de la cocina... el amor está a punto de madurar.", tipo="narrador"),
    escena([("platano", 220, "feliz", "corazon", 1, "Plátano"), ("fresa", 420, "feliz", "abajo", -1, "Fresa")],
           "Fresa, desde que te vi en el mercado no puedo dormir.", habla=220),
    escena([("platano", 220, "feliz", "corazon", 1, "Plátano"), ("fresa", 420, "triste", "abajo", -1, "Fresa")],
           "Ay, Plátano... pero tú estás comprometido con Manzana.", habla=420),
    escena([("manzana", 110, "enojo", "jarras", 1, "Manzana"), ("platano", 330, "susto", "arriba", 1, "Plátano"),
            ("fresa", 510, "susto", "abajo", -1, "Fresa")],
           "¡Suelta a mi prometido, fresa descarada!", habla=110),
    escena([("manzana", 110, "enojo", "jarras", 1, "Manzana"), ("platano", 330, "nervios", "abajo", 1, "Plátano"),
            ("fresa", 510, "enojo", "senala", -1, "Fresa")],
           "¡Él me ama a mí! ¿Verdad, Plátano?", habla=510),
    escena([("manzana", 110, "enojo", "jarras", 1, "Manzana"), ("platano", 330, "nervios", "abajo", 1, "Plátano"),
            ("fresa", 510, "enojo", "abajo", -1, "Fresa")],
           "Yo... yo... necesito pensarlo.", habla=330),
    escena([("pina", 70, "enojo", "abajo", 1, "Doña Piña"), ("manzana", 230, "susto", "abajo", 1, "Manzana"),
            ("platano", 390, "susto", "abajo", -1, "Plátano"), ("fresa", 550, "susto", "abajo", -1, "Fresa")],
           "¡Basta! Ya no puedo callar este secreto.", habla=70),
    escena([("pina", 70, "triste", "abajo", 1, "Doña Piña"), ("manzana", 230, "nervios", "abajo", 1, "Manzana"),
            ("platano", 390, "nervios", "abajo", -1, "Plátano"), ("fresa", 550, "nervios", "abajo", -1, "Fresa")],
           "Plátano... Fresa... ¡ustedes dos son hermanos!", habla=70),
    escena([("pina", 70, "triste", "abajo", 1, "Doña Piña"), ("manzana", 230, "susto", "arriba", 1, "Manzana"),
            ("platano", 390, "susto", "arriba", -1, "Plátano"), ("fresa", 550, "susto", "arriba", -1, "Fresa")],
           "¡¿QUÉEE?!", tipo="grito", segs=3),
    escena([("pina", 70, "triste", "abajo", 1, "Doña Piña"), ("manzana", 230, "picara", "jarras", 1, "Manzana"),
            ("platano", 390, "triste", "abajo", -1, "Plátano"), ("fresa", 550, "triste", "abajo", -1, "Fresa")],
           "Je, je... entonces la boda sigue en pie.", habla=230),
]


def dibujar(e):
    c = []
    for fruta, x, expr, brazos, mira, nombre in e["personajes"]:
        c += personaje(fruta, x, expr, brazos, mira, nombre)
    if e["tipo"] == "narrador":
        t, n = narrador(e["texto"])
    elif e["tipo"] == "grito":
        t, n = grito(e["texto"])
    else:
        t, n = globo(e["texto"], e["habla"])
    return svg(c + t), e["segs"] or segundos(n)


def main():
    import sys
    os.makedirs(CUADROS, exist_ok=True)
    global SALIDA
    if "--5s" in sys.argv:  # version corta: solo el momento del secreto (3 s + 2 s)
        SALIDA = os.path.join(AQUI, "frutinovela_5s.mp4")
        cuadros = [(dibujar(ESCENAS[7])[0], 3.0), (dibujar(ESCENAS[8])[0], 2.0)]
    else:
        cuadros = [titulo()] + [dibujar(e) for e in ESCENAS] + [fin()]
    lista = []
    for i, (contenido, dur) in enumerate(cuadros):
        base = os.path.join(CUADROS, f"esc{i:02d}")
        with open(base + ".svg", "w", encoding="utf-8") as f:
            f.write(contenido)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", base + ".svg", base + ".png"], check=True)
        lista.append((base + ".png", dur))
    concat = os.path.join(CUADROS, "lista.txt")
    with open(concat, "w") as f:
        for png, dur in lista:
            f.write(f"file '{png}'\nduration {dur}\n")
        f.write(f"file '{lista[-1][0]}'\n")
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", concat,
        "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
        "-vf", "fps=25,format=yuv420p", "-c:v", "libx264", "-tune", "stillimage", "-crf", "23",
        "-c:a", "aac", "-b:a", "32k", "-shortest", "-movflags", "+faststart", SALIDA,
    ], check=True)
    total = sum(d for _, d in lista)
    print(f"Listo: {SALIDA}  ({len(lista)} escenas, ~{total:.0f} s)")


if __name__ == "__main__":
    main()
