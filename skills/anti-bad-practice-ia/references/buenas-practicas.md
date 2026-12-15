# Buenas prácticas: qué hacer en lugar de cada antipatrón

Base común: **primero el sistema de diseño (tokens) y después la IA genera solo con esos tokens.** Las proporciones y medidas concretas (1.25, 8 px, 44 px…) son convenciones habituales, no leyes. Las reglas funcionales siguen las *Web Interface Guidelines* de Vercel y WCAG 2.2.

Los códigos (V1, E1, F1…) remiten a [antipatrones.md](antipatrones.md).

---

## 0. Tokens primero

```css
:root {
  /* Primitivos (privados) */
  --clay-600: oklch(0.55 0.15 45);
  --stone-50: oklch(0.98 0.005 80);
  --stone-900: oklch(0.22 0.01 80);

  /* Semánticos (los únicos que usan los componentes) */
  --color-bg: var(--stone-50);
  --color-text: var(--stone-900);
  --color-text-muted: oklch(0.45 0.01 80);
  --color-accent: var(--clay-600);
  --color-border: oklch(0.88 0.01 80);

  --font-display: "Fraunces", Georgia, serif;
  --font-body: "Inter", system-ui, sans-serif;

  --space-1: 4px; --space-2: 8px; --space-3: 12px; --space-4: 16px;
  --space-6: 24px; --space-8: 32px; --space-12: 48px; --space-16: 64px;

  --radius: 8px;                 /* uno solo, coherente */
  --shadow-overlay: 0 8px 24px oklch(0 0 0 / 0.12); /* solo para capas */
  --ease: cubic-bezier(0.2, 0, 0, 1);
  --dur: 200ms;
}
```
*(La paleta es solo un ejemplo; sácala de la marca y el contexto, no la copies.)*

Prohibido en componentes: valores sueltos (`p-[13px]`, `#7c3aed`). En Tailwind v4, define los tokens en `@theme`.

---

## 🎨 Visual

| Antipatrón | Lo correcto |
|---|---|
| V1 Degradado morado | **Paleta sobria: neutros + un solo color de acento** que salga de la marca o el contexto. Neutros con un leve tinte del acento. El color se reserva para acciones y estados. Si usas un degradado, que tenga motivo (una foto, la marca) y sea sutil. |
| V2 Texto con degradado | Texto sólido. La jerarquía se consigue con tamaño, peso y espacio, no con efectos. |
| V3 Inter en todo | **Máximo 2 familias**: una de títulos con carácter (serif, grotesca expresiva o mono, según el tono) y otra legible para el cuerpo. Contraste de peso deliberado (400 frente a 700, no 500 frente a 600). |
| V4 Titulares enormes y vacíos | **Escala tipográfica con proporción fija**: 1.125 para interfaces densas, 1.25 o 1.333 para marketing. Titulares concretos: qué es, para quién y qué consigue. Cuerpo de 16–18 px, interlineado de 1.5 y 45–75 caracteres por línea (`max-width: 65ch`). |
| V5 Oscuro con neón | Modo oscuro **con tokens semánticos** (los mismos nombres y otros valores), fondo no negro puro, menos saturación en oscuro y contraste comprobado. |
| V6 Glassmorphism | Superficies sólidas. Translucidez solo cuando hay algo detrás que el usuario necesita ver. |
| V7 Todo redondeado | **Un solo radio** (4–8 px en productos serios, más en productos lúdicos) y **una escala de elevación** de 2–3 niveles. Las sombras indican capas (menú, modal, popover), no decoran. |
| V8 Emojis como icono | **Un solo set de iconos** (Lucide, Phosphor, Heroicons) con el mismo tamaño (16/20/24) y grosor. Siempre acompañados de texto o `aria-label`. |
| V9 Cajitas de icono clonadas | Iconos integrados en el texto, o ilustraciones o capturas reales del producto. |
| V10 Animación decorativa | **Movimiento con función**: confirmar una acción, mostrar de dónde viene algo o guiar la atención. 150–250 ms sobre `transform` y `opacity`, con easing de salida. Respetar `@media (prefers-reduced-motion: reduce)`. Nunca `transition: all`. |
| V11 Valores sueltos | **Rejilla de 4 u 8 px** con todo sacado de los tokens. Espaciado vertical en ritmo: menos espacio dentro de un grupo y más entre grupos. |
| V12 Cliché «con gusto» | Paleta justificada por la marca, el sector y las referencias reales elegidas en el paso 1. |

