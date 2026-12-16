# Documentación generada por IA: malas prácticas y cómo corregirlas

La regla de fondo: **la documentación es una promesa sobre el código; si no se cumple, es peor que no tenerla.** La IA escribe documentación sin esfuerzo y con buen aspecto: un README con insignias, emojis y una lista de «✨ Features» que el proyecto no tiene; comandos de instalación que nunca se ejecutaron; un *docstring* por función que repite la firma; `IMPLEMENTATION_SUMMARY.md` y `FIXES_APPLIED.md` en la raíz después de cada sesión del agente; y adjetivos como «robusto», «escalable» y «listo para producción» que nadie ha medido. Quien la lee confía en ella, y ahí está el daño.

Esta guía amplía la familia **M** (mantenibilidad) de [codigo-antipatrones.md](codigo-antipatrones.md), que ya recoge M4 (comentarios que repiten el código o narran lo que hizo la IA) y M6 (marcadores y relleno). También enlaza con J2 (API sin contrato) de [diseno-apis.md](diseno-apis.md), A5 (instrucciones para agentes) de [agentes-ia.md](agentes-ia.md), L10–L12 (contenido inventado y licencias) de [legal.md](legal.md) y H1 (el `.env` fuera del repositorio y su `.env.example`) de [despliegue-ci.md](despliegue-ci.md).

## Lo que dicen los datos
- **Parece correcta, pero uno de cada cinco falla**: un estudio de 2024 (Kang, Milliken y Yoo) revisó a mano los comentarios de métodos Java generados por tres modelos. Incluso el mejor, GPT-4, **describía mal la intención o el comportamiento del código en alrededor de una quinta parte de sus comentarios**, y los métodos automáticos no distinguían los correctos de los incorrectos.
- **El problema del «casi»**: en la encuesta de Stack Overflow de 2025, el **66 %** de los desarrolladores señala como su mayor frustración las respuestas de la IA que están **«casi bien, pero no del todo»**, y el **46 %** desconfía de la exactitud de lo que generan (frente al 31 % del año anterior). En la documentación, el «casi» es justo lo que no se nota hasta que alguien sigue las instrucciones.

---

## 📄 README y guías

| # | Mala práctica | Lo correcto |
|---|---|---|
| M9 | **README de plantilla**: insignias de *build*, cobertura y descargas que no existen o no se actualizan, «✨ Features» con emojis y funciones que el proyecto no tiene, secciones vacías («Roadmap», «Contributing», «FAQ»), un índice para cinco párrafos. | **Lo que necesita quien llega**: qué es y para qué sirve (dos frases), cómo instalarlo y ejecutarlo, cómo probarlo, cómo configurarlo y dónde pedir ayuda. Solo insignias conectadas a algo real y solo funciones que existen. |
| M10 | **Instrucciones que nadie ha ejecutado**: comandos inventados (`npm run setup` que no está en `package.json`), versiones de Node o Python equivocadas, pasos que faltan (la base de datos, las migraciones, las variables de entorno), rutas de ficheros que no existen. | **Probar las instrucciones en limpio** (un contenedor, un *clone* nuevo, la CI), comandos copiados de `package.json`/`Makefile`/`pyproject`, versiones sacadas de `.nvmrc`/`engines`/`.python-version`, y un `.env.example` con todas las variables (H1). |
| M11 | **Afirmaciones que nadie ha medido**: «*blazingly fast*», «altamente escalable», «*production-ready*», «seguro», «99,9 % de disponibilidad», «cumple el RGPD», «cobertura del 100 %». | **Hechos comprobables o nada**: cifras con cómo se midieron, límites conocidos («probado hasta 10.000 usuarios», «sin soporte para Windows»), y el estado real («experimental», «en desarrollo»). |
| M12 | **Documentación duplicada y repartida**: el mismo contenido en README, `docs/`, la wiki, comentarios y el *prompt* del agente, cada copia distinta; o archivos `SUMMARY.md`, `IMPLEMENTATION_NOTES.md`, `CHANGES_MADE.md`, `FIX_REPORT.md` creados por el agente en cada sesión. | **Una fuente por tema** y enlaces desde el resto; los resúmenes del agente van en la descripción del PR o en el commit, **no en el repositorio**; borrar lo que sobra. |

## 💬 Comentarios y *docstrings*

| # | Mala práctica | Lo correcto |
|---|---|---|
| M13 | ***Docstrings* que repiten la firma**: `"""Gets the user. Args: user_id: The user id. Returns: The user."""` en cada función; JSDoc con `@param {string} name - The name` encima de un tipo de TypeScript que ya lo dice. | **Documentar lo que la firma no dice**: unidades, rangos, efectos secundarios, errores que lanza, por qué existe, ejemplos de uso; en funciones públicas y en lo no obvio, no en todas. Con tipos, sin repetir tipos en JSDoc. |
| M14 | **Comentarios que mienten**: el *docstring* dice que devuelve `None` y lanza, que acepta una lista y recibe un diccionario, parámetros que ya no existen (`@param` de un argumento borrado), un comentario que describe la versión anterior del código. | **Comentarios cerca del código y revisados con él** en el PR; ***linters*** que comprueban la documentación (`eslint-plugin-jsdoc` con `check-param-names`, `pydocstyle`/`ruff` con reglas `D`, `darglint`), y ejemplos en *doctests* que se ejecutan. |
| M15 | **Comentarios para el que lo pidió, no para el que lo lee**: `// Added error handling as requested`, `# Updated to use the new API`, `// FIX: this was broken before`, `// Changed from X to Y`, «As per your request» (M4). | **El historial va en git**: el comentario explica **por qué el código es así ahora** (una restricción, una decisión, un enlace a la incidencia), no qué se cambió ni quién lo pidió. |
| M16 | **Decoración en el código**: emojis en comentarios y logs (`// 🚀 Initialize app`, `console.log("✅ Success!")`), cabeceras de bloque con líneas de `=====`, mayúsculas («IMPORTANT!!!») y comentarios de sección en archivos de 50 líneas. | **Texto sobrio**: comentarios en el estilo del proyecto, logs estructurados sin emojis (O5), y estructura con funciones y archivos, no con banners. |

