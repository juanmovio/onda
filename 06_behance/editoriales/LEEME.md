# Editoriales de onda: versión editable fuera de Claude Design

Las piezas editoriales se diseñan en Claude Design (un artifact de claude.ai), y ese lienzo **no se puede compartir entre chats**. Por eso cada pieza se exporta acá en tres formatos:

| Archivo | Para qué |
|---|---|
| `onda-uno-editorial.html` / `onda-pro-editorial.html` / `onda-web-editorial.html` / `onda-web-editorial-oscuro.html` / `onda-ola-editorial.html` / `onda-ola-editorial-v2.html` / **`onda-ola-editorial-v3.html` (vigente)** | **El editable.** HTML + CSS con posiciones absolutas en px. Abrilo en Chrome. Cualquier Claude lo puede editar (mover, cambiar textos o tamaños) y volver a exportar. Funciona sin internet: las imágenes están en `img\` y las tipografías en `fonts\`. |
| `.pdf` | Vectorial: el texto y los logos quedan editables en Illustrator y el render va embebido. Sirve para retocar a mano. |
| `.png` | Imagen final al doble de tamaño (3840 de ancho) para subir a Behance. |

- **onda uno:** 1920x1080, fondo crema. Render: `img\mockup_uno_v3_0001.png`.
- **onda web:** 1920x1080, fondo crema. Mockup de monitor + celular con la web real (tienda en el monitor, ficha de onda pro en el celular): `img\onda-web-mockup.png`, PNG transparente 3840x2160. Para cambiar las pantallas: capturas nuevas con `09_web\editorial\capturas_web.py` y volver a correr `09_web\editorial\mockup.py <captura_compu> <captura_celu> <salida>`.
- **onda web oscuro:** igual a la anterior pero sobre carbón (#1C1B19) con una luz cálida detrás de los dispositivos; el monitor y el celular tienen un filo de luz y el pie es grafito. Mockup: `img\onda-web-mockup-oscuro.png` (`09_web\editorial\mockup-v2.py ... oscuro`).
- **onda pro:** 1920x1200, fondo oscuro con degradé corto arriba. Render: `img\editorial_pro_v4_0001.png`. La primera franja de esta pieza usa el mismo crema (#F4EDE4) con el que termina la de onda uno, así que en Behance tienen que ir una debajo de la otra.
- **onda ola v3 (vigente):** igual a la v2, pero sin el logo de arriba (Juan Manuel lo sacó a mano en el lienzo) y con un degradé arriba de carbón #1C1B19 a negro en los primeros 128 px. Es la misma curva con la que cierra la editorial de pro (crema → carbón), así empalman una abajo de la otra.
- **onda ola v2:** 1920x1200, render nuevo sin manija, gigante y en penumbra. Va el parlante abajo, cortado por el borde, con contraluz rojo en el extremo. Arriba a la izquierda «la ciudad, a **pulso.**» y arriba a la derecha la bajada y los datos. Fondo #1C1B19 → negro puro (el render tiene fondo negro). Render: `img\ola_editorial_render_v1.png` (2400x1500) de `C:\Users\pc\Documents\onda\onda-editorial-ola-v1.blend`, escena `ola_ed`; copia en `04_ola\renders\ola_ed_v1\`.
- **onda ola (v1, reemplazada):** 1920x1200, fondo carbón (empieza en #1C1B19, el color con el que termina la de pro, y baja a #0B0A09), así que va debajo de la de pro. Composición espejada de la de pro: el parlante grande a la derecha y, a la izquierda, «la ciudad, a» en rojo + «pulso.» gigante. Render: `img\ola_v4_heroe_fundido.png` = `04_ola\renders\ola_v4\heroe.png` con los bordes fundidos al fondo (el modelo no se tocó).

## Cómo editar y re-exportar (para cualquier Claude)

1. Copiá la carpeta a una versión nueva (`editoriales-v2`) y no pises esta.
2. Editá el HTML.
3. Exportá con Chrome headless o Playwright. En el viewport, usá el tamaño de la pieza y device_scale_factor 2.
   - PNG: screenshot del área de la pieza.
   - PDF: `page.pdf(width='1920px', height='<alto>px', print_background=True)`.
4. Actualizá `00_instrucciones\ESTADO.md` y `BITACORA.md`.

El original en Claude Design: https://claude.ai/artifact/VPswuvLqJuWsgrmgszg7fd (solo se puede abrir desde la cuenta de Juan Manuel).

## Separador negro (15/12)
- **El que va es el animado:** `01_identidad\separadores\1920x100\onda-separador-negro.gif` (mismo estilo que los de carbón, hueso, rojo, crema y nácar). En el lienzo, el tablero `Separador-negro.dc.html` ya muestra el GIF.
- Versión quieta, solo negro: `onda-separador-negro.html` / `.png` (1920x100) / `@2x.png` (3840x200) / `.jpg` / `.pdf`: una franja negra pura #000000, sin nada encima. Es para Behance, entre piezas oscuras (el mismo negro con el que termina la editorial de ola). En el lienzo es el tablero `Separador-negro.dc.html`.

## Identidad de marca (15/12)
- **Vigente: `onda-identidad-editorial-v2.*`**, igual a la v1 pero con fondo negro puro #000000. Así combina con la editorial de ola y el separador negro.
- `onda-identidad-editorial.html` / `.pdf` / `.png` (3840x2400) / `.jpg`: v1, 1920x1200 sobre carbón.
  - Título: «sonido que se» en rojo bold y «ve.» en light gigante.
  - **00 Logo:** lockup isotipo + wordmark, con una bajada y los datos (radio 46, trazo 8; letras ±11).
  - **01 Color:** seis muestras con hex, RGB y rol:
    - hueso y carbón, principales
    - rojo señal, acento
    - nácar y sombra, apoyo
    - crema, fondos claros
  - **02 Tipografía:**
    - Urbanist: light 200–250 para títulos, bold 850 para nombres y acentos en rojo.
    - IBM Plex Mono: regular 400 para datos y etiquetas.
- En el lienzo es el tablero `Editorial-identidad.dc.html` (x 4000, y 1200). Lo genera `08_scripts\nube\identidad_gen.py`.