| V13 Texto fijo o diminuto | **Tipografía fluida en `rem`** con `clamp()`, por ejemplo `font-size: clamp(1rem, 0.9rem + 0.5vw, 1.25rem)`. Combina una unidad de viewport con una de fuente para que el zoom siga funcionando (WCAG 1.4.4, texto al 200 %). Nada por debajo de 12 px; el cuerpo, ≥ 16 px. No cambies el `font-size` raíz. |
| V14 Líneas desiguales | `text-wrap: balance` en títulos y textos cortos; `text-wrap: pretty` en párrafos para evitar palabras sueltas. |
| V15 Texto sobre foto | Un velo o degradado entre la foto y el texto, y comprueba el contraste **en la zona más clara de la imagen**. Mejor aún: texto al lado de la imagen. |
| V16 Solo color | El estado se indica con **color + icono + texto** (WCAG 1.4.1). En gráficas, etiquetas directas o patrones, y paletas aptas para daltonismo. Prueba en escala de grises. |
| V17 Cifras que bailan | `font-variant-numeric: tabular-nums` en tablas, precios, contadores y temporizadores. Números alineados a la derecha y con los mismos decimales. |
| V18 Modo oscuro a medias | `color-scheme: light dark` (o `<meta name="color-scheme">`) para que formularios y scroll sigan el tema. En oscuro, la elevación se indica con **superficies más claras**, no con sombras. Baja el brillo o la saturación de las imágenes si deslumbran. |

**Color, verificación rápida**: texto ≥ 4.5:1, texto grande y elementos de interfaz ≥ 3:1. Usa OKLCH para generar escalas sin que el tono se desvíe.

---

## 🧱 Estructura

| Antipatrón | Lo correcto |
|---|---|
| E1 Hero + 3 tarjetas | **Empezar por el contenido**: escribe primero el mensaje y el orden (problema → propuesta → prueba → detalle → acción) y después elige la forma. El hero muestra **el producto real** (una captura, una demo o un dato), no solo un eslogan. |
| E2 Tarjetas idénticas | Elige el formato según el contenido: **bento grid** si una idea merece más peso; **filas editoriales con divisores** (sin tarjetas) para listas de capacidades; **imagen y texto alternados** para explicar un flujo; **filas con icono** para capacidades cortas. **Las tarjetas iguales, solo para comparar** (precios, planes). |
| E3 Tarjetas anidadas | **Un solo nivel de contenedor.** Agrupa con espacio, alineación y, como mucho, un divisor. |
| E4 Todo centrado | Sigue los **patrones de lectura**: en F para páginas de texto o datos, en Z para landings. El texto largo, a la izquierda. Usa asimetría (por ejemplo, columnas 7/5) cuando ayude a jerarquizar. |
| E5 Secciones sueltas | Cada bloque **forma parte del recorrido** y responde a la duda que deja el anterior. El orden visual coincide con el orden del contenido. |
| E6 Varias acciones principales | **Una acción primaria por vista.** Las demás, secundarias o terciarias (contorno, enlace). |
| E7 Plantilla universal | Parte de **referencias reales del sector** y del `DESIGN.md`. Un banco, una cafetería y una herramienta para desarrolladores no se parecen. |
| E8 Relleno inventado | Contenido real o huecos marcados claramente como pendientes (`TODO: testimonio real`). Nunca datos falsos en producción. |

