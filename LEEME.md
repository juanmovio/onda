# onda — marca ficticia de audio tech (portfolio de Juan Manuel Movio)

**onda** (siempre en minúscula) es una marca inventada de audio para el Behance de Juan Manuel, diseñador multimedial de Buenos Aires. Abarca identidad, renders 3D ultra realistas, motion, web y packaging.

- **Tagline:** "sonido que se expande."
- **Línea de productos:**
  - **onda uno**: auriculares in-ear.
  - **onda pro**: headset gamer con logo LED.
  - **onda ola**: parlante portátil tipo JBL Charge 6.

## Identidad

- **Isotipo "cresta y valle":** dos semicírculos que forman una onda. La cresta va en hueso y el valle en rojo señal. Es monolínea: radio 46, trazo 8.
- **Wordmark:** geométrico y monolínea.
  - Cada letra mide 100 de ancho, con paso de 116 y trazo de 8.
  - Las letras suben y bajan alternadas (−11 / +11), como una onda.
  - La "n" lleva una pata extra. La "d" tiene ascendente hasta −52.
- **Colores:**
  - hueso #EEEBE4
  - carbón #1C1B19
  - rojo señal #B3322A
  - nácar #D6D1C7
  - sombra #4A4743
- **Tipografías:** Urbanist (bold y light) e IBM Plex Mono.
  - No están instaladas en la PC. En After Effects las palabras se arman como capas de forma a partir de `08_scripts\after\glyphs.jsx`, y el texto mono usa Consolas.
- **Lenguaje del motion:**
  - Fondo oscuro, suspenso y luz que barre el producto.
  - Palabras cortas en Urbanist light, con specs en mono mayúscula.
  - El isotipo se dibuja solo.
  - Cierre abajo a la izquierda: wordmark + producto en rojo + tagline + "ONDA X · 2027".

## Carpetas

| Carpeta | Qué hay |
|---|---|
| `00_instrucciones` | **ESTADO.md** (dónde estamos), **BITACORA.md** (historial) y el prompt de traspaso |
| `01_identidad` | logo (SVG), feed de Instagram, animaciones del logo y separadores animados |
| `02_uno` | onda uno: modelos .blend y .glb, renders y motion (`onda-subilo`, vigente **v4**) |
| `03_pro` | onda pro: modelos (v4 y v5-motion), renders v1, v2 y editorial, motions (v1 → v3 final) y proyectos de After Effects |
| `04_ola` | onda ola: modelo `onda-parlante-v6.blend`, renders por versión, motion y proyecto de After Effects |
| `05_linea` | la línea completa: modelos de línea, mockup y editorial, y el motion `onda-linea` |
| `06_behance` | **`editoriales\`**: piezas editoriales editables (HTML, PDF y PNG; ver su LEEME); portada, loop (mp4 y gif), editorial pro, mockup uno y **`onda-carrusel-4k.mp4`** (los 3 reels en carrusel para incrustar) |
| `07_audio` | música (Pixabay), efectos (Pixabay, incluidos los `sfx_letra_*` del texto) y pistas de cada motion |
| `09_web` | **tienda online** de onda: `onda-web-v1\` (index.html + assets, ver su LEEME) |
| `08_scripts` | scripts de After Effects (`build_*.jsx`, `lib_onda.jsx`, `glyphs.jsx`), textos de Blender exportados de cada .blend y scripts de la nube |

La carpeta de trabajo original sigue en `C:\Users\pc\Documents\onda`, con las secuencias de render `cy_*` (varios GB). Acá hay **copias**, ordenadas.

## Cómo se trabaja técnicamente

- **Blender 5.2:** se maneja con la herramienta MCP `execute_blender_code`.
  - Los renders largos se lanzan con `subprocess.Popen([bpy.app.binary_path, "-b", archivo, ...])` en segundo plano.
  - Desde el Python de Blender se pueden copiar y escribir archivos en cualquier lugar de la PC.
- **After Effects 2026:** se maneja con las herramientas MCP (`run_jsx` con `libraries` = [`glyphs.jsx`, `lib_onda.jsx`]).
  - Cuidado con la memoria: la interfaz llegó a 20 GB y colgó la PC. Usá pocas capturas.
  - Para renderizar, guardá, cerrá After Effects y corré **aerender** desde un .bat.
  - Si al abrir aparece "Crash Repair", clickeá Continue.
- **Glifo "l" light:** falta en `glyphs.jsx`. Parchealo con `GLYPHS.l.l = [168, [[60,0,0,0,0,0,60,-750,0,0,0,0,108,-750,0,0,0,0,108,0,0,0,0,0]]];`.

## Behance

- Borrador: https://www.behance.net/juanmanuelmovio/drafts (proyecto «onda»). Juan Manuel está logueado en su Chrome.
- Behance **no** deja poner videos lado a lado ni achicarlos: cada video incrustado ocupa todo el ancho. Por eso los reels van juntos dentro de un solo video horizontal (`06_behance\onda-carrusel-4k.mp4`) subido a YouTube.
- No publicar nada sin que Juan Manuel lo pida.
