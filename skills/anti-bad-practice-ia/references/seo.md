# SEO: malas prácticas de la IA y cómo corregirlas

La regla de fondo: **un buscador solo posiciona lo que puede leer, entender y distinguir.** Las webs generadas con IA suelen fallar en las tres cosas a la vez. Se publican como una SPA cuyo HTML está vacío hasta que se ejecuta JavaScript, repiten el mismo `<title>` en todas las páginas y llenan el sitio de texto genérico que no aporta nada que no exista ya.

Aquí está el SEO técnico y de contenido. Para aparecer citado en respuestas de IA (ChatGPT, Perplexity, AI Overviews), ver la skill `ai-seo`; para datos estructurados en detalle, la skill `schema`; para una auditoría completa con puntuación, `seo-audit`. Los códigos B (de buscadores) sirven para enlazar con el escáner y con la [checklist](checklist.md).

## Lo que dicen los datos
- **Renderizado en el cliente**: Lovable reconoce en su documentación que genera por defecto SPAs de React renderizadas en el cliente y recomienda activar el *prerendering* para el SEO; Bolt y otras herramientas funcionan igual. Los desarrolladores describen el mismo síntoma en Search Console: páginas en «Descubierta: actualmente sin indexar» y una sola URL indexada. Googlebot ejecuta JavaScript, pero más tarde y no siempre; **las vistas previas de redes sociales y muchos rastreadores de IA solo leen el HTML inicial**.
- **Contenido a escala**: desde marzo de 2024, Google considera **spam el contenido generado en masa para posicionar**, lo haya escrito una persona, una IA o una mezcla. Las webs que lo incumplen bajan o desaparecen de los resultados; tras esa actualización se documentaron cientos de sitios desindexados por completo, casi todos con contenido generado por IA. Google no penaliza el texto por estar hecho con IA, sino por **no ser útil**.

---

## 🕷️ Rastreo e indexación

| # | Mala práctica | Lo correcto |
|---|---|---|
| B1 | **El contenido solo existe después de ejecutar JavaScript**: el HTML que llega es `<div id="root"></div>`; el `<title>`, la descripción y el texto se ponen desde el cliente. | **SSR o generación estática** (Next.js, Astro, Nuxt, SvelteKit, Remix/React Router, TanStack Start) para las páginas públicas, o *prerendering* si la app es una SPA de Vite. Comprueba lo que ve el buscador con `curl -s URL` o con «Inspeccionar URL» de Search Console: el texto, el `<title>` y los enlaces tienen que estar en el HTML. |
| B2 | **Bloquear la web sin querer**: `<meta name="robots" content="noindex">` o `X-Robots-Tag: noindex` copiados del entorno de pruebas, `robots.txt` con `Disallow: /`, bloquear `/assets` o los `.js` que hacen falta para renderizar. Y al revés: el entorno de pruebas indexado. | En producción, ni `noindex` ni `Disallow: /` salvo en lo que de verdad es privado (`/admin`, `/api`, carrito). El `noindex` y la contraseña, **solo en *staging***, decididos por variable de entorno. `robots.txt` **no** sirve para desindexar (para eso, `noindex`). Bloquear o no los rastreadores de IA es una decisión explícita, no un accidente. |
| B3 | **Enlaces que no son enlaces**: navegar con `onClick={() => router.push()}` en un `<div>` o un `<button>`, rutas con almohadilla (`/#/precios`), paginación o *scroll* infinito sin URL propia. El buscador no sigue nada de eso. | **Cada página con su URL y enlazada con `<a href>`** (`<Link>` del framework ya lo genera). Rutas con el *History API*, no con `#`. Paginación con enlaces normales (`?page=2`) aunque además haya *scroll* infinito. |
| B4 | **Sin `sitemap.xml` ni `robots.txt`**, o con un sitemap que incluye URLs que redirigen, dan 404 o tienen `noindex`, y un `lastmod` que cambia en cada *build* sin que cambie la página. | `robots.txt` con la línea `Sitemap: https://dominio/sitemap.xml`. Sitemap generado desde las rutas reales, **solo con URLs canónicas que devuelven 200**, y `lastmod` con la fecha real de modificación. Envíalo en Search Console y en Bing Webmaster Tools. |
| B5 | **Códigos de estado falsos**: la SPA responde **200 a cualquier URL** y muestra «Página no encontrada» (*soft 404*); redirecciones hechas con JavaScript o `<meta http-equiv="refresh">`; cambiar URLs sin redirigir las antiguas. | Las URLs que no existen devuelven **404 de verdad** (o 410). Redirecciones **301** en el servidor (`vercel.json`, `_redirects`, `.htaccess`, `nginx.conf`). En cada cambio de URL o migración, una tabla de redirecciones de la antigua a la nueva. |
| B6 | **Contenido duplicado**: la misma página en `http` y `https`, con y sin `www`, con y sin barra final, con parámetros (`?utm_source=`); **el mismo `canonical` en todas las páginas** (la home, copiado de la plantilla); el dominio de *preview* (`*.vercel.app`, `*.lovable.app`, `*.netlify.app`) indexado junto al real. | Una sola versión: redirección 301 a `https://` y a la variante elegida de `www` y de barra final. **`<link rel="canonical">` absoluto y propio en cada página**, apuntando a sí misma salvo que sea un duplicado. El dominio de *preview*, con `noindex` o redirigido al dominio real. |

