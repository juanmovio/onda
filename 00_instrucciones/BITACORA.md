# onda: bitácora

Cada Claude que termina algo suma una entrada al final: fecha, qué hizo, archivos nuevos y pendientes.

---

## 11–12/12/2026: identidad y onda uno
- Identidad: logo, isotipo cresta y valle, wordmark, paleta, feed y animaciones de marca.
- onda uno: modelo, renders carbón y hueso, avance v2 y motion `onda-subilo.mp4`.

## 12–13/12/2026: onda pro
- Modelo del headset de v1 a v5: logo LED, costura roja, vincha más circular, copas cerradas y aro LED.
- Motions: v1 de 20 s (compositor en Python), AE v1, v2 (14 s, suspenso) y **v3 final de 11,6 s sin la toma del LED**.

## 13/12/2026: onda ola (parlante)
- Modelo de v1 a v5 basado en el JBL Charge 6:
  - Cuerpo barril y malla con desplazamiento real (X cruzadas con un hueco hondo en cada celda).
  - Puntas esculpidas, radiador con nervaduras e isotipo.
  - Isotipo chico al frente y sin manija.
- Motion con el mismo lenguaje que el pro v3. Los radiadores bombean al ritmo del audio.

## 13/12/2026 (otra sesión): línea, Behance y audio
- `onda-parlante-v6`, motion `onda-linea`, portada y loop del Behance, editorial pro, mockup uno y separadores.
- Se cambiaron los audios del pro v3 y del ola por música de suspenso de Pixabay (`D:\Downloads\onda_musica`).

