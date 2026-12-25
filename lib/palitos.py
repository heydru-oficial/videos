"""Dibujos de palitos en blanco y negro (SVG) para los videos de frutas.

Lo usan frutinovela/hacer_video.py y hacer_video.py (videos desde un guion).
Solo libreria estandar.
"""
import textwrap
from xml.sax.saxutils import escape

W, H = 640, 360
SUELO = 330
FUENTE = "DejaVu Sans"

TRAZO = 'stroke="black" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"'
HY = 168  # centro vertical de la cabeza


# ---------- caras ----------
def cara(cx, expr, sep=9, mira=1):
    hy = HY
    s = []
    r = 4 if expr == "susto" else 2.6
    if expr == "reojo":  # ojos abiertos mirando de lado + gota de sudor
        for ex in (cx - sep, cx + sep):
            s.append(f'<circle cx="{ex}" cy="{hy-6}" r="5" fill="white" stroke="black" stroke-width="2"/>')
            s.append(f'<circle cx="{ex+3*mira}" cy="{hy-6}" r="2.4" fill="black"/>')
        s.append(f'<path d="M{cx-9},{hy+12} l4,-3 l4,3 l4,-3 l4,3" fill="none" {TRAZO}/>')
        gx = cx - 30 * mira
        s.append(f'<path d="M{gx},{hy-26} q-5,9 0,11 q5,-2 0,-11 Z" fill="white" stroke="black" stroke-width="2"/>')
        return s
    if expr == "dormido":  # ojos cerrados, sonrisa tranquila
        for ex in (cx - sep, cx + sep):
            s.append(f'<path d="M{ex-4},{hy-6} q4,4 8,0" fill="none" stroke="black" stroke-width="2.4" stroke-linecap="round"/>')
        s.append(f'<path d="M{cx-6},{hy+9} Q{cx},{hy+14} {cx+6},{hy+9}" fill="none" {TRAZO}/>')
        return s
    if expr == "calladita":  # ojos de lado, boca chiquita cerrada
        s.append(f'<circle cx="{cx-sep+2*mira}" cy="{hy-6}" r="2.6" fill="black"/>')
        s.append(f'<circle cx="{cx+sep+2*mira}" cy="{hy-6}" r="2.6" fill="black"/>')
        s.append(f'<line x1="{cx-4}" y1="{hy+11}" x2="{cx+4}" y2="{hy+11}" {TRAZO}/>')
        return s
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


def personaje(fruta, x, expr="feliz", brazos="abajo", mira=1, nombre=None, accesorios=None):
    """Dibuja una fruta con cuerpo de palitos. mira=1 derecha, -1 izquierda.

    accesorios: lista con "lentes", "baston" y/o "gorro" (gorro navideño).
    Si es None, la piña lleva lentes y bastón (Doña Piña) y las demás nada.
    """
    if accesorios is None:
        accesorios = ["lentes", "baston"] if fruta == "pina" else []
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
    elif brazos == "silencio":  # un dedo en la boca
        pts = [((x - 24, 266),), ((x + 22 * mira, 214), (x + 4 * mira, HY + 12))]
    elif brazos == "corazon":
        pts = [((x - 20, 246), (x - 2, 236)), ((x + 20, 246), (x + 2, 236))]
    else:
        pts = [((x - 24, 266),), ((x + 24, 266),)]
    for brazo in pts:
        p = " ".join(f"{px},{py}" for px, py in ((x, hombro),) + brazo)
        s.append(f'<polyline points="{p}" fill="none" {TRAZO}/>')
    if "baston" in accesorios:  # baston de la abuela
        mano = pts[0 if mira == -1 else 1][-1]
        s.append(f'<line x1="{mano[0]}" y1="{mano[1]-6}" x2="{mano[0]+4*mira}" y2="{SUELO}" {TRAZO}/>')
        s.append(f'<path d="M{mano[0]},{mano[1]-6} q{8*mira},-10 {14*mira},0" fill="none" {TRAZO}/>')
    # cabeza y cara
    s += cabeza(fruta, x)
    sep = 6 if fruta == "platano" else 9
    s += [e for e in cara(x, expr, sep, mira)]
    if "lentes" in accesorios:  # lentes de abuela
        s.append(f'<circle cx="{x-9}" cy="{HY-6}" r="7" fill="none" stroke="black" stroke-width="2"/>')
        s.append(f'<circle cx="{x+9}" cy="{HY-6}" r="7" fill="none" stroke="black" stroke-width="2"/>')
        s.append(f'<line x1="{x-2}" y1="{HY-6}" x2="{x+2}" y2="{HY-6}" stroke="black" stroke-width="2"/>')
    if "gorro" in accesorios:
        tope = HY - (62 if fruta == "pina" else 36)
        s += gorro_navideno(x, tope)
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


