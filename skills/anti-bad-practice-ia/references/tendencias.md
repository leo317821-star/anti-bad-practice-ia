# Tendencias de IA en el frontend (finales de 2026)

Muchas fuentes son de proveedores o listas recopiladas por la comunidad: tómalas como indicios, no como datos verificados. Las cifras de estrellas son aproximadas.

## 1. Vibe coding
- Consiste en pedirle a un modelo lo que quieres y dejar que escriba o edite el código.
- Andrej Karpathy acuñó el término en febrero de 2025, y Collins lo eligió palabra del año 2025 (Wikipedia).
- Críticas: el código es difícil de mantener, nadie se hace responsable de él y aparecen más vulnerabilidades. En diseño, además, **todos los sitios convergen en el mismo estilo** (estudio de la Universidad de Washington).

## 2. Generative UI
- El agente elige o construye partes de la interfaz **en tiempo de ejecución**.
- Hay especificaciones estándar: A2UI, Open-JSON-UI, MCP Apps y **OpenUI**. Con ellas el modelo devuelve un árbol de componentes estructurado, no HTML suelto.
- Tres niveles de libertad:
  - **Estático:** el agente elige un componente predefinido y lo rellena.
  - **Declarativo:** el agente entrega una especificación estructurada y el frontend la dibuja.
  - **Abierto:** el agente genera casi todo. Es lo más flexible, pero lo menos consistente y seguro.
- Recomendación: empieza por el nivel estático o el declarativo, usando tus propios componentes y tokens.

## 3. MCP como capa de conexión
- Figma, Miro, Pencil, Paper y MagicPattern ya ofrecen servidores MCP.
- El paso de diseño a código lo hacen agentes que leen tokens y componentes reales, y las personas revisan en puntos de control.

## 4. Del diseño o la captura de pantalla al código
- **screenshot-to-code** (~81k ⭐): convierte capturas en HTML, Tailwind, React o Vue.
- **Onlook** (~27k ⭐): diseñas en el navegador y un agente escribe el código.
- **OpenKombai**: lo mismo, con modelos locales.
- Advertencia común: el código generado suele necesitar refactorizarse para escalar.

## 5. La base por defecto: shadcn/ui + Tailwind + React
- shadcn/ui (~127k ⭐) es la librería que casi todos los generadores usan. **Por eso sin personalizar se parece a todo lo demás.** Cambia su tema por tus tokens.

## 6. Skills y herramientas contra el «AI slop»
- La skill **frontend-design** de Anthropic, **UI UX Pro Max**, **anti-ui-slop**, **avoid-ai-design** (con escáner), **Hallmark** (57 comprobaciones) y **ux-skill**.
- Las **Web Interface Guidelines** de Vercel se han convertido en una checklist que muchos agentes usan para revisar.
- Patrón común en todas: tokens y `DESIGN.md` antes de generar, y una revisión obligatoria al terminar.

## 7. Lo que opinan los desarrolladores (Hacker News y DEV)
- Hay rechazo al estilo de la IA: degradados morados, modo oscuro, colores muy saturados y titulares enormes.
- Según esos hilos, sale así cuando el prompt es vago. La solución que proponen es dar una dirección concreta (por ejemplo, «sigue las guías de diseño de Apple») o un sistema de diseño propio.
- Los diseñadores son más escépticos con la IA que los desarrolladores.
- El diseño «pixel-perfect» ya no diferencia un producto: lo que lo diferencia es la estrategia, el contenido y que funcione.

> No se incluyen opiniones de Reddit: Reddit no fue accesible durante la investigación.
