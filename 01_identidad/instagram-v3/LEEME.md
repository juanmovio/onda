# onda · Instagram v3: feed cinematográfico (12 posts)

Pedido de Juan Manuel (14/12, 23:51), después de ver la v2: «cambiarlos y hacer las publis de otra manera, con estética más cinematográfica, cosas más grandes, generando intriga, más disruptivo». Además había productos que no se usaban.

**Este feed reemplaza a la v1 (`01_identidad\feed`, 9 posts con el modelo viejo de uno) y a la v2 (`01_identidad\instagram-v2`).** Esas carpetas no se tocaron.

## Qué cambia

- **Productos:**
  - Aparece **uno v3**, el modelo vigente con estuche cuadrado redondeado, en lugar del uno viejo de estuche redondo.
  - Se suman **onda eco**, con dos posts de intriga sin producto (no tiene modelo), y el **dongle** de pro.
- **Lenguaje:**
  - Fondo negro y producto gigante, a medias o en la sombra.
  - Tres recursos que se alternan:
    1. **Palabra gigante** que se sale del cuadro.
    2. **Subtítulo de película**, centrado, con raya de diálogo.
    3. **Franjas negras de cine**, con la imagen en una banda 2,39:1.
  - Arriba van el wordmark chico y una claqueta en mono («ONDA UNO — ESC. 01»). Abajo, en algunos, un código de tiempo.
- **Imágenes:**
  - Son cuadros de los motions aprobados (`onda-subilo-v4`, `onda-pro-v3`, `onda-ola`) y renders existentes (`pro2_det_usb`, `portada_raw_0060`). No se renderizó nada nuevo ni se tocaron materiales.
  - Solo se recortó (evitando los textos y las etiquetas del motion) y se aplicó gradación global: contraste, viñeta y grano de película. Script: `scripts\prep.py`.
  - Los fondos de eco son degradés generados.

## Los 12 posts (orden de publicación)

| # | Producto | Imagen | Texto |
|---|---|---|---|
| 01 | uno | auricular con filo de luz (subilo 1,6 s) | «escuchá.» gigante |
| 02 | uno | macro desenfocado, en franja de cine (subilo 13 s) | «— Cerrá los ojos. Subí el volumen.» |
| 03 | uno | auriculares flotando sobre el estuche (subilo 16,3 s) | «uno.» gigante + 40 H · CANCELACIÓN ACTIVA · 4,8 G |
| 04 | pro | headset en la sombra (pro 1,8 s) | «— ¿Qué se escucha cuando no se escucha nada?» |
| 05 | pro | copa con el logo de luz (pro 2,8 s) | «pausa.» gigante en rojo |
| 06 | pro / dongle | render `pro2_det_usb` | «<20 ms» + 2,4 GHZ · SIN DEMORA |
| 07 | ola | silueta en franja de cine (ola 1,2 s) | «— Algo late en la oscuridad.» |
| 08 | ola | malla con la onda roja (ola 3,2 s) | «late.» gigante |
| 09 | ola | parlante con el logo encendido (ola 9,6 s) | «ola.» gigante + 40 W · 24 H · IP67 |
| 10 | eco | negro con una luz tenue | «— Algo se está gestando.» + 15 · 03 · 2027 |
| 11 | eco | rojo | «eco» gigante en contorno + «el sonido, en casa.» |
| 12 | la línea | render `portada_raw_0060` | «— Tres formas de escuchar.» |

En la grilla, la primera fila es uno, la segunda pro, la tercera ola y la cuarta eco + la línea (el perfil de Instagram las muestra al revés: lo más nuevo arriba).

## Carpetas