# ---------- objetos y fondos ----------
def gorro_navideno(x, base_y, ancho=64, lado=1):
    """Gorro de Papá Noel: punta caída hacia `lado` (1 derecha, -1 izquierda), borde y pompón."""
    a = ancho / 2
    px, py = x + lado * a * 1.05, base_y - ancho * 0.55  # punta caída
    cx, cy = x - lado * a * 0.1, base_y - ancho * 1.25    # control: hace la curva alta
    return [
        f'<path d="M{x-a+5},{base_y} Q{cx},{cy} {px},{py} Q{x+lado*a*0.35},{base_y-ancho*0.5} '
        f'{x+a-5},{base_y} Z" fill="white" {TRAZO}/>',
        f'<circle cx="{px}" cy="{py}" r="{max(6, ancho*0.08):.0f}" fill="white" {TRAZO}/>',
        f'<rect x="{x-a}" y="{base_y-7}" width="{ancho}" height="14" rx="7" fill="white" {TRAZO}/>',
    ]


def ventana_noche(x=470, y=36, w=140, h=110):
    """Ventana con luna menguante y estrellas."""
    s = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="white" {TRAZO}/>',
         f'<line x1="{x+w/2}" y1="{y}" x2="{x+w/2}" y2="{y+h}" stroke="black" stroke-width="2"/>',
         f'<line x1="{x}" y1="{y+h/2}" x2="{x+w}" y2="{y+h/2}" stroke="black" stroke-width="2"/>']
    lx, ly = x + w * 0.27, y + h * 0.27
    s.append(f'<path d="M{lx+6},{ly-14} A15,15 0 1,0 {lx+6},{ly+14} A11,11 0 1,1 {lx+6},{ly-14} Z" fill="black"/>')
    for sx, sy in [(0.7, 0.2), (0.85, 0.36), (0.62, 0.75), (0.2, 0.75), (0.88, 0.82)]:
        s.append(estrella(x + w * sx, y + h * sy, 4))
    return s


def estrella(x, y, r):
    return (f'<path d="M{x},{y-r} L{x+r*0.3},{y-r*0.3} L{x+r},{y} L{x+r*0.3},{y+r*0.3} L{x},{y+r} '
            f'L{x-r*0.3},{y+r*0.3} L{x-r},{y} L{x-r*0.3},{y-r*0.3} Z" fill="black"/>')


def frutero_atras(x, ancho=230, borde=278):
    a = ancho / 2
    return [f'<path d="M{x-a},{borde} A{a},14 0 0,1 {x+a},{borde}" fill="none" {TRAZO}/>']


def frutero_delante(x, ancho=230, borde=278):
    """Parte delantera del frutero: tapa las piernas de quien está dentro."""
    a = ancho / 2
    fondo = SUELO - 10
    return [
        f'<path d="M{x-a},{borde} Q{x-a+6},{fondo-4} {x-a*0.55},{fondo} L{x+a*0.55},{fondo} '
        f'Q{x+a-6},{fondo-4} {x+a},{borde} A{a},14 0 0,1 {x-a},{borde} Z" fill="white" {TRAZO}/>',
        f'<path d="M{x-a*0.3},{fondo} L{x-a*0.36},{SUELO} L{x+a*0.36},{SUELO} L{x+a*0.3},{fondo}" fill="white" {TRAZO}/>',
    ]


def cuchillo(x, y=SUELO - 7, largo=140, mira=-1):
    """Cuchillo acostado sobre la mesa; mira=-1 la punta hacia la izquierda."""
    m = largo * 0.6
    p, h = x + mira * m, x - mira * (largo - m)
    return [
        f'<path d="M{x},{y-10} L{p-mira*14},{y-10} Q{p},{y-8} {p},{y+4} L{x},{y+4} Z" fill="white" {TRAZO}/>',
        f'<line x1="{x+mira*12}" y1="{y-4}" x2="{p-mira*24}" y2="{y-4}" stroke="black" stroke-width="1.2"/>',
        f'<rect x="{min(x, h)}" y="{y-8}" width="{abs(h-x)}" height="13" rx="5" fill="black"/>',
    ]


def pina_grande(x, expr="dormido", gorro=True):
    """Piña gigante sin cuerpo de palitos, sentada en el suelo (sirve para esconderse)."""
    cy, rx, ry = SUELO - 92, 70, 92
    s = []
    if not gorro:
        s.append(f'<polyline points="{x-34},{cy-ry+12} {x-46},{cy-ry-38} {x-14},{cy-ry-6} {x},{cy-ry-52} '
                 f'{x+14},{cy-ry-6} {x+46},{cy-ry-38} {x+34},{cy-ry+12}" fill="white" {TRAZO}/>')
    s.append(f'<ellipse cx="{x}" cy="{cy}" rx="{rx}" ry="{ry}" fill="white" {TRAZO}/>')
    for dx, dy in [(-40, 10), (0, 30), (40, 10), (-30, 50), (30, 50), (0, 70), (-48, -20), (48, -20)]:
        px, py = x + dx, cy + dy
        s.append(f'<path d="M{px-5},{py-5} L{px+5},{py+5} M{px+5},{py-5} L{px-5},{py+5}" stroke="black" stroke-width="1.6"/>')
    hy_off = (cy - 40) - HY
    s.append(f'<g transform="translate(0,{hy_off})">' + "".join(cara(x, expr)) + '</g>')
    if gorro:
        s += gorro_navideno(x, cy - ry + 10, ancho=104, lado=-1)
    return s