## 14/12/2026: orden + audio de subilo
- Se creó `D:\Desktop\Claude` como segundo cerebro, con `onda\` ordenado por piezas. Son **copias**: el original sigue en `Documents\onda`.
- `onda-subilo-v2.mp4`: música de Pixabay 620558 y 6 efectos de Pixabay en `07_audio\efectos`.
- Se exportaron a `08_scripts\blender\textos` los scripts de Python guardados dentro de cada .blend.
- Pendiente: que Juan Manuel apruebe el audio de subilo.


## 2026-12-14 — subilo v3 (audio por letra)
- Nuevo: 02_uno/motion/onda-subilo-v3.mp4 (v1 y v2 intactos).
- Sonido por cada aparición de texto: teclas en "escuchá.", taps que suben en cada "más.", golpe en "fuerte.", kick grave por letra de "graves", ticks agudos por letra de "agudos", pops suaves en las letras del logo "onda", un tap por cada palabra del drop, pop + sub en el wordmark final, tipeo en el tagline.
- "silencio.": música y efectos en silencio total de 8.0 a 10.0 s; vuelve con el punto rojo.
- Volumen bajado: -18.7 LUFS (v2 tenía -15.2).
- 14 SFX nuevos de Pixabay en 07_audio/efectos/sfx_letra_*.mp3. Pista en 07_audio/pistas_motion/subilo_v3_track.wav. Script de mezcla: 08_scripts/nube/subilo_v3_mix.py (tiempos exactos de cada letra adentro).


## 2026-12-14 — subilo v4
- 02_uno/motion/onda-subilo-v4.mp4: igual a v3 pero SIN sonido cuando aparece el wordmark «onda» del final (~16.9 s). El usuario aprobó todo lo demás de v3. Script: 08_scripts/nube/subilo_v4_mix.py.


## 2026-12-14 — tríptico de reels para Behance
- Behance NO permite videos lado a lado (cada video ocupa una fila; el código de incrustar con varios iframes da "código no válido", probado).
- Solución: 06_behance/onda-linea-reels.mp4, 2560x1440, fondo carbón, uno + pro + ola en columnas con etiquetas en IBM Plex Mono. Pro y ola quedan congelados en su placa final (11.24 s) hasta 19 s. Audio = el de subilo v4. Para subir a YouTube/Vimeo e incrustar en Behance.


## 2026-12-14 — carrusel 4K para Behance
- 06_behance/onda-carrusel-4k.mp4 (3840x2160, 46 s, crf 14). Carrusel: un reel grande al centro a 1080x1920 nativo (sin perder calidad), los otros dos chicos y oscurecidos atrás. Orden uno -> pro -> ola; al terminar uno, rota (izq->centro, centro->der, der->izq). Cada reel con su propio audio en secuencia (pro -4.6 dB, ola -3.6 dB), -17.2 LUFS.
- Pedido del usuario: que cada reel tenga su protagonismo y se vea lo más grande posible; reemplaza al tríptico onda-linea-reels.mp4. Script: 08_scripts/nube/carrusel_4k.py.


## 2026-12-14 17:50 — traspaso
- ESTADO.md reescrito entero con versiones vigentes, lo hecho hoy y el próximo paso (anterior en ESTADO_anterior_2026-12-14.md). onda\LEEME.md con sección Behance. PROMPT_PARA_OTRO_CLAUDE.md actualizado. Juan Manuel va a seguir con otro Claude esta semana.


## 2026-12-14 — chat de línea / Behance / editoriales (se suma al segundo cerebro)
Este chat hizo el 13–14/12: fix del logo del parlante (v6), música nueva de pro v3 y ola, `onda-linea.mp4` (final revisado: productos de cerca + blackout + logo grande), portada y loop de Behance v2, separadores (1920x200 y 1920x100) y las dos **piezas editoriales en Claude Design**.
- **Editoriales (Claude Design, editables):** https://claude.ai/artifact/VPswuvLqJuWsgrmgszg7fd
  - `Main.dc.html` 1920x1080: editorial crema de onda uno (render `mockup_uno_v3_0001.png`).
  - `Editorial-pro.dc.html` 1920x1200: editorial oscuro de onda pro. Degradé corto arriba (crema #F4EDE4 igual al final de la pieza de arriba → carbón a 128 px), logo en hueso, «el mundo, en» (Urbanist 850, rojo) sobre «pausa.» gigante (540 px, light 200), auris `editorial_pro_v4_0001.png` lo más grandes posible sin cortarse, párrafo + specs mono a la derecha.
  - Juan Manuel también edita a mano en el lienzo: **siempre releer el archivo antes de tocarlo**.
  - Copia de respaldo del HTML: `06_behance\editorial_html\` (las imágenes viven en el artifact, `/_blob/...`).
- Render del editorial pro: `05_linea\modelos\onda-editorial-pro-v1.blend`, escena `pro_ed`. Colección `onda_pro` linkeada real (no instancia: con instancia se rompe el logo LED, que usa coordenadas de objeto), raíz rotada −28°. Luz baja de un lado (PE_rojo, PE_clave, PE_tira_i/d), cámara PE_cam 75 mm f/5.6. LED: placa barrido 0.98 ganancia 0.42, aro emisión 6. 2400x2400, 256 samples.
- Scripts de nube nuevos: `08_scripts\nube\portada\onda_cover.py` (portada/GIF de Behance), `separador.py` y `separador100.py`.
- Pendiente de este chat: nada abierto. (El video de onda uno que faltaba ya lo resolvió el otro chat: subilo v4.)


## 2026-12-14 18:00 — editoriales exportadas para compartir
- Pedido de Juan Manuel: como Claude Design no se comparte entre chats, las piezas editoriales tienen que quedar acá en un formato que cualquier Claude (y él) pueda editar.
- Nueva carpeta: `06_behance\editoriales\` con HTML editable y autónomo (imágenes en img\, fuentes en fonts\), PDF vectorial (se edita en Illustrator) y PNG en 2x de onda uno y onda pro. Instrucciones en su LEEME.md.
- Regla nueva (también en el LEEME general): **toda pieza hecha en Claude Design se exporta acá en HTML + PDF + PNG cada vez que cambia.**


## 2026-12-14 19:10 — web / tienda onda v1
- Nueva carpeta `09_web\onda-web-v1\` (ver su LEEME.md): tienda completa en un index.html + assets. Publicada como artifact: https://claude.ai/artifact/SyjuX8miKV9fXJYaycGb7r
- Hero y 3 historias con scroll animado hechas con los cuadros de `cy_hero` y `cy_linea` (renders ya hechos, sin renderizar nada nuevo: la PC tenía RDR2 abierto y no se abrió Blender).
- Carrito, checkout de 3 pasos, login, favoritos, buscador, comparador, test, próximamente (onda eco, 15/03/2027), soporte con FAQ y contacto. Todo demo con localStorage.
- Precios de ejemplo: uno $189.990 (antes $219.990), pro $329.990, ola $279.990. Códigos ONDA10 y BEHANCE.
- Pendiente: feedback de Juan Manuel; posibles renders turntable 360° para la web.


## 2026-12-14 19:50 — web v2: sitio de marca completo
- Pedido: muchas más animaciones y que sea la página de la MARCA onda (no solo 3 productos), con info de marca, de cada producto, quiénes somos y specs, "todo eso que sobra pero que suma".
- `09_web\onda-web-v1\index-v2.html` (vigente; mismo `a\` que la v1, se sumaron assets). Publicado en el MISMO artifact: https://claude.ai/artifact/SyjuX8miKV9fXJYaycGb7r (versión "v2 · sitio de marca completo").
- Detalle de lo que suma en `09_web\onda-web-v1\LEEME.md`. Historia de marca, prensa y datos son ficción de portfolio (aclarado en el pie). Créditos reales: diseño de Juan Manuel Movio con link a su Behance.
- Pendiente: feedback de Juan Manuel; renders turntable 360° para la web.


## 2026-12-14 20:15 — web lista para celular + pieza para Behance
- Ajustes de celular (la página se "ensanchaba" en el celu por el menú grande escondido; filtros y botones en una fila con scroll). Vigente: `09_web\onda-web-v1\index-v2b.html` (= index-v2 + ajustes de celular). Publicado en el artifact (versión "v2.1").
- Pieza para cerrar el Behance: `06_behance\onda-web-showcase.mp4` (1920x1080, 35 s: la web en un navegador + un celular, grabada scrolleando) y `onda-web-showcase.jpg` (cuadro fijo).
- Link público: Juan Manuel eligió **GitHub Pages** (cuenta GitHub `juanmovio`). Pendiente: que cree el repo vacío `onda` y active Pages; después subir `index-v2b.html` como `index.html` + carpeta `a\` → https://juanmovio.github.io/onda/


## 2026-12-14 20:35 — web subida a GitHub
- Repo: https://github.com/moviojuanmanuel/onda (cuenta **moviojuanmanuel**; la app de Claude se instaló ahí solo para este repo). Rama `main`: index.html (= index-v2b) + a\ + README + .nojekyll.
- Link público: **https://moviojuanmanuel.github.io/onda/** (falta que Juan Manuel active Settings → Pages → Branch main → Save, si no lo hizo).
- Para actualizar la web: cambiar el index.html del repo y hacer push (un cambio = un commit).


## 2026-12-14 22:35 — editorial de la web (monitor + celular)
- Pedido: pieza editorial para la página, con un mockup de PC y celular que muestren la web.
- Nueva artboard `Editorial-web.dc.html` (1920x1080, crema como la de onda uno) en el mismo lienzo de Claude Design: https://claude.ai/artifact/VPswuvLqJuWsgrmgszg7fd
- Texto: «la onda, en cada **pantalla.**» + bajada sobre la tienda + link moviojuanmanuel.github.io/onda. Logo arriba a la izquierda, onda del isotipo de fondo detrás de los dispositivos.
- Mockup dibujado con cairo (sin modelos 3D): monitor de bisel fino con pie de aluminio + celular genérico con barra de estado, sombras suaves y reflejo de vidrio. Pantallas: capturas reales de la web (tienda en el monitor a 2880x1800, onda pro en el celu a 1170x2532).
- Exportado editable en `06_behance\editoriales\onda-web-editorial.html/.pdf/.png` + `img\onda-web-mockup.png`. Script y capturas en `09_web\editorial\`.
- Pendiente: feedback de Juan Manuel.


## 2026-12-14 22:45 — editorial de la web, versión oscura
- Pedido: «con fondo oscuro». Nueva artboard `Editorial-web-oscuro.dc.html` al lado de la crema (x 2000) en el mismo lienzo de Claude Design.
- Fondo carbón con luz cálida radial detrás de los dispositivos; textos en hueso, rojo en «pantalla.». Mockup re-renderizado: sombras negras, filo de luz en monitor y celular, pie grafito.
- Exportado en `06_behance\editoriales\onda-web-editorial-oscuro.html/.pdf/.png` + `img\onda-web-mockup-oscuro.png`. Script nuevo `09_web\editorial\mockup-v2.py` (acepta 4º argumento `oscuro`).


## 2026-12-14 23:05 — Instagram v2: 6 posts + mockups en celulares
- Pedido: «unas 6» publicaciones para Instagram y mockups de cómo se ven en Instagram en un celular. Juan Manuel eligió el tema «línea de productos» (no la web).
- 6 posts 1080x1350 con el mismo sistema que el feed de uno: pro (penumbra), datos pro (hueso, 50 mm), logo de luz, ola (radiador rojo), datos ola (rojo, IP67), la línea. Textos en `01_identidad\instagram-v2\LEEME.md`.
- Mockups: pantallas de Instagram en modo oscuro hechas en HTML (íconos genéricos, sin logo de Instagram, cuenta @onda.audio), metidas en celulares dibujados con cairo. Dos composiciones 1920x1080: tres celulares (oscuro) y «el feed, en la misma frecuencia.» (crema, con la grilla completa de 15 posts).
- Todo en Claude Design (fila de abajo del lienzo) y exportado a `01_identidad\instagram-v2\` (jpg para subir, png, html, pdf, scripts).


## 2026-12-14 23:30 — Instagram v2: un mockup por post
- Pedido: «uno con cada uno de las publis». 6 piezas 1920x1080 (`01_identidad\instagram-v2\mockups\onda-ig-post-10..15.png`): un celular centrado con ese post abierto en Instagram (pie de foto propio, los likes son inventados). Fondo del color del post: carbón, crema (11) o rojo (14, logo con el valle en carbón).
- En Claude Design: `ig-post-10` … `ig-post-15`, dos filas debajo de los mockups generales. Editables en `editables\onda-ig-post-NN.html/.pdf`.
- Cambio menor: en las pantallas de post, debajo de cada post ahora se ve el post anterior (el orden real del perfil).


## 2026-12-14 23:40 — editorial con los 6 posts planos
- Pedido: «poneme todas las publicaciones sin el mockup en una pieza editorial, así se ven todas». (Se entendió que no quería otro celular por post: esta pieza es la que va.)
- `01_identidad\instagram-v2\editorial\onda-ig-los-6-posts.png`: 1920x1200 crema, texto a la izquierda («la línea, en el feed.») y los posts 10 a 15 en grilla 3x2 en orden de publicación (oscuro, hueso, oscuro / oscuro, rojo, oscuro).
- En Claude Design: `ig-los-6-posts`, debajo de los celulares por post. Editable en `editables\onda-ig-los-6-posts.html/.pdf`.
- Los mockups de un celular por post quedan como alternativa (no se borraron).


## 2026-12-14 23:45 — grillas solo con los posts
- Pedido: «solo las publis, sin texto ni nada, todas». La editorial con texto (`onda-ig-los-6-posts`) no era lo que quería.
- `01_identidad\instagram-v2\editorial\onda-ig-grilla-6-posts.png` (los 6 nuevos, 3x2, 1920x1200) y `onda-ig-grilla-15-posts.png` (los 15, 5x3, 1920x1460). Fondo crema, sin texto ni logo, sombra suave.
- Se hicieron las dos porque «todas» puede ser los 6 nuevos o el feed entero. Falta que Juan Manuel elija.
- En Claude Design: el artboard `ig-los-6-posts` se reescribió sin texto y se sumó `ig-los-15-posts` al lado.


## 2026-12-15 00:05 — Instagram v3: feed cinematográfico
- Juan Manuel preguntó si había productos sin usar. Faltaban:
  - onda eco;
  - los accesorios;
  - uno v3: el feed viejo usa el modelo anterior de uno, con estuche redondo.
- Pidió «cambiarlos y hacer las publis de otra manera, con estética más cinematográfica, cosas más grandes, generando intriga, más disruptivo».
- Nuevo feed de 12 posts en `01_identidad\instagram-v3\` (detalle en su LEEME):
  - uno v3 ×3, pro ×2, dongle ×1, ola ×3, eco ×2 (intriga, sin producto), la línea ×1.
  - Recursos: palabra gigante cortada, subtítulo de película, franjas de cine, claqueta «ESC. NN», grano.
- Imágenes: cuadros de los motions aprobados + renders existentes, solo recortados y gradados (no se tocaron modelos ni materiales).
- Grilla sin texto: `grilla\onda-cine-grilla.png` (3 x 4, una fila por producto).
- Claude Design: `v3-01-uno` … `v3-12-linea` + `v3-grilla`, abajo de todo en el lienzo.


## 2026-12-15 00:10 — Instagram v3, versión 2
- Juan Manuel marcó como «bugueados» los posts con franjas de cine (02 y 07) y el subtítulo chico del 04, y pidió «que la tipografía esté grande también».
- Las franjas se sacaron (imagen a pantalla completa).
- Todos los subtítulos pasaron a tipografía grande, de 96 a 120 px: 02, 04, 07, 10, 11 y 12.
- Se agregó una sombra suave donde el texto cae sobre la imagen, y en el 07 se apagó un brillo suelto del piso.
- Archivos nuevos con sufijo `-v2` en `01_identidad\instagram-v3\` (los de la v1 quedan). Claude Design ya está actualizado.


## 2026-12-15 00:15 — láminas 1920x1080 del feed cine
- Pedido: «haceme 1920 x 1080, en grande todo».
- Se hicieron 4 láminas de 1920x1080 con 3 posts grandes cada una (una por fila de la grilla), sin texto, sobre crema.
- Están en `01_identidad\instagram-v3\laminas\`.
- Opción no hecha (ofrecida): versiones horizontales 16:9 de cada post.


## 2026-12-15 00:20 — feed cine en 2 piezas de 6
- Pedido: «dividime en 2 piezas imágenes las 12, 6 en una, 6 en otra».
- Se hicieron 2 piezas de 1920x1080, en grilla 3x2:
  - posts 01-06 (uno + pro);
  - posts 07-12 (ola + eco + la línea).
- Están en `01_identidad\instagram-v3\piezas\`. También en Claude Design.


## 2026-12-15 00:30 — mockups de Instagram del feed cine
- Pedido: «ahora en los mockups».
- Se rehicieron las pantallas de Instagram con los 12 posts cine: perfil, grilla completa y posts 01, 05 y 11 abiertos.
- Dos piezas de 1920x1080 en `01_identidad\instagram-v3\mockups\`:
  - tres celulares, oscuro;
  - dos celulares, crema.
- También en Claude Design.
- No se hicieron mockups de un celular por post (se ofrecieron).


## 2026-12-15 00:45 — mockup con texto del feed cine
- Pedido: «y el del texto ahora con los mockups».
- Se rehízo la pieza crema con texto («el feed, en la misma frecuencia.») con los celulares del feed cine y una bajada nueva.
- Está en `01_identidad\instagram-v3\mockups\onda-cine-ig-el-feed.png/.jpg` y en Claude Design (`v3-ig-el-feed`).


## 2026-12-15 16:20 — editorial de onda ola
- Pedido: «falta una pieza editorial más, con el parlante» (Juan Manuel mostró la de uno y la de pro juntas).
- Nueva `Editorial-ola.dc.html` en Claude Design (al lado de la de pro, x 2000 y 1200): 1920x1200, fondo carbón que sigue a la de pro.
  - Composición espejada: render `ola_v4/heroe.png` grande a la derecha, con los bordes fundidos.
  - A la izquierda va «la ciudad, a» en rojo (850, 104 px) + «pulso.» en Urbanist 200 a 400 px.
  - Abajo, la bajada y los datos en mono (40 W · 24 H · IP67, doble radiador, Bluetooth 5.4, power bank USB-C, de la ficha de la web).
  - El rótulo vertical va a la derecha.
- Exportada en `06_behance\editoriales\onda-ola-editorial.html/.pdf/.png/.jpg` + `img\ola_v4_heroe_fundido.png`.
- Pendiente aparte: el link de la web. moviojuanmanuel.github.io/onda funciona (verificado 15/12 15:55). Juan Manuel quiere subirla a Cloudflare Pages con un nombre tipo «onda».
  - Se le pasó `onda-web.zip` (index.html + carpeta a) para subirlo él (Workers & Pages → Pages → Upload assets).
  - Falta que pase el link nuevo.


## 2026-12-15 16:30 — render nuevo de ola para la editorial (v2)
- Pedido: «sacá un nuevo render capaz, sin manija, mucho más grande, poca iluminación, que no se vea todo».
- Blender 5.2: se abrió `onda-editorial-pro-v1.blend` y se guardó una copia nueva, `C:\Users\pc\Documents\onda\onda-editorial-ola-v1.blend`.
  - Se armó la escena nueva `ola_ed`: colección `ola` linkeada real (en este archivo el parlante ya no tiene manija, solo los ojales), el piso `ola_fondo` y el mundo negro.
  - Cámara `olaed_cam` de 85 mm, f/4, en (-0.40, -0.58, 0.095), mirando al origen.
  - Tres luces:
    - `olaed_rim`: tira arriba-atrás, 10 W.
    - `olaed_rojo`: contraluz rojo atrás del extremo izquierdo, 3 W.
    - `olaed_clave`: disco muy tenue, 1,6 W.
  - AgX Medium High Contrast. 2400x1500, 160 samples, OptiX, con denoise. Materiales sin tocar.
- Render: `04_ola\renders\ola_ed_v1\ola_editorial_v1.png` (más 4 pruebas chicas).
- La editorial se reacomodó: el parlante gigante abajo, cortado, con el título arriba a la izquierda y la bajada arriba a la derecha (se cambió «una manija» por «24 horas de batería»).
- Exportada como `06_behance\editoriales\onda-ola-editorial-v2.*`. La v1 queda.


## 2026-12-15 16:35 — editorial ola v3: degradé arriba
- Pedido: hacer arriba un degradé como el de la editorial de pro (crema → gris), pero ahora del gris al negro de esta pieza.
- En el lienzo, Juan Manuel había sacado a mano el logo de arriba de la editorial de ola. Se respetó: se trabajó sobre la versión del lienzo.
- Fondo nuevo: carbón #1C1B19 firme hasta los 40 px, y desde ahí baja a negro #000 a los 128 px, con la misma curva que la de pro.
- Exportada como `06_behance\editoriales\onda-ola-editorial-v3.*` (usa el mismo `img\ola_editorial_render_v1.png`). La v1 y la v2 quedan.


## 2026-12-15 16:40 — separador negro
- Pedido: «haceme un separador en negro, con el color negro», de 1920x100.
- Hecho: franja negra pura #000000, sin nada encima. En el lienzo es el tablero `Separador-negro.dc.html`, en x 2000 / y 0.
- Exportado a `06_behance\editoriales\onda-separador-negro.*` (html, png 1x y @2x, jpg, pdf).


## 2026-12-15 16:45 — separador negro, animado
- Pedido: que el separador negro sea como los de antes, el GIF con la animación.
- Se usó `08_scripts\nube\portada\separador100.py` sin cambiar nada, con una paleta nueva, «negro»:
  - fondo #000000
  - cresta hueso, valle rojo y palabra hueso
  - olas laterales #363431
- Copia del script en `08_scripts\nube\portada\separador100_negro.py`. El original no se tocó.
- Salida: `01_identidad\separadores\1920x100\onda-separador-negro.gif` (4 s, 25 fps, loop, 100 cuadros, 64 colores).
- En el lienzo, el tablero `Separador-negro.dc.html` ahora muestra el GIF. La franja quieta de `06_behance\editoriales\onda-separador-negro.*` queda como alternativa.


## 2026-12-15 16:50 — portada de Behance v2
- Pedido: portada del proyecto con el logo «onda» y el isotipo bien grandes, y los productos atrás con poca luz, que den intriga. Sin texto.
- Blender: de `onda-editorial-ola-v1.blend` se guardó una copia nueva, `C:\Users\pc\Documents\onda\onda-portada-v1.blend`. Se armó la escena `portada`:
  - Linkea las colecciones `linea_productos` (L_ola, L_pro, L_uno) y `linea_set`, sin tocar materiales.
  - Mundo negro.
  - Cámara `portada_cam`: 50 mm, f/2.8, en (0, -0.98, 0.20), mirando a (0, 0, 0.17).
  - Luces: `port_rim_i` y `port_rim_d`, tiras atrás a los costados, 18 W cada una; `port_rojo`, contraluz rojo bajo atrás, 4.5 W; `port_cenit`, 1.5 W.
  - AgX Medium High Contrast, 192 samples, 150 % (2424x1896).
- Render: `06_behance\portada_v2\portada_render_v1.png` (más las pruebas 01 y 02).
- Composición en la nube (`portada_v2_comp.py`, usa `onda_cover.py`):
  - Lockup horizontal de 1300 px (isotipo 92 / separación 26 / palabra 150, como en el SVG), centrado y con el eje a 47 % de la altura.
  - Cruza por delante de pro. Ola y uno quedan cortados abajo, a los costados.
  - Grano suave.
- Salida: `06_behance\onda-portada-behance-v2.jpg` / `.png`, 1616x1264. La v1 queda.


## 2026-12-15 17:15 — portada de Behance v3
- Pedido: re-renderizar. «onda» limpio en el medio, sin nada atrás que estorbe. Todo más grande y flotando, y que algún objeto se superponga un poquito sobre el logo.
- En `onda-portada-v1.blend` se armó la escena nueva `portada_v2`. La escena `portada` (v2) y la escena `linea` no se tocaron.
  - Instancias propias de las colecciones `onda_pro`, `ola` y `onda_realista`, sin piso y sin tocar materiales:
    - P2_pro en (0.004, -0.20, 0.152), rotación (4, 0, -8)
    - P2_ola en (-0.176, -0.30, -0.158), rotación (10, -12, 24)
    - P2_uno en (0.152, -0.45, -0.182), rotación (6, 4, -24)
  - Cámara `portada2_cam`: 50 mm, frontal, en (0, -1.137, 0), f/5.6.
  - Luces (sin visibilidad de cámara): `p2_rim_i` y `p2_rim_d`, 16 W; `p2_rojo`, abajo atrás, 5 W; `p2_cenit`, 1.5 W; `p2_bajo`, 1.2 W.
  - Pruebas: prueba_v2_01 a 04.
- Render final al 150 % más una pasada solo de pro con fondo transparente, usada de máscara para que el micrófono y la almohadilla queden delante del logo.
- Salida: `06_behance\onda-portada-behance-v3.*`. La v1 y la v2 quedan.


## 2026-12-15 17:25 — portada de Behance v4
- Pedidos, en el orden en que llegaron:
  - el auricular mucho más grande, arriba, todo más grande y menos luz;
  - separar el auricular del logo;
  - más inclinado, más flotando, poses más disruptivas, menos luz, que dé intriga de qué es.
- Escena `portada_v2` (en `onda-portada-v1.blend`), solo poses de las instancias, sin tocar materiales:
  - P2_pro en (0.02, -0.353, 0.21), rotación (22, -28, 34)
  - P2_ola en (-0.13, -0.468, -0.185), rotación (38, -34, 52)
  - P2_uno en (0.14, -0.505, -0.17), rotación (-32, 28, -48)
- Luces bajadas:
  - rims: 5 W cada uno
  - cenit: 0.15 W
  - bajo: apagado
  - rojo: 3 W
- Logo con el eje a 57 %, sin superposición.
- Pruebas: prueba_v3_01 a 03 y prueba_v4_01 a 02.
- Salida: `06_behance\onda-portada-behance-v4.*`. La v1, la v2 y la v3 quedan.


## 2026-12-15 17:35 — portada de Behance v5
- Pedido: «onda» más centrado, que el parlante se vea (casi no se veía) y el auricular más cerca de la cámara, más grande.
- Escena `portada_v2`:
  - P2_pro en (0.001, -0.505, 0.161), rotación (-48, 18, 28), inclinado hacia cámara.
  - P2_ola en (-0.156, -0.40, -0.157), rotación (24, -20, 30).
  - Luz nueva `p2_ola_luz`: área de 0.35x0.08, 2.5 W, rasante desde la izquierda, invisible para la cámara.
  - Foco a 0.66 m.
- Las posiciones se calcularon proyectando los vértices a cámara, para que pro termine al 34.5 % desde arriba y la ola al 67 %, sin tocar el logo (eje al 50 %).
- Pruebas: prueba_v5_01 y 02.
- Salida: `06_behance\onda-portada-behance-v5.*`. Las versiones anteriores quedan.


## 2026-12-15 17:40 — portada v6: textura
- Pedido: «me gusta, ponele una textura a la imagen, muy plano si no».
- Se partió del render limpio de la v5 (`portada_v5_render.png`) para no sumar el grano anterior. Sobre eso se aplicó:
  - tinta irregular en el logo;
  - viñeteo;
  - trama fBm de ±3;
  - grano: fino con sigma 0.6 más uno grueso a media resolución, amplitud de 5.5 en los negros hasta unos 17 en los medios tonos;
  - 160 puntos de polvo y 7 pelusas.
- Salida: `06_behance\onda-portada-behance-v6.*`. La v5 sin textura queda.


## 2026-12-15 17:45 — editorial de identidad de marca
- Pedido: una pieza editorial más con la identidad: qué tipografías y qué colores usamos.
- Datos tomados de `handoff-13-12-2026.md` y de los SVG de `01_identidad\logo`:
  - Isotipo «cresta y valle»: radio 46, trazo 8.
  - Wordmark monolínea, con las letras a ±11 de la base.
  - Colores: hueso #EEEBE4, carbón #1C1B19, rojo señal #B3322A, nácar #D6D1C7, sombra #4A4743, y crema #F4EDE4 de las piezas claras.
  - Tipografías: Urbanist (light y bold 850) e IBM Plex Mono.
- Pieza de 1920x1200 sobre carbón, con el mismo sistema que las editoriales de pro y ola: título «sonido que se / ve.» y secciones 00 Logo, 01 Color y 02 Tipografía.
- Publicada en Claude Design (tablero `Editorial-identidad.dc.html`).
- Exportada a `06_behance\editoriales\onda-identidad-editorial.*`. El generador quedó en `08_scripts\nube\identidad_gen.py`.


## 2026-12-15 17:50 — identidad v2, fondo negro
- Pedido: la editorial de identidad con el fondo en negro.
- Se cambió el fondo de #1C1B19 a #000000. Ahora la muestra de carbón se distingue del fondo.
- Se actualizó el tablero `Editorial-identidad.dc.html` en Claude Design.
- Exportada a `06_behance\editoriales\onda-identidad-editorial-v2.*`. La v1 queda. Generador: `08_scripts\nube\identidad_gen_v2.py`.


## 2026-12-15 17:55 — «el feed» v2, solo título
- Pedido: en la pieza «el feed, en la misma frecuencia.» sacar el texto de abajo y dejar solo el título.
- Se sacaron el párrafo («Doce posts para…») y la línea mono de datos. El bloque de la etiqueta y el título bajó 72 px para quedar centrado.
- Se actualizó el tablero `v3-ig-el-feed.dc.html` en Claude Design, partiendo de la versión del lienzo.
- Exportado a `01_identidad\instagram-v3\mockups\onda-cine-ig-el-feed-v2.*` y a `editables\`. La v1 queda.

