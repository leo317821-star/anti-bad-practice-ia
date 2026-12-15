# Accesibilidad: malas prácticas de la IA y cómo corregirlas

La regla de fondo: **el HTML nativo ya es accesible; la IA lo rompe al reinventarlo.** Un `<button>` se enfoca, se activa con Intro y Espacio y se anuncia como botón sin hacer nada. Un `<div onClick role="button" tabindex="0">` necesita todo eso a mano, y la IA casi nunca lo completa. Cuando «arregla» la accesibilidad, suele hacerlo **añadiendo ARIA por todas partes**, y la ARIA mal puesta es peor que ninguna.

Lo básico (foco visible, `alt`, contraste, zoom, formularios) está en F4, F5, F6, F9, F15 y F17 de [antipatrones.md](antipatrones.md) y [buenas-practicas.md](buenas-practicas.md); la parte legal, en L14 y L15 de [legal.md](legal.md). Aquí están los fallos que van más allá. Los códigos W (de WCAG) sirven para enlazar con el escáner y con la [checklist](checklist.md). El objetivo es **WCAG 2.2 AA**.

## Lo que dicen los datos
- **WebAIM Million 2026**: el **95,9 %** de las páginas de inicio del millón de webs más visitadas tiene fallos WCAG detectables (94,8 % en 2025), con **56,1 errores de media** por página. Los seis fallos más comunes son los mismos desde hace siete años: poco contraste (83,9 %), imágenes sin `alt` (53,1 %), campos sin etiqueta (51 %), enlaces vacíos, botones vacíos y la página sin idioma declarado. WebAIM observa además que **las páginas con más ARIA tienen más errores**, no menos.
- **Código generado por IA**: los estudios encuentran fallos de accesibilidad en la mayoría de las webs que generan los modelos (uno citado habla del 84 % de las webs hechas con ChatGPT). Los modelos suelen acertar con el contraste y el HTML semántico simple, pero fallan en **ARIA, widgets a medida, gestión del foco y formularios complejos**, y los resultados cambian mucho de un modelo y un prompt a otro. Pedir solo «hazlo accesible» no basta: hay que comprobarlo.
- Las herramientas automáticas (axe, Lighthouse, WAVE) solo detectan una parte de los problemas. **Un 100 en Lighthouse no significa que la web sea accesible.**

---

## 🧱 Semántica y ARIA

| # | Mala práctica | Lo correcto |
|---|---|---|
| W1 | **Reinventar elementos nativos con `div` y ARIA**: `<div role="button">`, `<span role="link">`, `<div role="checkbox">`. Suele faltar el `tabindex`, la tecla Intro/Espacio o el estado. | **Primera regla de ARIA: si existe un elemento HTML que hace eso, úsalo.** `<button type="button">`, `<a href>`, `<input type="checkbox">`, `<select>`, `<details>`, `<dialog>`. Se pueden estilizar igual. |
| W2 | **ARIA rota o contradictoria**: `aria-hidden="true"` en algo enfocable (o en un contenedor con botones), `role="presentation"` en un elemento interactivo, `aria-labelledby` que apunta a un `id` que no existe, `aria-label` en un `<div>` sin rol (no se anuncia), roles inventados. | Menos ARIA y correcta. `aria-hidden` solo en lo decorativo y nunca en lo enfocable; para ocultar a todos, `hidden` o `inert`. Cada `id` referenciado existe y es único. Comprueba los roles y atributos permitidos en la especificación ARIA o en la guía APG. |
| W3 | **Botones y enlaces sin nombre**: iconos solos (`<button><svg/></button>`, `<a><i class="fa-x"></i></a>`), enlaces vacíos, varios «Ver más» iguales. El lector de pantalla dice solo «botón». | Todo control tiene un **nombre accesible**: texto visible (mejor), texto oculto visualmente (`.sr-only`) o `aria-label="Cerrar"`. El icono, con `aria-hidden="true"`. Si hay varios «Ver más», que cada uno diga de qué (texto oculto o `aria-label` que incluya el título). |
| W4 | **Encabezados elegidos por el tamaño**: varios `<h1>`, saltos de `h1` a `h4`, títulos hechos con `<div class="text-2xl font-bold">` o `<p><strong>`. | Un `<h1>` por página y niveles **en orden**, sin saltos: los encabezados forman el índice por el que navega un lector de pantalla. El tamaño se decide con CSS, no con el nivel. |
| W5 | **Sin regiones ni enlace de salto**: todo dentro de `<div>`, sin `<header>`, `<nav>`, `<main>` ni `<footer>`; obliga a recorrer todo el menú con el tabulador en cada página. | `<header>`, `<nav>` (con `aria-label` si hay varias), **un `<main>`** y `<footer>`. Primer elemento enfocable: un enlace **«Saltar al contenido»** que apunta a `<main id="contenido">`, visible al recibir el foco. |
| W6 | **Idioma y título olvidados**: `<html>` sin `lang`, o con `lang="en"` en una web en español (la plantilla por defecto); `<title>` de la plantilla («Vite + React», «React App», «Document») o el mismo en todas las páginas. | `<html lang="es">` (y `lang="en"` en los fragmentos en otro idioma), para que el lector de pantalla pronuncie bien. Un `<title>` **único y descriptivo** por página («Precios – Marca»), actualizado en cada cambio de ruta de la SPA. |