## 🏷️ En la página

| # | Mala práctica | Lo correcto |
|---|---|---|
| B7 | **El mismo `<title>` y la misma descripción en todas las páginas**, o los de la plantilla («Create Next App», «Vite + React», ver W6); títulos de 90 caracteres llenos de palabras clave; sin `<meta name="description">`. | **Título único por página**, de unos 50–60 caracteres, con lo que la página es primero y la marca al final («Precios del plan Pro – Marca»). Descripción única de unos 120–160 caracteres, escrita para que den ganas de pulsar. En Next.js, `metadata` o `generateMetadata` en cada ruta. |
| B8 | **Contenido que el buscador no puede leer**: texto dentro de imágenes, `<canvas>` o SVG convertidos en trazados; el contenido principal en pestañas o acordeones que solo se cargan al pulsar; sin `<h1>` o con el `<h1>` en el logo. | Texto real en el HTML. Pestañas y acordeones con el contenido **ya en el DOM** (ocultarlo está bien, cargarlo al pulsar no). Un `<h1>` que dice de qué trata la página y encabezados en orden (W4). |
| B9 | **URLs que no dicen nada o que cambian**: `/page?id=8472`, `/Productos/Zapatillas_Rojas`, acentos y espacios codificados, *slugs* regenerados en cada despliegue. | URLs **cortas, legibles, en minúsculas y con guiones** (`/zapatillas/rojas`), estables. Si cambian, 301 desde la antigua (B5). |
| B10 | **Sin Open Graph ni tarjeta de Twitter/X**, o con `og:image` relativa, enorme o inexistente: al compartir el enlace sale sin imagen ni título, o con los de la home. | En cada página: `og:title`, `og:description`, `og:url`, `og:type` y **`og:image` con URL absoluta** (1200 × 630 px, < 5 MB), más `twitter:card="summary_large_image"`. Comprueba la vista previa con las herramientas de depuración de cada red. |
| B11 | **Datos estructurados inventados o rotos**: `AggregateRating` con estrellas que no existen, `FAQPage` con preguntas que no están en la página, JSON-LD con errores de sintaxis o copiado de otra web. | JSON-LD **válido y que coincide con lo visible**: solo reseñas reales (L10) y solo el contenido que se muestra. Tipos útiles: `Organization`, `LocalBusiness`, `Product`, `Article`, `BreadcrumbList`. Valida con la Prueba de resultados enriquecidos. Detalle en la skill `schema`. |
| B12 | **Imágenes que no ayudan**: `image1.png`, `Screenshot 2026-03-01.png`, sin `alt` o con `alt` relleno de palabras clave, sin `width`/`height` (saltos de layout), sin formato moderno. | Nombres de archivo descriptivos (`zapatillas-rojas-running.webp`), `alt` útil (F5, W12), dimensiones declaradas y `srcset` con AVIF/WebP (F14). El rendimiento cuenta: **Core Web Vitals** en verde. |

