# onda · Instagram v2: 6 posts nuevos (pro, ola, la línea) + mockups

Segunda tanda del feed. La primera (9 posts de onda uno + 2 stories) está en `01_identidad\feed\` y no se tocó.
Mismo sistema que la primera: 1080x1350 (4:5), wordmark arriba a la izquierda, etiqueta en IBM Plex Mono arriba a la derecha y una frase corta en Urbanist 300 abajo.

## Los posts (orden de publicación)

| # | Archivo | Qué es |
|---|---|---|
| 10 | `onda-post-10-pro` | onda pro en penumbra: «el mundo, en pausa.» |
| 11 | `onda-post-11-pro-datos` | fondo hueso: «50 mm», drivers; batería 60 h, latencia <20 ms, 318 g |
| 12 | `onda-post-12-pro-luz` | detalle del logo LED: «una luz que respira.» |
| 13 | `onda-post-13-ola` | onda ola con el radiador rojo: «a pulso.» |
| 14 | `onda-post-14-ola-datos` | fondo rojo: «IP67 — agua, arena, lo que venga.»; 40 W, 24 h, 30 min a 1 m |
| 15 | `onda-post-15-linea` | los tres juntos: «tres formas de escuchar.» |

En la grilla del perfil (lo más nuevo arriba) quedan así: fila 1 = 15 · 14 · 13 (oscuro, rojo, oscuro), fila 2 = 12 · 11 · 10 (oscuro, hueso, oscuro), y debajo los 9 de onda uno.
Los datos salen de las fichas de la web (`09_web\onda-web-v1\index-v2b.html`). La foto de cada post es un render que ya existía (los de la web), sin renders nuevos.

## Carpetas

- **`editorial\onda-ig-grilla-6-posts.png`** (vigente): los 6 posts nuevos solos, **sin texto**, grilla 3x2 sobre crema, 1920x1200.
- **`editorial\onda-ig-grilla-15-posts.png`** (vigente): los 15 posts (01 a 15, en orden de publicación), sin texto, grilla 5x3, 1920x1460.
- Las dos están exportadas al doble. Editables: `editables\onda-ig-grilla-6-posts.html/.pdf` y `onda-ig-grilla-15-posts.html/.pdf`.
- `editorial\onda-ig-los-6-posts.png`: versión anterior, con texto a la izquierda. Juan Manuel la descartó: quería solo los posts.

- `posts\`: **para subir a Instagram** los `.jpg` (1080x1350). Los `.png` son al doble (2160x2700).
- `mockups\`:
  - `onda-ig-tres-celulares.png` (oscuro): post de pro, perfil y post de ola.
  - `onda-ig-el-feed.png` (crema, con texto): post de la línea + grilla completa.
  - `onda-ig-post-10.png` … `onda-ig-post-15.png`: **un celular por post**, con esa publicación abierta en Instagram. El fondo es el color del post: carbón, crema para el 11 y rojo para el 14.
  - Todos a 3840x2160 para Behance. `pantallas\` tiene las capturas de Instagram sueltas (390x805 a 3x).
- `editables\`: HTML (editable, abrir en Chrome; img\ y fonts\ al lado, funciona sin internet) y PDF de cada post y de los dos mockups.
- `scripts\`:
  - `gen_posts.py` genera los posts.
  - `ig_screens.py` arma las pantallas de Instagram (modo oscuro, íconos genéricos, sin el logo de Instagram; cuenta ficticia @onda.audio y números inventados).
  - `phones.py` arma los celulares (`phones.py salida.png oscuro|crema pantalla.png:x:y:ancho ...`). Versión nueva: `phones-v2.py` (suma el modo `rojo`) e `ig_screens-v2.py` (suma las pantallas de los posts 11, 12 y 14).
  - `render.py` renderiza.

## Original editable en Claude Design

En el mismo lienzo de las editoriales (https://claude.ai/artifact/VPswuvLqJuWsgrmgszg7fd), filas de abajo: `post-10-pro` … `post-15-linea`, `ig-tres-celulares`, `ig-el-feed` `ig-post-10` … `ig-post-15` (un celular por post) `ig-los-6-posts` y `ig-los-15-posts` (las grillas, solo los posts).

Para cambiar: copiar esta carpeta como `instagram-v3` (no pisar), editar y re-exportar con Playwright (device_scale_factor 2).