## 🔌 Documentación técnica

| # | Mala práctica | Lo correcto |
|---|---|---|
| M17 | **Documentación de la API escrita a mano**: un `API.md` con *endpoints*, campos y códigos que no coinciden con el código (J2), ejemplos de respuesta inventados. | **Generada del contrato o del código**: OpenAPI desde el *framework* o el esquema (FastAPI, `zod-openapi`, NestJS Swagger), TypeDoc/Sphinx/rustdoc desde el código, y ejemplos que se comprueban en los tests. |
| M18 | **Ejemplos de código que no funcionan**: fragmentos en el README o en `docs/` con *imports* que no existen, APIs inventadas (D4), versiones antiguas o pseudocódigo presentado como real. | **Ejemplos ejecutables**: sacados de ficheros que se compilan o de los tests (`examples/` en la CI, *doctests*, `mdx` con código importado), y comprobados al cambiar la API. |
| M19 | **Diagramas y arquitectura de fantasía**: diagramas Mermaid con servicios, colas y cachés que no existen, «arquitectura de microservicios» para un monolito, flujos que describen lo que la IA imaginó. | **Diagramas del sistema real**, pocos y en el repositorio (Mermaid o similar junto al código), revisados cuando cambia la arquitectura, o ninguno. |
| M20 | **Sin el porqué de las decisiones**: mucha documentación de qué hace el código y nada sobre por qué se eligió Postgres, por qué no se usa un ORM o por qué esa librería; el siguiente (o el agente) lo deshace. | **Registros de decisiones (ADR)** cortos en `docs/decisions/`: contexto, decisión, alternativas descartadas y consecuencias; enlazados desde el código cuando la decisión no es evidente. |

## 📦 Historial y proyecto

| # | Mala práctica | Lo correcto |
|---|---|---|
| M21 | **Mensajes de commit vacíos o inflados**: «Update files», «Fix bug», «Changes», o lo contrario, un párrafo de marketing de 30 líneas con emojis para cambiar una línea; un commit con diez cosas distintas (M8). | **Asunto corto en imperativo** que dice qué cambia, cuerpo con **el porqué** y lo que no es obvio, enlace a la incidencia, y un cambio lógico por commit (Conventional Commits si el proyecto lo usa). |
| M22 | ***Changelog* inventado o inexistente**: entradas que no corresponden a ningún cambio, versiones que no se publicaron, cambios que rompen sin avisar (J14), o nada. | ***Changelog* generado del historial** (Changesets, release-please, git-cliff, semantic-release) y revisado, con los **cambios que rompen** y la migración destacados. |
| M23 | **Licencia, autoría y contribución de copia**: `LICENSE` ausente o distinta de la de `package.json`, un `CONTRIBUTING.md` genérico con pasos que no aplican, un `CODE_OF_CONDUCT.md` que nadie mantiene, el *copyright* de otra persona (L11–L12). | **Una licencia elegida a propósito** y coherente en todos los sitios, guía de contribución con los pasos reales (cómo ejecutar tests y *linters*), y solo los ficheros de comunidad que el proyecto va a sostener. |
| M24 | **Documentación que nadie mantiene**: escrita una vez al generar el proyecto y nunca más; sin dueño; el agente la actualiza sin que nadie lo revise o no la actualiza nunca. | **Documentación en el mismo PR que el cambio** (una casilla en la plantilla del PR), **comprobaciones en CI** (enlaces rotos con `lychee`, ejemplos que compilan, OpenAPI sin diferencias), y una persona que la revisa como el código. |

---

## Prompt útil

> Escribe documentación solo con hechos comprobados en el repositorio: comandos copiados de `package.json`/`Makefile`, versiones de los ficheros de configuración, variables de `.env.example`. Sin insignias, emojis, secciones vacías ni adjetivos sin medir («robusto», «escalable», «listo para producción»). Comentarios solo para el porqué y lo no obvio; nada de «as requested» ni de historial de cambios en comentarios. *Docstrings* que añadan lo que la firma no dice. No crees archivos de resumen (`SUMMARY.md`, `CHANGES.md`): el resumen va en el PR. Documentación de API generada del contrato, ejemplos que se ejecutan y la documentación actualizada en el mismo cambio que el código.

Ejecuta `python scripts/scan.py <ruta>`: los hallazgos M9–M24 señalan lo que se puede detectar (README con muchas insignias o emojis, secciones vacías, comandos `npm run`/`yarn`/`pnpm` que no existen en `package.json`, adjetivos de marketing sin medir, archivos de resumen del agente en el repositorio, *docstrings* que solo repiten la firma, `@param` de parámetros que no existen, comentarios del tipo «as requested», «updated to» o «changed from», emojis en comentarios y logs, y la licencia de `LICENSE` distinta de la de `package.json`).
