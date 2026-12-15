# Checklist de revisión final

Repásala antes de dar por terminada cualquier UI. Corrige cada casilla que falle o justifícala por escrito.

## Dirección
- [ ] Existe `DESIGN.md` (o un sistema equivalente) con tokens, tono y referencias reales.
- [ ] La pantalla tiene **una** acción principal clara.

## Visual
- [ ] Un solo color de acento. Ni degradados morados ni texto con degradado sin motivo.
- [ ] Máximo 2 familias tipográficas, con una escala fija y contraste de peso real.
- [ ] Líneas de texto ≤ 75 caracteres e interlineado del cuerpo de ~1.5.
- [ ] Un solo radio y sombras solo para indicar capas.
- [ ] Un único set de iconos, sin emojis como iconos.
- [ ] Ningún valor suelto: todo sale de los tokens.
- [ ] Las animaciones tienen función, duran ≤ 250 ms y respetan `prefers-reduced-motion`.

## Estructura
- [ ] El layout se eligió según el contenido (no «hero + 3 tarjetas» por inercia).
- [ ] No hay tarjetas dentro de tarjetas.
- [ ] El texto largo está alineado a la izquierda.
- [ ] Al entrecerrar los ojos se ve la jerarquía.
- [ ] No hay contenido de relleno inventado (testimonios, logos, cifras).

## Funcional
- [ ] Ningún `href="#"`, `onClick` vacío ni `<div>` clicable.
- [ ] Están los estados de vacío, carga (esqueleto), error y éxito.
- [ ] Ninguna pantalla sin salida.
- [ ] Todo se puede usar con teclado, con el foco visible y gestionado en los modales.
- [ ] Contraste AA, `alt` en imágenes, `label` en campos y encabezados en orden.
- [ ] Los formularios tienen errores en línea, el foco en el primer error y el botón con estado de envío.
- [ ] Probado a 375 px, con zonas táctiles de ≥ 44 px.
- [ ] `python scripts/scan.py <ruta>` sin hallazgos de severidad **alta**.
