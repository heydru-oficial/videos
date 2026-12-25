"""Música de fondo sintetizada (caja de música), solo librería estándar.

Melodías de dominio público escritas como texto: "NOTA:octavos", separadas por
espacios. Los acordes del bajo van uno por compás.
"""
import array
import math
import wave

TASA = 44100

MELODIAS = {
    # Noche de paz (Franz Gruber, 1818), en Do mayor, compás 6/8.
    "noche_de_paz": {
        "octavo": 0.22,
        "compas": 6,
        "melodia": (
            "G4:3 A4:1 G4:2 E4:6 G4:3 A4:1 G4:2 E4:6 D5:4 D5:2 B4:6 C5:4 C5:2 G4:6 "
            "A4:4 A4:2 C5:3 B4:1 A4:2 G4:3 A4:1 G4:2 E4:6 A4:4 A4:2 C5:3 B4:1 A4:2 "
            "G4:3 A4:1 G4:2 E4:6 D5:4 D5:2 F5:3 D5:1 B4:2 C5:6 E5:6 "
            "C5:3 G4:1 E4:2 G4:3 F4:1 D4:2 C4:12"
        ),
        "bajo": "C3 C3 C3 C3 G2 G2 C3 C3 F2 F2 C3 C3 F2 F2 C3 C3 G2 G2 C3 C3 C3 G2 C3 C3",
    },
}

_SEMITONOS = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def frecuencia(nota):
    nombre, octava = nota[:-1], int(nota[-1])
    semi = _SEMITONOS[nombre[0]] + (1 if "#" in nombre else 0) - (1 if "b" in nombre[1:] else 0)
    midi = 12 * (octava + 1) + semi
    return 440.0 * 2 ** ((midi - 69) / 12)


def _tocar(buf, inicio, dur, f, vol, decaimiento):
    """Suma una nota tipo campanita (fundamental + armónicos con caída exponencial)."""
    n0 = int(inicio * TASA)
    n = min(int((dur + 1.2) * TASA), len(buf) - n0)
    w = 2 * math.pi * f / TASA
    for i in range(max(n, 0)):
        t = i / TASA
        env = math.exp(-t * decaimiento) * min(1.0, i / 200)
        buf[n0 + i] += vol * env * (math.sin(w * i) + 0.35 * math.sin(2 * w * i) + 0.12 * math.sin(3 * w * i))


def generar(ruta, duracion, nombre="noche_de_paz", fundido=2.0):
    """Escribe un WAV mono de `duracion` segundos repitiendo la melodía si hace falta."""
    m = MELODIAS[nombre]
    octavo, compas = m["octavo"], m["compas"]
    notas = [(n.split(":")[0], int(n.split(":")[1])) for n in m["melodia"].split()]
    bajo = m["bajo"].split()
    vuelta = sum(d for _, d in notas) * octavo
    buf = [0.0] * int((duracion + 0.5) * TASA)
    base = 0.0
    while base < duracion:
        t = base
        for nota, d in notas:
            if t >= duracion:
                break
            _tocar(buf, t, d * octavo, frecuencia(nota), 0.22, 3.0)
            t += d * octavo
        for i, nota in enumerate(bajo):
            tb = base + i * compas * octavo
            if tb < duracion:
                _tocar(buf, tb, compas * octavo, frecuencia(nota), 0.16, 1.6)
        base += vuelta
    total = int(duracion * TASA)
    pico = max(1e-9, max(abs(v) for v in buf[:total]))
    datos = array.array("h")
    for i in range(total):
        g = min(1.0, (total - i) / (fundido * TASA))  # fundido de salida
        datos.append(int(32767 * 0.8 * g * buf[i] / pico))
    with wave.open(ruta, "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(TASA)
        f.writeframes(datos.tobytes())
