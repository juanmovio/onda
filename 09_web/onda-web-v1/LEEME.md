# onda: web / sitio de marca

> **Vigente: `index-v2.html`** (sitio de marca completo, 14/12/2026). `index.html` es la v1 (solo tienda) y queda de respaldo; `index-v1.html` es la misma v1. Las dos usan la misma carpeta `a\`.

## v2: qué suma
- Vistas nuevas: **Tienda** con filtros y orden (#tienda), **Tecnología** con 6 demos interactivas (#tecnologia: cancelación de ruido, luz que respira, radiador que suena con WebAudio, batería, IP67 con agua, multipunto), **Nosotros** (#nosotros: historia, recorrido, la o que se vuelve onda, principios, proceso de diseño, tipografía y paleta, responsabilidad, créditos a Juan Manuel), **Journal** con 3 notas (#journal, #nota-origen, #nota-guia, #nota-cuidado), **Gift card** (#regalo) con tarjeta 3D que gira y se edita en vivo, packs y accesorios.
- Ficha de producto ampliada: frase, diseño, **hotspots** sobre el packshot, firma de sonido (curva ilustrativa), specs agrupadas, qué trae la caja, cuidados, compatibilidad, más preguntas.
- Inicio: manifiesto que se ilumina palabra por palabra, bento de categorías, galería horizontal fija con scroll, contadores animados, visualizador de audio en vivo en los reels, journal, feed de Instagram (posts reales de 01_identidad\feed), separador animado.
- Animaciones globales: loader con porcentaje, transición de página con forma de onda, cursor propio (punto + anillo con etiqueta), botones magnéticos, textos que suben palabra por palabra, etiquetas mono que se "decodifican", reveals con máscara, wordmark del hero y del pie que se dibujan, barra de progreso, menú que se esconde al bajar, marquesina que reacciona a la velocidad del scroll, confeti con la onda, grano de película.
- Assets nuevos en `a\`: `f\` (feed), `v\sep_rojo.mp4`, `v\sep_carbon.mp4`, `v\vibra.mp4`, `i\giftcard.webp`.

---

# v1 (referencia)


La tienda online de onda. Es un sitio de una sola página (`index.html`) con todo el CSS y el JS adentro, y las imágenes y videos en `a\`.

- **Publicada (artifact de Claude):** https://claude.ai/artifact/SyjuX8miKV9fXJYaycGb7r. Solo se puede abrir desde la cuenta de Juan Manuel. Para editarla, otro Claude usa ESTA carpeta: cambia `index.html` y la vuelve a publicar o abrir.
- **Para verla en local:** desde esta carpeta, `python -m http.server` y abrí http://localhost:8000. Con doble clic sobre `index.html` también anda casi todo, salvo algunas secuencias en ciertos navegadores.

## Qué tiene

- **Inicio:**
  - Loader con el isotipo dibujándose.
  - Hero con scroll animado: la línea se ilumina y aparecen el wordmark y la bajada.
  - Grilla de los 3 productos con tilt y favoritos.
  - 3 historias con scroll animado (uno, pro y ola) y frases que aparecen.
  - Reels con sonido al tocar.
  - Test "¿Cuál es tu onda?" sobre una onda que reacciona al mouse.
  - Beneficios, teaser de onda eco con cuenta regresiva y accesorios.
- **Producto** (`#uno`, `#pro`, `#ola`):
  - Galería con zoom, lightbox, swipe y video.
  - Colores: los no disponibles muestran "próximamente".
  - Cantidad, agregar al carrito o comprar ahora, favorito.
  - Calculador de envío por código postal.
  - Pestañas: descripción, specs, qué trae la caja y preguntas.
  - Bloques editoriales, "completá la línea" y barra fija de compra.
- **Comparar** (`#comparar`): tabla con la opción de resaltar diferencias.
- **Marca** (`#marca`):
  - Película de la línea de fondo.
  - Control interactivo: la "o" se parte y se vuelve onda.
  - Valores y paleta, que se copia al clic.
- **Próximamente** (`#proximamente`): onda eco con cuenta regresiva al 15/03/2027, formulario "avisame" y roadmap.
- **Soporte** (`#soporte`): preguntas frecuentes con filtros y formulario de contacto con validación.
- **Cuenta** (`#cuenta`):
  - Ingresar o crear cuenta (modal).
  - Pedidos con estado, favoritos, datos y cerrar sesión.
- **Carrito y compra:**
  - Drawer del carrito con barra de envío gratis.
  - Códigos de descuento: `ONDA10` (10%) y `BEHANCE` (15%).
  - Checkout en 3 pasos (contacto, envío, pago) y confirmación con número de pedido.
- **Buscador** de productos, accesorios y ayuda.

**Datos:** todo se guarda en el `localStorage` del navegador (clave `onda.v1`). Es una demo: no cobra nada ni manda emails. Los precios, las specs y el showroom son de ejemplo.

## Assets (carpeta `a\`)

| Carpeta | De dónde sale |
|---|---|
| `h\` | 59 cuadros de `Documents\onda\cy_hero` (la línea que se ilumina), compuestos sobre #131211 a 1600x900 |
| `su\`, `sp\`, `so\` | 40 cuadros (1 de cada 3) de `Documents\onda\cy_linea\uno`, `pro` y `ola` |
| `i\` | Packshots: pro2_* (renders transparentes del pro), uno_pack (mockup_uno_v3 recortado), ola_card y linea (de `cy_linea\final\0055`), r_* (cuadros de los reels), pro_penumbra (editorial_pro_v4) |
| `v\` | Reels comprimidos a 720p: uno = subilo v4, pro = pro v3, ola. `linea.mp4` = la película de la línea |

Los scripts que armaron los assets son `prep_secuencias.py` y `prep_imagenes.py`.

## Pendientes o ideas

- Renders dedicados para la web: un turntable de 360° por producto en Blender, con fondo transparente. Ojo: los packshots del ola salen del lineup, no hay foto suelta del ola v6.
- No hay reseñas de clientes porque no se inventan testimonios.