## ⌨️ Teclado, foco y cambios dinámicos

| # | Mala práctica | Lo correcto |
|---|---|---|
| W7 | **Orden de tabulación roto**: `tabindex="1"` o mayor, `tabindex="0"` en textos y tarjetas no interactivas, orden visual distinto del orden del DOM (`order`, `flex-direction: row-reverse`, posicionamiento absoluto). | Solo `tabindex="0"` (para widgets a medida) y `-1` (para mover el foco con código). **Nunca positivos.** El orden del DOM sigue el orden visual y de lectura. |
| W8 | **Modales y menús a medida sin gestión del foco**: el foco se queda detrás del modal, `Escape` no cierra, al cerrar el foco salta al principio de la página, el fondo sigue siendo navegable. | **`<dialog>` con `showModal()`**: atrapa el foco, cierra con `Escape` y deja el fondo inerte. Al abrir, foco al primer elemento útil; al cerrar, **devuélvelo al botón que lo abrió**. Si usas una librería, que sea una accesible (Radix, React Aria, Headless UI). |
| W9 | **Cambios silenciosos**: la SPA cambia de ruta sin mover el foco ni anunciarlo; resultados de búsqueda, «Añadido al carrito», errores de envío o toasts que aparecen sin que el lector de pantalla diga nada. | En cada cambio de ruta, **foco al `<h1>`** (con `tabindex="-1"`) o anuncio de la nueva página. Mensajes de estado en una región `role="status"` (o `aria-live="polite"`) que **ya exista** en el DOM antes de cambiar su texto; `role="alert"` solo para errores urgentes. |
| W10 | **Widgets a medida incompletos**: desplegables, pestañas, acordeones, *combobox* o interruptores hechos con `div` sin `aria-expanded`, `aria-selected`, `aria-controls` ni flechas del teclado. | Sigue el **patrón de la [WAI-ARIA APG](https://www.w3.org/WAI/ARIA/apg/patterns/)** de ese widget (roles, estados y teclas), o usa una librería que ya lo haga. Acordeón: `<details>/<summary>` o un `<button aria-expanded>`. Interruptor: `<button aria-pressed>` o `role="switch"` con `aria-checked`. |

## 📝 Formularios y contenido

| # | Mala práctica | Lo correcto |
|---|---|---|
| W11 | **Formularios que solo se entienden mirando**: `placeholder` como única etiqueta (desaparece al escribir y suele tener poco contraste), `<label>` sin `for`, grupos de radios sin `<fieldset>`/`<legend>`, obligatorio indicado solo con un asterisco rojo, sin `autocomplete` en nombre, email, teléfono o dirección. | `<label for>` visible en cada campo. `<fieldset>` + `<legend>` en grupos («Método de envío»). Obligatorio con `required` y el texto «(obligatorio)». **`autocomplete`** en los datos personales (WCAG 1.3.5). Errores asociados con `aria-describedby` y `aria-invalid="true"` (F6). |
| W12 | **`alt` que no sirve**: `alt="image"`, `alt="foto"`, `alt="IMG_2034.jpg"`, `alt="Imagen de…"`, el mismo texto que la leyenda de al lado, o iconos decorativos que se leen («estrella estrella estrella»). Imágenes con texto dentro. | El `alt` dice **lo que la imagen aporta en ese contexto** («Gráfica: ventas +20 % en marzo»), sin «imagen de». Decorativa: `alt=""`. Iconos SVG decorativos: `aria-hidden="true"`. El texto, como texto real, no dentro de una imagen. |
| W13 | **Contenido que se mueve o suena solo**: vídeos con `autoplay` y sonido, carruseles que avanzan solos sin botón de pausa, vídeos sin subtítulos, audios sin transcripción, animaciones que parpadean más de 3 veces por segundo. | Nada suena sin que el usuario lo pida (`autoplay` solo con `muted` y con controles). Lo que se mueve más de 5 s tiene **botón de pausa** (WCAG 2.2.2), mejor sin avance automático. **Subtítulos** en los vídeos y **transcripción** en los audios. Nada de destellos. |
| W14 | **Interacciones que exigen una habilidad concreta**: solo arrastrar y soltar (reordenar listas, deslizadores), solo gestos de varios dedos, CAPTCHA visual sin alternativa, verificación que pide memorizar o transcribir un código, sesiones que caducan sin aviso. | Cada arrastre con **alternativa de un clic** (botones «Subir»/«Bajar», campo numérico) (WCAG 2.5.7). Gestos complejos con alternativa simple. Inicio de sesión que permite **pegar y usar el gestor de contraseñas** o un enlace mágico (WCAG 3.3.8). Avisar antes de que caduque la sesión y permitir ampliarla. |
| W15 | **Tablas mal hechas**: tablas de datos hechas con `div` y CSS grid, o `<table>` sin `<th>`; tablas usadas para maquetar. | Datos tabulares en `<table>` con `<caption>`, `<th scope="col">`/`scope="row"`; en móvil, scroll horizontal dentro de un contenedor con foco. Nunca tablas para maquetar. |

## 🧪 Proceso

| # | Mala práctica | Lo correcto |
|---|---|---|
| W16 | **Dar la accesibilidad por hecha**: pedir «hazlo accesible», aceptar lo que sale, pasar Lighthouse y publicar. O la versión contraria: un *overlay* (L15). | Probar en cada cambio de UI: **solo con teclado** (¿se llega a todo, se ve el foco, se sale de cada modal?), **con un lector de pantalla** (NVDA o Narrador en Windows, VoiceOver en Mac e iOS, TalkBack en Android), con **zoom al 200 %** y a **320 px de ancho** sin scroll horizontal, y con axe o WAVE para lo automático. Añade **axe en los tests** (jest-axe, @axe-core/playwright) y `eslint-plugin-jsx-a11y` o el de tu framework. |

---

## Prompt útil

> Usa HTML nativo antes que ARIA. Cada control tiene nombre accesible; un `h1` y encabezados en orden; `<main>`, `<nav>` y enlace «Saltar al contenido»; `<html lang="es">` y `<title>` por página; modales con `<dialog>` y foco devuelto al cerrar; mensajes de estado en `role="status"`; widgets según la WAI-ARIA APG; `<label>` visible y `autocomplete` en los formularios. Después, recórrelo solo con el teclado y dime qué no funciona.

Ejecuta `python scripts/scan.py <ruta>`: los hallazgos W señalan lo que se puede detectar en el código (roles en `div`, `aria-hidden` en enfocables, botones de icono sin nombre, `tabindex` positivo, `lang` y `title` ausentes o de plantilla, encabezados desordenados, `alt` genéricos, `autoplay` con sonido, modales sin `Escape`…). El resto solo se ve probando.