- `posts\`: los `.jpg` 1080x1350 son **para subir a Instagram**. Los `.png` van al doble.
- `grilla\onda-cine-grilla.png` / `.jpg`: los 12 posts juntos, sin texto, sobre crema (1920x2852, exportado al doble).
- `editables\`: HTML editable y PDF de cada post y de la grilla (img\ y fonts\ al lado).
- `scripts\`:
  - `prep.py` hace los recortes y la gradación de las imágenes.
  - `gen_v3.py` genera los posts para Claude Design.
  - `render.py` hace el render local.

## Original en Claude Design

Está en el mismo lienzo de las editoriales: https://claude.ai/artifact/VPswuvLqJuWsgrmgszg7fd. Son las filas de abajo de todo: `v3-01-uno` … `v3-12-linea` y `v3-grilla`.

## Versión 2 (15/12, 00:10) — la que vale

A Juan Manuel algunos posts le parecieron «bugueados» y pidió que la tipografía también fuera grande. En la v2:

- **Sin franjas de cine:** los posts 02 (uno macro) y 07 (ola silueta) parecían un error. Ahora van a pantalla completa.
- **Los subtítulos chicos pasaron a tipografía grande** (Urbanist 300, de 96 a 120 px, en minúscula y con punto final):
  - 02 «cerrá los ojos. subí el volumen.»
  - 04 «¿qué se escucha cuando no se escucha nada?»
  - 07 «algo late en la oscuridad.»
  - 10 «algo se está gestando.», centrado
  - 11 «el sonido, en casa.»
  - 12 «tres formas de escuchar.»
- **Legibilidad:** se agregó una sombra suave abajo (y arriba en el 02) donde el texto cae sobre la imagen.
- **Limpieza:** en el 07 se apagó un brillo suelto del piso (13 px, no es parte del modelo) que quedaba pegado al texto.

**Archivos vigentes:**
- Posts 02, 04, 07, 10, 11 y 12: `posts\onda-cine-NN-...-v2.jpg/.png`.
- Posts 01, 03, 05, 06, 08 y 09: los mismos de la v1, sin cambios.
- Grilla: `grilla\onda-cine-grilla-v2.png/.jpg`.
- Editables: `editables\onda-cine-NN-...-v2.html/.pdf` y `onda-cine-grilla-v2.html` (usan las imágenes de `editables\img`, incluidas `p02_uno_macro-v2.jpg` y `p07_ola_silueta-v2.jpg`).
- Scripts: `scripts\prep-v2.py` y `gen_v3-v2.py`.

## Láminas 1920x1080 (15/12, 00:15)

Pedido: «haceme 1920 x 1080, en grande todo».
- `laminas\onda-cine-lamina-1-uno` … `lamina-4-eco-linea` (`.png` 3840x2160 y `.jpg`): 3 posts por lámina, lo más grandes posible (612x765 cada uno), sin texto, sobre crema.
- Lámina 1 = uno (01-03), 2 = pro (04-06), 3 = ola (07-09), 4 = eco + la línea (10-12). Usan los posts vigentes (con los `-v2`).
- Editables: `editables\onda-cine-lamina-N-....html/.pdf` (toman las imágenes de `editables\img`).
- En Claude Design: `v3-lamina-1-uno` … `v3-lamina-4-eco-linea`, abajo de la grilla.

## 2 piezas de 6 posts (15/12, 00:20)

Pedido: «dividime en 2 piezas imágenes las 12, 6 en una, 6 en otra».
- `piezas\onda-cine-pieza-1-uno-pro` (posts 01-06) y `onda-cine-pieza-2-ola-eco-linea` (07-12): 1920x1080, grilla 3x2, posts de 404x505, sin texto, sobre crema. `.png` 3840x2160 y `.jpg`.
- Editables: `editables\onda-cine-pieza-N-....html/.pdf`.
- En Claude Design: `v3-pieza-1-uno-pro` y `v3-pieza-2-ola-eco-linea`, abajo de las láminas.

## Mockups de Instagram del feed cine (15/12, 00:30)

Pedido: «ahora en los mockups». Son las mismas pantallas de Instagram que en la v2 (modo oscuro, íconos genéricos, sin logo de Instagram, @onda.audio), ahora con los 12 posts cine.
- `mockups\onda-cine-ig-tres-celulares` (oscuro): post 05 «pausa.», el perfil (12 publicaciones, destacadas uno/pro/ola/eco/web) y el post 11 de eco.
- `mockups\onda-cine-ig-dos-celulares` (crema): post 01 «escuchá.» y la grilla completa de los 12.
- Los dos están en 1920x1080 (`.png` 3840x2160 y `.jpg`).
- Las pantallas sueltas están en `mockups\pantallas\ig3_*.png`. Los celulares (PNG transparentes) están en `editables\img\ig-cine-*.png`.
- Editables: `editables\onda-cine-ig-*.html/.pdf`.
- Scripts: `scripts\ig_screens_cine.py` y `phones.py`.
- En Claude Design: `v3-ig-tres` y `v3-ig-dos`, abajo de todo.
- `mockups\onda-cine-ig-el-feed` (15/12, 00:45, pedido «y el del texto ahora con los mockups»):
  - Es la pieza crema con texto de la v2, con los celulares nuevos (post 01 + grilla).
  - El título sigue siendo «el feed, en la misma frecuencia.».
  - La bajada cambió a: «Doce posts para uno, pro, ola y eco. Fondo negro, producto en la sombra y palabras que no entran en el cuadro: el feed se ve como una película.».
  - Editable: `editables\onda-cine-ig-el-feed.html/.pdf`.
  - En Claude Design: `v3-ig-el-feed`.

## «el feed» v2, solo con el título (15/12)
- `mockups\onda-cine-ig-el-feed-v2.jpg` / `.png` (3840x2160): igual a la v1 pero sin el párrafo ni la línea de datos de abajo. Quedan el logo, la etiqueta «INSTAGRAM — @ONDA.AUDIO» y el título, bajado 72 px para que quede centrado.
- Editable en `editables\onda-cine-ig-el-feed-v2.html` / `.pdf`, con la imagen en `editables\img\onda-cine-ig-el-feed-celulares.png`.
- En el lienzo se actualizó el tablero `v3-ig-el-feed.dc.html`.