| E9 Responsive por dispositivo | **Layouts intrínsecos** que se adaptan solos (`grid-template-columns: repeat(auto-fit, minmax(16rem, 1fr))`, `flex-wrap`). **Container queries** (`@container`) para que cada componente responda al espacio que tiene, no al tamaño de la pantalla. Breakpoints donde **se rompe el contenido**, no por dispositivo. `100dvh` o `100svh` en lugar de `100vh` en móvil. |
| E10 Navegación | En escritorio, la navegación principal **visible** (barra superior o lateral); la hamburguesa solo en móvil. Pocas opciones (ley de Hick: más opciones, más tiempo para decidir). La página actual marcada con `aria-current="page"` y un estilo visible. Migas de pan en webs con jerarquía. |
| E11 Espaciado uniforme | **Ley de proximidad** (Gestalt): lo que está cerca se lee como un grupo. El label pegado a su campo, poco espacio dentro de un grupo y bastante entre grupos. Usa la escala de espaciado con al menos 2–3 saltos claros. |
| E12 Formularios | **Una sola columna** (salvo pares cortos que van juntos, como ciudad y código postal). Labels visibles **encima** del campo; el placeholder no sustituye al label. Ancho de cada campo según el dato que espera. Marca lo opcional, no lo obligatorio, si casi todo es obligatorio. |
| E13 Tablas | Datos tabulares en `<table>` con `<th scope>` y `<caption>`. Texto a la izquierda y números a la derecha, cabecera fija si es larga, filas con separación sutil. En móvil, la tabla dentro de un contenedor con `overflow-x: auto`, o como lista con etiqueta en cada dato. |
| E14 Otros idiomas | **Propiedades lógicas** (`margin-inline-start`, `padding-block`, `inset-inline`) para soportar idiomas de derecha a izquierda. Deja margen para textos un 30–40 % más largos al traducir (nada de anchos fijos en botones). Nada de texto dentro de imágenes. `lang` correcto y fechas, números y monedas con `Intl`. |

**Jerarquía**: lo más importante es lo que más destaca en tamaño, posición (arriba a la izquierda) y contraste. Si al entrecerrar los ojos todo pesa igual, no hay jerarquía.

---

## ⚙️ Funcional

| Antipatrón | Lo correcto |
|---|---|
| F1 Botones muertos | **Cada elemento interactivo hace algo.** Para navegar, `<a href>` o `<Link>` reales (que funcione Cmd/Ctrl+clic y el clic central). Para acciones, `<button type="button">`. Nunca `<div onClick>`. Si algo aún no existe, no lo muestres o márcalo como deshabilitado y explica por qué. |
| F2 Solo el caso perfecto | **Diseña todos los estados**: vacío (con una acción para empezar), pocos datos, muchos datos (paginación o virtualización), cargando, error y éxito. El código maneja arrays y strings vacíos sin romperse. |
| F3 Pantallas sin salida | **Cada pantalla ofrece un siguiente paso o una forma de recuperarse**: reintentar, volver o contactar. |
| F4 Foco invisible | **Todo se usa con teclado** (patrones de WAI-ARIA APG). Anillo de foco visible con `:focus-visible`. En los modales, el foco queda atrapado, Esc cierra y el foco vuelve al elemento que abrió el modal. |
| F5 Accesibilidad | **WCAG 2.2 AA**: HTML semántico (`header`, `nav`, `main`, `button`), `alt` descriptivo (o `alt=""` si la imagen es decorativa), `label` asociado a cada campo, orden de encabezados correcto y `lang` en `<html>`. |
| F6 Formularios frágiles | **Errores en línea** junto al campo, con `aria-describedby`, y el foco en el primer error. Valida al salir del campo, no en cada tecla. El botón de envío mantiene su texto y añade spinner y puntos suspensivos («Guardando…»). El tipo de input correcto (`email`, `tel`) y el `autocomplete` adecuado. |
| F7 Saltos de layout | **El esqueleto tiene la forma del contenido final.** Las imágenes llevan `width`/`height` o `aspect-ratio`. |
| F8 Inconsistencias | **Componentes reutilizables** construidos sobre tokens (por ejemplo, shadcn/ui personalizado con tus tokens, no con su tema por defecto). Una sola variante de cada cosa. |
| F9 Solo escritorio | Diseña mobile-first y prueba a 375, 768 y 1280 px. Zonas táctiles de **≥ 44 × 44 px**. |
| F10 Sin `prefers-reduced-motion` | Toda animación tiene una alternativa reducida o se desactiva. |

