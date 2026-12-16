# Antipatrones de diseño hecho por IA

Son señales, no pruebas: ninguna demuestra por sí sola que algo lo hizo una IA. El problema es cuando **varias aparecen juntas** y sin motivo. Cada antipatrón indica su alternativa en [buenas-practicas.md](buenas-practicas.md).

Por qué pasa: con un prompt vago, el modelo usa el diseño estadísticamente más común (el «promedio de todo el código»). Un estudio de la Universidad de Washington sobre *web vibe coding* documenta que los diseños convergen y que la gente acepta lo que propone el modelo sin iterar.

## 🎨 Visuales

| # | Antipatrón | Cómo detectarlo en el código |
|---|---|---|
| V1 | **Degradado morado-azul** por defecto (fondo, hero, botones) | `from-purple-*`, `from-violet-*`, `from-indigo-*`, `linear-gradient(... #7c3aed / #8b5cf6 / #6366f1 ...)` |
| V2 | **Texto de titular con degradado** | `bg-clip-text text-transparent`, `-webkit-background-clip: text` |
| V3 | **Inter en todo**, sin una tipografía de títulos | `font-family: Inter`, `next/font` con `Inter` como única fuente |
| V4 | **Titulares enormes** que no dicen nada («Build the future of X») | `text-6xl`/`text-7xl` en todas las secciones, copy genérico |
| V5 | **Modo oscuro con neón** (morado, verde o naranja saturados) sin motivo | Fondo `#0a0a0a` + acentos de saturación máxima |
| V6 | **Glassmorphism** por todas partes | `backdrop-blur` en muchos componentes, `bg-white/10` |
| V7 | **Todo redondeado**: `rounded-2xl`, `rounded-3xl` y botones píldora | Muchos `rounded-2xl/3xl/full` en tarjetas y secciones |
| V8 | **Emojis como iconos** (🚀 ✨ ⚡ en tarjetas y botones) | Emojis dentro de `<button>`, `<h*>` o listas de features |
| V9 | **Iconos de trazo fino genéricos** en cajitas de color idénticas | La misma caja `w-12 h-12 rounded-xl bg-*-100` repetida |
| V10 | **Animación decorativa**: rebote en hover, escalados, fades en todo | `animate-bounce`, `hover:scale-105` repetido, `transition: all` |
| V11 | **Valores sueltos** de espaciado y color | `p-[13px]`, `mt-[37px]`, hex sueltos fuera de los tokens |
| V12 | **El nuevo cliché «con gusto»**: crema + terracota o todo monocromo, aplicado sin motivo | Paleta beige/terracota idéntica en proyectos sin relación |
| V13 | **Texto de tamaño fijo o diminuto**: `px` en todo, saltos bruscos entre breakpoints, textos de 10–11 px | `font-size: 11px`, `text-[10px]`, `html { font-size: 62.5% }` y todo en `px` |
| V14 | **Titulares con líneas desiguales** y una palabra sola en la última línea | Títulos largos sin `text-wrap: balance` |
| V15 | **Texto sobre foto sin capa**: legible en una parte de la imagen e ilegible en otra | Texto blanco sobre `background-image` sin degradado ni velo |
| V16 | **El color como única señal** (rojo/verde para error/éxito, líneas de gráfica solo por color) | Estados sin icono ni texto; leyendas solo de color |
| V17 | **Cifras que bailan** en tablas, precios y contadores | Números en columnas sin `tabular-nums`, alineados a la izquierda |
| V18 | **Modo oscuro a medias**: controles de formulario y barras de scroll blancos, sombras negras que no se ven, imágenes que deslumbran | Falta `color-scheme`, sombras iguales en claro y oscuro |

## 🧱 De estructura

