#!/usr/bin/env python3
"""Frutinovela: escenas fijas en blanco y negro con frutas de palitos.

Genera un SVG por escena, ffmpeg lo convierte a PNG y luego une todo en un MP4
de 640x360. Solo usa la libreria estandar de Python + ffmpeg.

Para editar la historia, cambia la lista ESCENAS al final del archivo.
"""
import os
import subprocess
import textwrap
from xml.sax.saxutils import escape

W, H = 640, 360
SUELO = 330
FUENTE = "DejaVu Sans"
AQUI = os.path.dirname(os.path.abspath(__file__))
CUADROS = os.path.join(AQUI, "cuadros")
SALIDA = os.path.join(AQUI, "frutinovela_cap1.mp4")

TRAZO = 'stroke="black" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"'
HY = 168  # centro vertical de la cabeza


# ---------- caras ----------
def cara(cx, expr, sep=9):
    hy = HY
    s = []
    r = 4 if expr == "susto" else 2.6
    s.append(f'<circle cx="{cx-sep}" cy="{hy-6}" r="{r}" fill="black"/>')
    s.append(f'<circle cx="{cx+sep}" cy="{hy-6}" r="{r}" fill="black"/>')
    if expr == "feliz":
        s.append(f'<path d="M{cx-9},{hy+8} Q{cx},{hy+17} {cx+9},{hy+8}" fill="none" {TRAZO}/>')
    elif expr == "triste":
        s.append(f'<path d="M{cx-8},{hy+14} Q{cx},{hy+6} {cx+8},{hy+14}" fill="none" {TRAZO}/>')
        s.append(f'<line x1="{cx-sep-6}" y1="{hy-12}" x2="{cx-sep+4}" y2="{hy-16}" {TRAZO}/>')
        s.append(f'<line x1="{cx+sep+6}" y1="{hy-12}" x2="{cx+sep-4}" y2="{hy-16}" {TRAZO}/>')
    elif expr == "enojo":
        s.append(f'<line x1="{cx-8}" y1="{hy+11}" x2="{cx+8}" y2="{hy+11}" {TRAZO}/>')
        s.append(f'<line x1="{cx-sep-6}" y1="{hy-16}" x2="{cx-sep+5}" y2="{hy-11}" {TRAZO}/>')
        s.append(f'<line x1="{cx+sep+6}" y1="{hy-16}" x2="{cx+sep-5}" y2="{hy-11}" {TRAZO}/>')
    elif expr == "nervios":
        s.append(f'<path d="M{cx-9},{hy+11} l4,-3 l4,3 l4,-3 l4,3" fill="none" {TRAZO}/>')
        s.append(f'<line x1="{cx-sep-6}" y1="{hy-12}" x2="{cx-sep+4}" y2="{hy-16}" {TRAZO}/>')
        s.append(f'<line x1="{cx+sep+6}" y1="{hy-12}" x2="{cx+sep-4}" y2="{hy-16}" {TRAZO}/>')
    elif expr == "susto":
        s.append(f'<ellipse cx="{cx}" cy="{hy+12}" rx="5" ry="7" fill="white" {TRAZO}/>')
    elif expr == "picara":
        s.append(f'<path d="M{cx-9},{hy+9} Q{cx+2},{hy+15} {cx+10},{hy+5}" fill="none" {TRAZO}/>')
        s.append(f'<line x1="{cx-sep-6}" y1="{hy-14}" x2="{cx-sep+5}" y2="{hy-12}" {TRAZO}/>')
    return s