| F11 Modales para todo | Modal solo para lo que **de verdad** debe interrumpir. Para confirmaciones, mejor **deshacer** («Archivado. Deshacer») que «¿Seguro?». Formularios largos en una página propia. Si usas modal: `<dialog>` nativo con `showModal()`, foco atrapado, Esc y foco devuelto. Nada de popups al entrar en la web. |
| F12 Toasts para errores | Los errores van **junto a donde ocurrieron** y se quedan hasta que se corrigen. Los toasts, solo para confirmar algo que ya salió bien, con `role="status"`/`aria-live="polite"`, sin tapar acciones, con tiempo suficiente para leerlos y pausa al pasar el ratón o al recibir el foco. |
| F13 Microcopy genérico | Botones con **verbo + objeto** («Guardar cambios», «Reservar cita»), y el mismo verbo en el botón y en la confirmación. Enlaces que dicen adónde llevan (nada de «Haz clic aquí»). Errores con **qué pasó y cómo arreglarlo** («La contraseña necesita al menos 8 caracteres»), sin culpar al usuario. Estados vacíos que explican y ofrecen el primer paso. |
| F14 Página pesada | **Core Web Vitals** en el percentil 75: LCP ≤ 2,5 s, INP ≤ 200 ms, CLS ≤ 0,1. La imagen principal **sin** `loading="lazy"` y con `fetchpriority="high"`; el resto, `loading="lazy"`. `srcset` + `sizes`, AVIF/WebP con respaldo JPEG, `width`/`height` siempre. Fuentes en WOFF2 alojadas por ti, con `font-display: swap` y precarga solo de la principal. Nada de JS largo en las interacciones. |
| F15 Solo ratón | Lo que aparece con hover también aparece con **foco y toque**. Usa `@media (hover: hover)` para los efectos de hover y no escondas información importante en tooltips. |
| F16 Scroll horizontal | `max-width: 100%` en imágenes y medios, `min-width: 0` en hijos de flex/grid, `overflow-wrap: anywhere` en URLs y textos largos. Nunca `width: 100vw` (incluye la barra de scroll). Prueba a 320 px. |
| F17 Zoom bloqueado | `<meta name="viewport" content="width=device-width, initial-scale=1">`, **sin** `user-scalable=no` ni `maximum-scale`. Bloquear el zoom incumple WCAG 1.4.4. |

**Leyes de UX útiles** (de [Laws of UX](https://lawsofux.com/)): **Fitts**, los objetivos grandes y cercanos se pulsan antes y con menos errores (acción principal grande y cerca de donde está el usuario); **Hick**, más opciones, más tiempo para decidir (reduce y agrupa); **proximidad** y **región común**, lo que está cerca o dentro del mismo contenedor se lee como un grupo; **Jakob**, la gente espera que tu web funcione como las que ya conoce (no reinventes patrones como el carrito o el buscador).

---

## Cómo darle instrucciones a la IA
1. Escribe un `DESIGN.md` con los tokens, 2–3 referencias reales y el tono.
2. Pide en positivo lo que quieres. Las listas de prohibiciones, mejor para revisar, no para generar.
3. Revisa siempre con `scripts/scan.py` y [checklist.md](checklist.md).