| # | Antipatrón | Señal |
|---|---|---|
| E1 | **Hero centrado + 3 tarjetas iguales de features** | `grid-cols-3` con 3 tarjetas clonadas justo después del hero |
| E2 | **Seis tarjetas idénticas** para todo el contenido | La misma tarjeta repetida, sin importar la importancia |
| E3 | **Tarjetas dentro de tarjetas** | Contenedor con borde o sombra dentro de otro igual |
| E4 | **Todo centrado y simétrico**, incluido el texto largo | `text-center` en párrafos de más de 2 líneas |
| E5 | **Secciones sueltas como una galería**, sin un recorrido | Orden arbitrario: features → testimonios → features |
| E6 | **Varias acciones principales compitiendo** | 3+ botones primarios en la misma vista |
| E7 | **Todas las webs iguales** (plantilla SaaS universal) | Mismo esqueleto en un banco, una cafetería y un SaaS |
| E8 | **Testimonios y logos inventados** de relleno | «John D., CEO» y logos de ejemplo en producción |
| E9 | **Responsive por dispositivo**: breakpoints de «móvil, tablet, escritorio» y `100vh` | `height: 100vh` que corta el contenido en móvil, componentes que solo miran el viewport |
| E10 | **Navegación escondida o saturada**: hamburguesa también en escritorio, 10+ ítems, sin indicar la página actual | `☰` en pantallas anchas, menú sin `aria-current` |
| E11 | **Espaciado uniforme**: la misma distancia entre todo, así que nada se agrupa | El label igual de lejos de su campo que del campo anterior |
| E12 | **Formularios en varias columnas** con campos de ancho arbitrario y labels dentro del campo | `grid-cols-2` en formularios, el placeholder hace de label |
| E13 | **Tablas de datos hechas con divs o tarjetas** | `div` en rejilla para datos tabulares; en móvil la tabla desborda la página |
| E14 | **Sin pensar en otros idiomas** (más en [internacionalizacion.md](internacionalizacion.md), U1–U16): textos que no caben al traducir, `left`/`right` fijos, texto dentro de imágenes | Botones de ancho fijo, `margin-left` en vez de `margin-inline-start` |

## ⚙️ Funcionales (los más graves)

| # | Antipatrón | Señal |
|---|---|---|
| F1 | **Botones o enlaces que no hacen nada** | `href="#"`, `href=""`, `onClick={() => {}}`, `<div onClick>` |
| F2 | **Solo existe el caso perfecto**: sin estados de vacío, carga ni error | Datos fijos en el código, sin `loading`/`error`/`empty` |
| F3 | **Pantallas sin salida** | Errores sin botón de reintentar ni forma de volver |
| F4 | **Foco invisible** y sin teclado | `outline: none` sin `focus-visible`, o anillo de foco con contraste < 3:1 contra el fondo (p. ej. dorado sobre marfil) |
| F5 | **Accesibilidad olvidada** | `<img>` sin `alt`, inputs sin `label`, contraste insuficiente |
| F6 | **Formularios frágiles** | Errores solo arriba o en alert, botón sin estado de envío |
| F7 | **Saltos de layout** al cargar | Spinner genérico en vez de un esqueleto con la forma del contenido |
| F8 | **Inconsistencias pequeñas**: espaciado desigual, estilos de botón distintos, tipografías mezcladas | Varios estilos de botón o tamaños sueltos en el mismo proyecto |
| F9 | **Diseño solo para escritorio** | Sin pruebas a 375 px, zonas táctiles < 44 px |
| F10 | **Sin respeto a `prefers-reduced-motion`** | Hay animaciones pero no aparece esa media query |
| F11 | **Modales para todo**: avisos, confirmaciones «¿Seguro?», formularios largos | `confirm()`, popups al entrar, modal encima de modal |
| F12 | **Toasts para errores** o información importante que desaparece sola | El error del formulario sale en un toast de 3 s, lejos del campo |
| F13 | **Microcopy genérico**: «Enviar», «OK», «Haz clic aquí», «Leer más», «Error» | Botones sin verbo ni objeto, enlaces que no dicen adónde llevan, errores sin solución |
| F14 | **Página pesada**: la imagen principal con `loading="lazy"`, imágenes sin `srcset`, PNG de 2 MB, fuentes que bloquean | LCP > 2,5 s, CLS > 0,1, `@font-face` sin `font-display` |
| F15 | **Solo funciona con ratón**: menús o tooltips que solo aparecen con hover | Contenido que solo se ve con `:hover`, sin alternativa táctil ni de teclado |
| F16 | **Scroll horizontal en móvil** | `width: 100vw`, anchos fijos en `px`, URLs largas que no parten |
| F17 | **Zoom bloqueado** | `user-scalable=no` o `maximum-scale=1` en el viewport |

> ♿ Los fallos de accesibilidad más allá de estos (div con role, ARIA rota, botones de icono sin nombre, encabezados, `lang` y `title`, modales, anuncios, widgets a medida, formularios, multimedia) están en [accesibilidad.md](accesibilidad.md), códigos W1–W16.

> ⚠️ Accesibilidad: además de ser mala práctica, los sitios sin accesibilidad pueden acarrear sanciones legales (thoughtbot, «Your vibe coded website is going to get you fined»).