# ---------- cabezas de fruta ----------
def cabeza(fruta, x):
    hy = HY
    s = []
    if fruta == "manzana":
        s.append(f'<line x1="{x}" y1="{hy-30}" x2="{x+4}" y2="{hy-48}" {TRAZO}/>')
        s.append(f'<ellipse cx="{x+15}" cy="{hy-44}" rx="10" ry="5" transform="rotate(-25 {x+15} {hy-44})" fill="white" {TRAZO}/>')
        s.append(f'<path d="M{x},{hy-30} C{x+25},{hy-45} {x+48},{hy-20} {x+38},{hy+10} '
                 f'C{x+30},{hy+38} {x+10},{hy+42} {x},{hy+36} C{x-10},{hy+42} {x-30},{hy+38} {x-38},{hy+10} '
                 f'C{x-48},{hy-20} {x-25},{hy-45} {x},{hy-30} Z" fill="white" {TRAZO}/>')
    elif fruta == "fresa":
        s.append(f'<path d="M{x-36},{hy-22} Q{x},{hy-36} {x+36},{hy-22} Q{x+42},{hy+12} {x},{hy+46} '
                 f'Q{x-42},{hy+12} {x-36},{hy-22} Z" fill="white" {TRAZO}/>')
        s.append(f'<polyline points="{x-28},{hy-26} {x-20},{hy-42} {x-9},{hy-29} {x},{hy-46} '
                 f'{x+9},{hy-29} {x+20},{hy-42} {x+28},{hy-26}" fill="white" {TRAZO}/>')
        for dx, dy in [(-26, -14), (26, -14), (-22, 16), (22, 16), (-10, 30), (10, 30), (0, 38)]:
            s.append(f'<ellipse cx="{x+dx}" cy="{hy+dy}" rx="1.6" ry="2.6" fill="black"/>')
    elif fruta == "platano":
        o = -14  # desplazamiento para centrar la curva sobre el cuerpo
        a, b = x + o - 12, x + o
        s.append(f'<path d="M{a},{hy-50} C{b+62},{hy-32} {b+62},{hy+26} {a},{hy+44} '
                 f'C{b+10},{hy+20} {b+10},{hy-26} {a},{hy-50} Z" fill="white" {TRAZO}/>')
        s.append(f'<line x1="{a}" y1="{hy-50}" x2="{a-6}" y2="{hy-60}" stroke="black" stroke-width="6" stroke-linecap="round"/>')
        s.append(f'<circle cx="{a+1}" cy="{hy+44}" r="3" fill="black"/>')
    elif fruta == "pina":
        s.append(f'<polyline points="{x-20},{hy-30} {x-28},{hy-62} {x-9},{hy-38} {x},{hy-72} '
                 f'{x+9},{hy-38} {x+28},{hy-62} {x+20},{hy-30}" fill="white" {TRAZO}/>')
        s.append(f'<ellipse cx="{x}" cy="{hy+6}" rx="33" ry="40" fill="white" {TRAZO}/>')
        for dx, dy in [(-20, 26), (0, 32), (20, 26), (-24, 8), (24, 8)]:
            cx, cy = x + dx, hy + dy
            s.append(f'<path d="M{cx-4},{cy-4} L{cx+4},{cy+4} M{cx+4},{cy-4} L{cx-4},{cy+4}" stroke="black" stroke-width="1.5"/>')
    return [e for e in s if e]


