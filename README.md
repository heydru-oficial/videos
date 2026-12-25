# Videos

Videos de frutas con cuerpo de palitos, en blanco y negro, hechos con código en el
servidor de launchpad (`vmi3472429.contaboserver.net`) y publicados en
**https://videos.heydru.com**.

## Contenido

| Ruta | Qué hay |
|---|---|
| `hacer_video.py` | Arma un video (cuadros + voz + música) a partir de un `guion.json`. |
| `plantilla-guion.json` | Guion de ejemplo con todas las opciones, para copiar. |
| `lib/palitos.py` | Los dibujos: frutas, caras, brazos, globos, ventana, frutero, cuchillo, piña gigante, gorro navideño. |
| `lib/musica.py` | Música de fondo sintetizada (caja de música). Trae *Noche de paz* (dominio público). |
| `manzana-nochebuena/` | «La Manzana en Nochebuena»: monólogo de 20 s con voz y música. |
| `frutinovela/` | La Frutinovela, capítulo 1 (55 s) y su versión de 5 s. Sin voz; tiene su propio script. |
| `web/` | La página videos.heydru.com: contenedor nginx y `publicar.py`. |
| `instalar-dependencias.sh` | Instala ffmpeg, Piper y la voz. |

## Hacer un video nuevo

```bash
mkdir mi-video
cp plantilla-guion.json mi-video/guion.json      # editar el guion
python3 hacer_video.py mi-video/guion.json        # crea mi-video/<salida>.mp4
python3 hacer_video.py mi-video/guion.json --publicar   # y lo sube a videos.heydru.com
```

Tarda unos 25 segundos para un video de 20 s. Las voces quedan en caché: si solo cambias
el dibujo, no se vuelven a generar.

### Formato del guion

Nivel superior:

| Campo | Qué es |
|---|---|
| `titulo`, `descripcion` | Lo que se muestra en videos.heydru.com. |
| `salida` | Nombre del MP4 (se guarda junto al guion). |
| `voz` | `modelo` (voz de Piper), `tono` (1.0 normal, 1.1 más agudo), `lentitud` (1.0 normal, 1.2 más lento). |
| `musica` | `melodia` (`noche_de_paz`) y `volumen` (0.16 queda de fondo). Si no se pone, no hay música. |
| `pausa_antes`, `pausa_despues` | Segundos de silencio antes y después de cada frase (por defecto 0.8 y 1.5). |
| `escenas` | Lista de escenas, cada una es un cuadro fijo. |

Cada escena:

| Campo | Qué es |
|---|---|
| `texto` | Lo que dice la fruta: va en un globo y se lee con voz. |
| `habla` | Posición x hacia donde apunta el globo (por defecto, el primer personaje). |
| `globo` | `false` para que se escuche sin globo. |
| `narrador` | Texto en un recuadro arriba (no se lee en voz alta). |
| `voz` | Cambia la voz solo en esta escena, por ejemplo `{"tono": 1.15}`. |
| `segundos` | Duración mínima (útil en escenas sin voz). |
| `pausa_antes`, `pausa_despues` | Igual que arriba, solo para esta escena. |
| `personajes` | Lista de frutas (ver abajo). |
| `props` | Objetos: `ventana_noche`, `frutero` (`x`), `cuchillo` (`x`, `mira`), `pina_grande` (`x`, `cara`, `gorro`). |

Cada personaje: `fruta` (`manzana`, `platano`, `fresa`, `pina`), `x` (0 a 640; el centro
es 320), `cara` (`feliz`, `triste`, `enojo`, `nervios`, `susto`, `picara`, `reojo`,
`dormido`, `calladita`), `brazos` (`abajo`, `arriba`, `senala`, `jarras`, `corazon`,
`silencio`), `mira` (1 derecha, -1 izquierda), `nombre` (texto abajo, opcional),
`accesorios` (`lentes`, `baston`, `gorro`).

La duración de cada escena es `pausa_antes + voz + pausa_despues`. Para un video de unos
20 s con 3 frases cortas, sirven pausas de 1.2 y 1.8.

## Dependencias

| Qué | Versión | Cómo se instala | Para qué |
|---|---|---|---|
| `ffmpeg` | 7:6.1.1-3ubuntu5 | apt (2026-12-25) | SVG a PNG (librsvg), mezcla de audio, MP4. |
| Piper | 2023.11.14-2 | descarga en `~/.local/share/piper`, sin sudo | Texto a voz local. |
| Voz `es_MX-claude-high` | piper-voices v1.0.0 | descarga, 63 MB, licencia Apache-2.0 | Voz de las frutas. |

`./instalar-dependencias.sh` instala lo que falte y verifica las descargas por sha256.
La voz no se sube a git por su tamaño.

No hace falta nada de Python fuera de la librería estándar. El servidor no tiene `pip`
ni `python3-venv`, así que no se usa Pillow: los cuadros se dibujan como SVG y ffmpeg
los convierte.

`sox` se instaló el 2026-12-25 para el modo de voz de Claude Code (`/voice`) y se
desinstaló ese mismo día (con `libsox3`, `libsox-fmt-alsa`, `libsox-fmt-base`, `libltdl7`,
`libopencore-amrnb0`, `libopencore-amrwb0` y `libwavpack1`) porque el servidor no tiene
micrófono.

## Frutinovela (capítulo 1)

Su historia está en la lista `ESCENAS` de `frutinovela/hacer_video.py` y usa los mismos
dibujos de `lib/palitos.py`.

```bash
python3 frutinovela/hacer_video.py        # capítulo completo -> frutinovela_cap1.mp4
python3 frutinovela/hacer_video.py --5s   # versión de 5 segundos -> frutinovela_5s.mp4
```

## Publicar en videos.heydru.com

`hacer_video.py --publicar` lo hace solo. A mano:

```bash
web/publicar.py carpeta/video.mp4 "Título" "descripción opcional"
web/publicar.py --lista
web/publicar.py --quitar video.mp4
```

El script copia el video a `/opt/launchpad/caddy/sites/videos`, guarda los datos en
`videos.json` y vuelve a generar `index.html`. No hace falta reiniciar nada.

## Cómo está montada la página

- Contenedor `launchpad-videos` (nginx sin privilegios), definido en
  `web/docker-compose.yml`, conectado a la red `launchpad_edge`, sin puertos publicados.
  Se levanta con `docker compose -f web/docker-compose.yml up -d`.
- Caddy (repo [heydru-oficial/launchpad](https://github.com/heydru-oficial/launchpad),
  `compose/caddy/Caddyfile`) recibe `videos.heydru.com` y lo pasa a `launchpad-videos:8080`.
- DNS en Cloudflare: registro `A videos.heydru.com` → IP del servidor, sin proxy.
- La página es pública pero no aparece en buscadores (`noindex`).