## ✍️ Contenido

| # | Mala práctica | Lo correcto |
|---|---|---|
| B13 | **Contenido generado a escala**: cientos de páginas «[servicio] en [ciudad]» que solo cambian el nombre, artículos de blog genéricos que repiten lo que ya hay en internet, *lorem ipsum* o texto de relleno publicado, páginas vacías con una frase. | **Menos páginas y mejores.** Cada página responde a una búsqueda real con algo propio: datos, fotos, precios, experiencia, ejemplos. Las páginas locales solo si hay algo local que contar (dirección, equipo, casos). Lo escrito con IA, revisado y firmado por alguien que sabe del tema (E-E-A-T). Las páginas sin valor, fusionadas o con `noindex`. |
| B14 | **Trucos de 2005**: repetir la palabra clave en cada frase, texto oculto para buscadores (blanco sobre blanco, `display:none`, fuera de pantalla), listas de ciudades en el pie, `<meta name="keywords">`. | Escribir para personas, con las palabras que usan al buscar. El texto oculto para posicionar se penaliza. `meta keywords` no lo usa Google desde 2009: quítala. |
| B15 | **Idiomas mal hechos**: `hreflang` ausente, con códigos inválidos (`es_ES`, `en-UK`) o sin enlace de vuelta; traducción automática indexada sin revisar; redirigir por IP o por idioma del navegador sin dejar elegir (Googlebot rastrea sobre todo desde EE. UU. y no ve las otras versiones). | Una URL por idioma (`/es/`, `/en/`), **`hreflang` recíproco** con códigos ISO (`es`, `es-MX`, `en-GB`) y `x-default`. Traducciones revisadas. Sugerir el idioma con un aviso, **no redirigir a la fuerza**. `<html lang>` coincidente (W6). |

## 🧪 Proceso

| # | Mala práctica | Lo correcto |
|---|---|---|
| B16 | **Publicar sin mirar**: no dar de alta la web en Search Console, no comprobar qué HTML recibe el buscador, migrar o rediseñar sin plan de redirecciones, pedir a la IA «optimiza el SEO» y aceptar que rellene metaetiquetas. | Antes de publicar: Search Console y Bing Webmaster Tools, sitemap enviado, `curl` de las páginas clave, Lighthouse/PageSpeed y Prueba de resultados enriquecidos. En cada migración, tabla de redirecciones y seguimiento de la cobertura del índice durante semanas. `python scripts/scan.py <ruta>` para lo que se ve en el código. |

---

## Prompt útil

> Renderiza en el servidor (o genera estáticas) las páginas públicas. Cada ruta con su `<title>` (≤ 60 caracteres), `meta description`, `canonical` absoluto y Open Graph con `og:image` absoluta. Navegación con `<a href>` y rutas sin `#`. `robots.txt` y `sitemap.xml` generados desde las rutas reales; `noindex` solo en *staging*. 404 reales y redirecciones 301 en el servidor. JSON-LD solo con datos que se ven en la página. Nada de páginas de relleno.

Ejecuta `python scripts/scan.py <ruta>`: los hallazgos B señalan lo que se puede detectar en el código (HTML vacío de una SPA, `noindex` y `Disallow: /`, rutas con `#`, falta de sitemap o `robots.txt`, `meta refresh`, `canonical` repetido o en un dominio de *preview*, títulos repetidos o largos, descripciones ausentes, Open Graph incompleto, JSON-LD inválido, `meta keywords` y `hreflang` mal escritos). El resto se ve en Search Console.
