---
name: anti-bad-practice-ia
description: Diseña y revisa interfaces web y de apps para que no parezcan hechas por IA ("AI slop"). Úsala al crear, rediseñar o revisar una landing, web, dashboard o app (HTML, CSS, Tailwind, React, Vue, Svelte), al elegir colores, tipografía, layout o componentes, o cuando pidan "que no parezca hecho con IA", "quitar el look genérico", "revisar el diseño" o "anti slop". Incluye tendencias de IA en frontend (2026), antipatrones visuales, de estructura y funcionales, las buenas prácticas que los reemplazan, y un escáner de código.
license: MIT
compatibility: claude-code, opencode
---

# anti-bad-practice-ia: diseño web sin "AI slop"

Cuando el prompt es vago, los modelos usan el **diseño promedio**: degradado morado, Inter, hero centrado, tres tarjetas iguales y botones que no hacen nada. Esta skill sustituye esos valores por defecto con **decisiones explícitas** y termina con una revisión.

## Cuándo leer cada referencia

| Archivo | Léelo cuando… |
|---|---|
| [references/antipatrones.md](references/antipatrones.md) | Vayas a revisar UI existente o quieras saber qué evitar |
| [references/buenas-practicas.md](references/buenas-practicas.md) | Vayas a diseñar o construir UI (siempre antes de escribir código) |
| [references/tendencias.md](references/tendencias.md) | Pregunten por tendencias, generative UI, MCP o herramientas |
| [references/checklist.md](references/checklist.md) | Antes de dar por terminada cualquier UI |
| [references/fuentes.md](references/fuentes.md) | Necesites citar de dónde sale una regla |

## Flujo de trabajo

### 1. Dirección antes que código
Antes de escribir una línea de UI, decide y escribe (en `DESIGN.md` si el proyecto no tiene uno):
- **Para quién y para qué**: la acción principal de la pantalla y la emoción o tono (serio, cálido, técnico, editorial…).
- **2–3 referencias reales** del mismo sector (no "estilo Dribbble").
- **Tokens**: paleta (neutros + **un** acento), tipografía (máx. 2 familias + escala), espaciado (rejilla 4/8 px), radios, sombras, movimiento.

Si el proyecto ya tiene un sistema de diseño o tokens, **úsalos** y no inventes otros.

### 2. Construir solo con tokens
- Los componentes solo usan tokens **semánticos** (`--color-text`, `--color-accent`, `--space-4`), nunca valores sueltos (`p-[13px]`, `#7c3aed`).
- Elige el layout **según el contenido**, no por plantilla (ver «Estructura» en buenas-practicas.md).
- Diseña **todos los estados**: vacío, pocos datos, muchos datos, cargando, error y éxito.

### 3. Revisar antes de entregar
1. Ejecuta el escáner sobre los archivos tocados:
   ```bash
   python scripts/scan.py <ruta-del-proyecto-o-archivo>
   ```
   (La ruta del script es relativa a la carpeta de esta skill. `--json` para salida en JSON.)
2. Recorre [references/checklist.md](references/checklist.md). Corrige todo lo que falle o justifícalo por escrito.
3. Si puedes, abre la página en el navegador y prueba con teclado (Tab, Enter, Esc) y en móvil (375 px).

## Reglas rápidas (lo mínimo si no lees nada más)

**Visual**
- Un color de acento que salga de la marca o el contexto. Nada de degradado morado-azul por defecto ni texto con degradado.
- Máximo 2 tipografías, con contraste de peso real (400 frente a 700). Si usas Inter, combínala con una tipografía de títulos con carácter.
- Escala tipográfica fija (1.125 para interfaces densas, 1.25 o 1.333 para marketing). Líneas de texto de 45–75 caracteres.
- Un solo radio y una escala de elevación. Sombras solo para indicar capas. Sin glassmorphism decorativo.
- Un único set de iconos (Lucide, Phosphor…), del mismo tamaño y grosor. **Nunca emojis como iconos de interfaz.**
- Animación con función: 150–250 ms sobre `transform` y `opacity`, y respetar `prefers-reduced-motion`. Sin rebotes.

**Estructura**
- Primero el contenido: qué tiene que entender o hacer el usuario y en qué orden. Después la forma.
- Jerarquía con tamaño, posición y contraste. Una sola acción principal por pantalla.
- Nada de «hero centrado + 3 tarjetas iguales» por inercia. Usa bento, filas editoriales o imagen y texto alternados según el contenido. Las tarjetas iguales, solo para comparar (por ejemplo, precios).
- Nunca tarjetas dentro de tarjetas. Agrupa con espacio y alineación.
- El texto largo, alineado a la izquierda.

**Funcional**
- Cada elemento interactivo hace algo. `<a href>` para navegar y `<button>` para acciones. Nada de `href="#"`.
- Foco visible (`:focus-visible`). Todo se puede usar con teclado y el foco se gestiona en los modales.
- Contraste WCAG 2.2 AA (4.5:1 en texto), zonas táctiles de ≥ 44 px, `alt` en imágenes y `label` en los campos.
- Formularios con errores en línea, el foco en el primer error y botones con estado («Guardando…»).
- Esqueletos de carga con la forma del contenido final (sin saltos de layout).
- Ninguna pantalla sin salida: siempre hay un siguiente paso o una forma de volver.

## Cómo pedir las cosas (y cómo no)
- Pide lo que **sí** quieres («acento terracota #C2410C, títulos en Fraunces, filas editoriales con divisores»). Las listas largas de prohibiciones pueden salir al revés: el modelo acaba fijándose justo en eso.
- No cambies un cliché por otro. «Crema + terracota» y «todo monocromo» ya se han convertido en el nuevo look de IA si se aplican sin motivo.
