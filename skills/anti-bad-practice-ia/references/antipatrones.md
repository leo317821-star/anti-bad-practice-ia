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

> ⚠️ Accesibilidad: además de ser mala práctica, los sitios sin accesibilidad pueden acarrear sanciones legales (thoughtbot, «Your vibe coded website is going to get you fined»).
