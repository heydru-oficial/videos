# Videos

Videos hechos con código en el servidor de launchpad (`vmi3472429.contaboserver.net`),
publicados en **https://videos.heydru.com**.

## Contenido

| Carpeta | Qué hay |
|---|---|
| `frutinovela/` | La Frutinovela: telenovela de frutas con cuerpo de palitos, en blanco y negro, escenas fijas sin animación, 640×360. |
| `web/` | La página videos.heydru.com: contenedor nginx y el script `publicar.py`. |
| `instalar-dependencias.sh` | Instala ffmpeg si falta. |

## Dependencias del sistema

Instalada con apt en el servidor el 2026-12-25:

| Paquete | Versión | Para qué |
|---|---|---|
| `ffmpeg` | 7:6.1.1-3ubuntu5 | Pasa los dibujos SVG a PNG (con librsvg) y une las escenas en el MP4. |

`sox` también se instaló ese día para el modo de voz de Claude Code (`/voice`), pero
se desinstaló el mismo día (con `libsox3`, `libsox-fmt-alsa`, `libsox-fmt-base` y las
librerías que quedaron sin uso: `libltdl7`, `libopencore-amrnb0`, `libopencore-amrwb0`,
`libwavpack1`) porque el servidor no tiene micrófono.

No hace falta nada de Python fuera de la librería estándar. El servidor no tiene
`pip` ni `python3-venv`, así que no se usa Pillow: los cuadros se dibujan como SVG
y ffmpeg los convierte.

Para instalar todo en otra máquina Ubuntu:

```bash
./instalar-dependencias.sh
```

## Hacer un video de la Frutinovela

La historia está en la lista `ESCENAS` de `frutinovela/hacer_video.py`. Cada escena
dice qué frutas aparecen, dónde, con qué cara (`feliz`, `triste`, `enojo`,
`nervios`, `susto`, `picara`) y qué brazos (`abajo`, `arriba`, `senala`, `jarras`,
`corazon`), y el texto del globo.

```bash
python3 frutinovela/hacer_video.py        # capítulo completo -> frutinovela_cap1.mp4
python3 frutinovela/hacer_video.py --5s   # versión de 5 segundos -> frutinovela_5s.mp4
```

Los cuadros intermedios quedan en `frutinovela/cuadros/` (no se suben a git).

## Publicar en videos.heydru.com

```bash
web/publicar.py frutinovela/frutinovela_cap1.mp4 "Título" "descripción opcional"
web/publicar.py --lista
web/publicar.py --quitar frutinovela_cap1.mp4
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