def personaje(fruta, x, expr="feliz", brazos="abajo", mira=1, nombre=None):
    """Dibuja una fruta con cuerpo de palitos. mira=1 derecha, -1 izquierda."""
    s = []
    cuello, cadera, hombro = 212, 272, 228
    # piernas y cuerpo
    s.append(f'<line x1="{x}" y1="{cadera}" x2="{x-16}" y2="{SUELO}" {TRAZO}/>')
    s.append(f'<line x1="{x}" y1="{cadera}" x2="{x+16}" y2="{SUELO}" {TRAZO}/>')
    s.append(f'<line x1="{x}" y1="{cuello}" x2="{x}" y2="{cadera}" {TRAZO}/>')
    # brazos
    if brazos == "arriba":
        pts = [((x - 34, 188),), ((x + 34, 188),)]
    elif brazos == "senala":
        pts = [((x + 48 * mira, 220),), ((x - 22 * mira, 266),)]
    elif brazos == "jarras":
        pts = [((x - 26, 248), (x - 8, 264)), ((x + 26, 248), (x + 8, 264))]
    elif brazos == "corazon":
        pts = [((x - 20, 246), (x - 2, 236)), ((x + 20, 246), (x + 2, 236))]
    else:
        pts = [((x - 24, 266),), ((x + 24, 266),)]
    for brazo in pts:
        p = " ".join(f"{px},{py}" for px, py in ((x, hombro),) + brazo)
        s.append(f'<polyline points="{p}" fill="none" {TRAZO}/>')
    if fruta == "pina":  # baston de la abuela
        mano = pts[0 if mira == -1 else 1][-1]
        s.append(f'<line x1="{mano[0]}" y1="{mano[1]-6}" x2="{mano[0]+4*mira}" y2="{SUELO}" {TRAZO}/>')
        s.append(f'<path d="M{mano[0]},{mano[1]-6} q{8*mira},-10 {14*mira},0" fill="none" {TRAZO}/>')
    # cabeza y cara
    s += cabeza(fruta, x)
    sep = 6 if fruta == "platano" else 9
    s += [e for e in cara(x, expr, sep)]
    if fruta == "pina":  # lentes de abuela
        s.append(f'<circle cx="{x-9}" cy="{HY-6}" r="7" fill="none" stroke="black" stroke-width="2"/>')
        s.append(f'<circle cx="{x+9}" cy="{HY-6}" r="7" fill="none" stroke="black" stroke-width="2"/>')
        s.append(f'<line x1="{x-2}" y1="{HY-6}" x2="{x+2}" y2="{HY-6}" stroke="black" stroke-width="2"/>')
    if nombre:
        s.append(f'<text x="{x}" y="{SUELO+20}" font-family="{FUENTE}" font-size="13" '
                 f'text-anchor="middle">{escape(nombre)}</text>')
    return s


# ---------- textos ----------
def lineas(texto, ancho_px, fs):
    return textwrap.wrap(texto, max(8, int(ancho_px / (fs * 0.58))))


def globo(texto, x_hablante, posicion=None, ancho=260, fs=16):
    ls = lineas(texto, ancho - 24, fs)
    lh = fs * 1.25
    alto = len(ls) * lh + 18
    bx = posicion if posicion is not None else min(max(x_hablante - ancho / 2, 10), W - ancho - 10)
    by = 12
    s = []
    base_y = by + alto
    cola_x = min(max(x_hablante, bx + 30), bx + ancho - 30)
    s.append(f'<rect x="{bx}" y="{by}" width="{ancho}" height="{alto}" rx="14" fill="white" {TRAZO}/>')
    s.append(f'<polygon points="{cola_x-10},{base_y-2} {cola_x+10},{base_y-2} {x_hablante},{108}" fill="white"/>')
    s.append(f'<polyline points="{cola_x-10},{base_y} {x_hablante},{108} {cola_x+10},{base_y}" fill="none" {TRAZO}/>')
    for i, l in enumerate(ls):
        s.append(f'<text x="{bx+ancho/2}" y="{by+12+fs+i*lh}" font-family="{FUENTE}" font-size="{fs}" '
                 f'text-anchor="middle">{escape(l)}</text>')
    return s, len(texto.split())


def narrador(texto, fs=16):
    ls = lineas(texto, W - 60, fs)
    lh = fs * 1.3
    alto = len(ls) * lh + 16
    s = [f'<rect x="10" y="10" width="{W-20}" height="{alto}" fill="white" stroke="black" stroke-width="2"/>']
    for i, l in enumerate(ls):
        s.append(f'<text x="{W/2}" y="{10+8+fs+i*lh}" font-family="{FUENTE}" font-size="{fs}" '
                 f'font-style="italic" text-anchor="middle">{escape(l)}</text>')
    return s, len(texto.split())


def grito(texto, fs=44):
    return [f'<text x="{W/2}" y="80" font-family="{FUENTE}" font-size="{fs}" font-weight="bold" '
            f'text-anchor="middle">{escape(texto)}</text>'], 3


def svg(cuerpo, fondo="white"):
    piso = '' if fondo == "black" else f'<line x1="0" y1="{SUELO}" x2="{W}" y2="{SUELO}" stroke="black" stroke-width="2"/>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'<rect width="{W}" height="{H}" fill="{fondo}"/>{piso}' + "".join(cuerpo) + "</svg>")


def segundos(palabras):
    return round(max(3.0, 1.6 + palabras * 0.42), 1)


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
