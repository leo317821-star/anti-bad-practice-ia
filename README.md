# anti-bad-practice-ia

Skill para **Claude Code** y **OpenCode** que evita y corrige las malas prácticas típicas del código y el diseño generados por IA.

### Diseño (frontend)
- **Tendencias** de IA en el frontend (2026): vibe coding, generative UI, MCP, design-to-code, skills anti-slop.
- **Antipatrones** visuales, de estructura y funcionales (degradado morado, Inter en todo, hero + 3 tarjetas, `href="#"`, foco invisible…).
- **Buenas prácticas** que reemplazan cada antipatrón: tokens, tipografía, layout según el contenido, estados, accesibilidad WCAG 2.2 y Vercel Web Interface Guidelines. También responsive moderno (tipografía fluida, container queries, `dvh`), navegación, formularios, tablas, microcopy, modales y toasts, modo oscuro, idiomas, rendimiento (Core Web Vitals) y leyes de UX (Fitts, Hick, proximidad).

### Código (backend, APIs, scripts, tests, datos)
- **Antipatrones** respaldados por estudios: seguridad (Veracode: el 45 % de las tareas con vulnerabilidades del OWASP Top 10), paquetes inventados (*slopsquatting*), duplicación (GitClear: +81 %), *code smells*, excepciones tragadas, tests trucados o saltados (EvilGenie), consultas N+1, **rendimiento del backend** (EffiBench: el código de GPT-4 tardaba de media 3,12 veces más que el humano; event loop bloqueado, conexiones creadas en cada petición, trabajo pesado dentro de la petición, todo en memoria, escrituras una a una, consultas que no usan índices, caché sin límite, llamadas externas dentro de transacciones), **errores de lógica** (peticiones innecesarias, repetidas o en cascada al servidor, una por tecla o por elemento, condiciones de carrera, polling agresivo, doble envío, estado derivado, casos límite, dinero en float, zonas horarias, `forEach(async)`) y bucles de agente sin revisión humana.
- **Buenas prácticas** para corregir cada uno, basadas en OWASP y en prácticas de ingeniería habituales, más la configuración recomendada de repo y CI.

### Seguridad del frontend
- **Malas prácticas de seguridad en el cliente** y su corrección: XSS por HTML sin sanear, URLs `javascript:`, secretos en el bundle (`NEXT_PUBLIC_`, `VITE_`, `dangerouslyAllowBrowser`), Supabase sin RLS (CVE-2025-48757 de Lovable) y reglas de Firebase abiertas, tokens en `localStorage`, seguridad solo en la interfaz, redirecciones abiertas, CSRF, scripts de CDN sin SRI (polyfill.io, 2024), CSP, `postMessage`, `noopener` y *prototype pollution*. Con datos de Escape.tech (unas 5.600 apps *vibe-coded* analizadas).

### Accesibilidad
- **Malas prácticas de accesibilidad** típicas de la UI generada con IA y su corrección (WCAG 2.2 AA): `div` con `role` en vez de elementos nativos, ARIA rota (`aria-hidden` en enfocables, ids inexistentes), botones de solo icono sin nombre, encabezados desordenados, sin regiones ni «Saltar al contenido», `lang="en"` y `<title>` de plantilla, `tabindex` positivo, modales sin gestión del foco, cambios que no se anuncian, widgets a medida sin el patrón APG, `placeholder` como etiqueta, `alt` inútiles, `autoplay` con sonido, arrastrar sin alternativa y tablas sin `<th>`. Con datos del WebAIM Million 2026 (95,9 % de las páginas con fallos) y cómo probarlo de verdad.

### Rendimiento del frontend
- **Malas prácticas de rendimiento en el navegador** típicas del código generado con IA y su corrección: librerías pesadas para cosas pequeñas (moment, lodash entero, jQuery), imports de barril, todo en un *bundle*, `"use client"` en páginas enteras, scripts de terceros sin control y síncronos, renders innecesarios, listas sin virtualizar y con `key` de índice, trabajo pesado en el hilo principal (INP), *layout thrashing* y animaciones caras, fugas de memoria, GIF y vídeos enormes, fuentes de más, caché y compresión, y medir solo en el portátil. Con datos del Web Almanac (558 KB de JavaScript en la página móvil mediana).

### Testing del frontend
- **Malas prácticas en los tests de interfaz** generados con IA y su corrección (Testing Library, Vitest/Jest, Playwright, Cypress): selectores por clase, `nth-child` o XPath, probar la implementación (Enzyme, estado interno), `fireEvent`, esperas fijas (`waitForTimeout`), aserciones de Playwright sin `await`, tests que dependen unos de otros, reintentos que esconden la inestabilidad, reloj y red reales, mocks de `fetch` inventados, tests que no pueden fallar, *snapshots* gigantes, pirámide al revés, solo el caso perfecto, E2E con contraseñas y `.only` olvidados. Con datos de Google (16 % de tests inestables; 14 % de los grandes).

### Coste en la nube
- **Malas prácticas que disparan la factura** y su corrección, ampliando la familia H: recursos grandes por si acaso, escalado sin techo, sin presupuesto ni tope de gasto, tráfico que no hace falta, *serverless* usado como servidor, observabilidad que cuesta más que la app, bases de datos que escalan para tapar código lento, almacenamiento sin ciclo de vida, recursos sin dueño, servicios gestionados caros por defecto, CI que quema minutos, APIs de pago sin freno, precio de lista para todo, sin coste por unidad, entornos de pruebas idénticos a producción y nadie mirando la factura. Con el informe de Flexera (al 84 % le cuesta controlar el gasto) y la factura de 104.500 dólares de Netlify a una web estática.

### Documentación generada por IA
- **Malas prácticas en README, comentarios y documentación** y su corrección, ampliando la familia M: README de plantilla, instrucciones que nadie ha ejecutado, afirmaciones sin medir, documentación duplicada e informes del agente en el repositorio, *docstrings* que repiten la firma, comentarios que mienten o cuentan el historial, decoración con emojis, documentación de API escrita a mano, ejemplos que no funcionan, diagramas de fantasía, sin el porqué de las decisiones, commits vacíos o inflados, *changelog* inventado, licencia de copia y documentación que nadie mantiene. Con el estudio de Kang y otros (GPT-4 describe mal el código en uno de cada cinco comentarios) y la encuesta de Stack Overflow de 2025.

### Apps móviles
- **Malas prácticas en apps con React Native, Expo, Flutter o nativas** y su corrección (familia Z): secretos dentro de la app, *tokens* sin cifrar, tráfico HTTP permitido, enlaces profundos sin validar, WebView como puerta trasera, compilaciones con depuración, permisos de más, declaraciones de privacidad que no cuadran, suponer que siempre hay red, versiones viejas para siempre, ignorar el ciclo de vida, una web metida en una app, ignorar los ajustes del usuario, notificaciones mal hechas, listas que tumban la app y publicar a ciegas. Con el estudio de Cybernews (el 71 % de 156.000 apps de iOS tenía secretos en el código) y los rechazos de Apple y Google Play.

### Tiempo real
- **Malas prácticas con WebSocket, SSE y canales en vivo** y su corrección, ampliando la familia Y: WebSocket para todo, sin reconexión o reconectando en bucle, conexiones muertas sin latido, mensajes perdidos al reconectar, aceptar cualquier origen (*Cross-Site WebSocket Hijacking*), *tokens* en la URL y autenticación solo al conectar, fiarse de lo que dice el cliente, sin límites, salas en la memoria de un proceso, enviar todo a todos, sin contrapresión, orden y duplicados, conexiones que se fugan, actualizaciones optimistas sin vuelta atrás, despliegues que cortan a todos y falta de métricas. Con los casos de Gitpod, GPT Academic y Mailpit, y el fallo de la librería `ws`.

### Tareas en segundo plano
- **Malas prácticas con colas, *workers* y tareas programadas** y su corrección (familia Y): trabajo diferido sin cola, *cron* dentro del servidor web, ejecuciones que se solapan, encolar antes del `COMMIT`, tareas que no aguantan repetirse, reintentos sin criterio, fallos que desaparecen, mensajes envenenados, el objeto entero en el mensaje, tareas gigantes, cambios de formato con tareas en la cola, sin límites de concurrencia, sin *timeout* ni latido, *workers* que pierden tareas al apagarse, horarios mal pensados e infraestructura de más. Con la advertencia de Kubernetes (un CronJob puede ejecutarse dos veces o ninguna) y el caso de los emails duplicados de Adobe Commerce.

### Autenticación y cuentas
- **Malas prácticas en inicio de sesión, sesiones y cuentas** y su corrección, ampliando la familia S: autenticación casera, contraseñas mal guardadas o con reglas absurdas, sin límite contra la fuerza bruta, mensajes que revelan si la cuenta existe, JWT con secretos cortos o sin caducidad, sesiones que no se pueden cerrar, cookies sin protección y *session fixation*, sesiones eternas, recuperación de contraseña insegura, email sin verificar, segundo factor ausente, registro abierto sin querer, permisos comprobados solo en el *middleware*, roles mal modelados, contraseñas maestras y borrado de cuenta. Con los datos de Verizon (el 22 % de las brechas empieza con credenciales) y el caso de Base44.

### Bases de datos y modelado
- **Malas prácticas al diseñar el esquema** y su corrección, ampliando la familia P: sin claves foráneas, `NOT NULL`, `UNIQUE` ni `CHECK`, tipos equivocados (dinero en `FLOAT`, fechas en texto), una columna JSON para todo, datos duplicados sin control, nombres inconsistentes y sin `created_at`, borrados y `CASCADE` peligrosos, multiusuario sin `tenant_id` ni RLS, identificadores enumerables, el ORM cambiando el esquema en producción, stock y saldos sin operación atómica, consultas sin `statement_timeout` ni *pooler*, cambios fuera de las migraciones, *seeds* con contraseñas fijas, datos sensibles sin cifrar, la app como superusuario y elegir la base de datos por moda. Con los casos de Lovable (170 de 1.645 apps con la base de datos expuesta) y Moltbook.

### Trabajar con agentes de IA
- **Malas prácticas al usar agentes de código** (Claude Code, Cursor, Copilot, Codex) y su corrección, ampliando la familia A: sin instrucciones del proyecto o con unas malas, reglas y *skills* de terceros con instrucciones invisibles (*Rules File Backdoor*), tareas mal definidas, sesiones eternas, aprobarlo todo, secretos y datos reales al alcance del agente, MCP sin control (el caso del servidor MCP de GitHub), obedecer lo que lee, la misma IA escribe el código y los tests, leer el resumen y no el diff, diffs imposibles de revisar, sin punto de restauración, agentes que fusionan solos, medir por la sensación (METR: un 19 % más lentos creyendo ir un 20 % más rápido), delegar el entender y muchos agentes sin coordinación. Con el caso de Replit, que borró una base de datos de producción.

### Internacionalización
- **Malas prácticas al preparar una app para varios idiomas y países** y su corrección: textos escritos en el código, frases concatenadas, plurales con una «s», claves sin contexto, traducciones incompletas, números, monedas y fechas a mano, nombres y direcciones con forma de EE. UU., ordenar y comparar texto sin el idioma, `utf8` sin `mb4` y recortes que parten emojis, derecha a izquierda, fuentes de un solo alfabeto, banderas para elegir idioma, el idioma fuera de la URL o del servidor e internacionalizar al final. Con los datos de CSA Research sobre comprar en el idioma propio.

### Diseño de APIs
- **Malas prácticas al diseñar APIs** y su corrección: verbos en las rutas y `GET` que borra, API sin contrato, devolver el objeto entero de la base de datos, asignación masiva (`req.body` directo a la base de datos), formas inconsistentes, listados sin tope, sin límite de peticiones, operaciones largas en la petición, caché HTTP al revés, el usuario tomado de la petición (BOLA), *Server Actions* sin comprobar la sesión, credenciales en la URL, endpoints de depuración olvidados, cambios que rompen, escrituras que se pisan y la API como copia de la base de datos. Con el OWASP API Security Top 10 y los datos de Wallarm y Postman.

### Integraciones de terceros
- **Malas prácticas al conectar servicios externos** y su corrección: *webhooks* sin verificar la firma o que procesan dos veces, dar por pagado lo que dice el navegador, precios del cliente, cobros sin clave de idempotencia, OAuth sin `state` ni PKCE, redirecciones abiertas, `id_token` sin verificar, unir cuentas por email sin verificar, permisos de más, email sin SPF/DKIM/DMARC o que envía a cualquiera, *magic links* reutilizables, SSRF, integraciones frágiles, versiones de API sin fijar, claves de proveedor con todos los permisos, el SDK repartido por toda la app y subidas sin control. Con un escaneo de 2026 sobre *webhooks* de Stripe y un estudio de OAuth en 100 webs.

### Despliegue y CI/CD
- **Malas prácticas al construir y publicar** y su corrección: el `.env` en el repositorio, secretos en la imagen o en los logs de la CI, CI que no comprueba nada, acciones de terceros sin fijar por SHA (el caso `tj-actions`), inyección en GitHub Actions y `pull_request_target`, rama principal sin proteger, Dockerfile con `:latest`, root y `curl | sh`, artefactos que no son los que se probaron, despliegue manual sin vuelta atrás, migraciones que rompen el despliegue, entornos mezclados, infraestructura a clics, recursos abiertos a internet, dependencias sin actualizar y copias sin probar. Con los datos de GitGuardian sobre secretos filtrados.

### Errores y observabilidad
- **Malas prácticas de errores en producción** y su corrección: pantalla en blanco sin *error boundary*, errores que se escapan del servidor, trazas o mensajes internos enviados al usuario, `200` con `{ error }`, `console.log` como sistema de logs, logs de más o de menos, sin ID de petición, sin seguimiento de errores, alertas inútiles, *health checks* que mienten, tareas que fallan en silencio, fallos en cascada, apagado brusco, acciones sin auditoría, retención sin decidir y sin proceso ante incidentes.

### TypeScript y arquitectura del frontend
- **Malas prácticas de tipos y de organización** del frontend generado con IA y su corrección: `strict` desactivado e `ignoreBuildErrors`, mentir al compilador (`as`, `as unknown as`, `!`), datos externos sin validar, tipos duplicados, tipos vacíos y estados imposibles, errores sin tipo, tipos sobrecomplicados, componentes gigantes y duplicados con otro nombre, estado en el sitio equivocado o fuera de la URL, componentes definidos dentro de otros, estructura de carpetas sin criterio, CSS con `z-index: 9999` y `!important`, valores escritos en cualquier sitio y linter silenciado. Con un estudio de 2026 sobre cómo usan los agentes los tipos.

### Apps con un LLM dentro
- **Malas prácticas al integrar un LLM** (cualquier proveedor) y su corrección, según el OWASP Top 10 para LLM (2025): inyección de *prompts*, salida del modelo usada como HTML, código o SQL, agentes con demasiados permisos (la «trifecta letal»), SDK en el cliente y endpoints abiertos, consumo y gasto sin límites, datos sensibles al proveedor y a los logs, respuestas inventadas presentadas como hechos (el caso de Air Canada), JSON sin salida estructurada, fallos sin gestionar, *prompts* sin versionar, sin *evals*, modelos y APIs retirados, RAG sin filtro por usuario, MCP y modelos de terceros sin revisar, y sin observabilidad.

### SEO
- **Malas prácticas de SEO** típicas de las webs hechas con IA y su corrección: SPAs que llegan con el HTML vacío (Lovable, Bolt), `noindex` y `Disallow: /` olvidados, rutas con `#` y navegación con `onClick`, sin `sitemap.xml` ni `robots.txt`, *soft 404* y `meta refresh`, `canonical` repetido o en el dominio de *preview*, títulos y descripciones de plantilla, Open Graph roto, JSON-LD inventado, URLs e imágenes sin sentido, contenido generado a escala (política de spam de Google de 2024), trucos de palabras clave y `hreflang` mal escrito.

### Privacidad técnica
- **Malas prácticas en lo que el código hace con los datos personales** y su corrección, ampliando la familia L: pedir datos de más, datos sensibles tratados como cualquier otro, *fingerprinting* y *hashes* de email, datos personales en la URL, en los píxeles y en la analítica, *session replay* y Sentry que lo graban todo, datos a servicios de IA sin contrato, proveedores sin inventario, datos personales en el navegador, datos de producción en todas partes, seudonimizar y llamarlo anónimo, guardar para siempre, borrado que no borra, sin exportación de datos, consentimiento que no se puede demostrar y privacidad como trámite final. Con el caso del píxel de Meta en 33 de los 100 mejores hospitales de EE. UU. y las multas de la FTC a BetterHelp y GoodRx.

### Legal (webs y apps)
- **Malas prácticas legales** típicas de las webs hechas con IA y cómo corregirlas: rastreadores antes del consentimiento, avisos de cookies con patrones oscuros (CNIL), Google Fonts y vídeos incrustados que envían la IP (sentencia de Múnich), casillas premarcadas (*Planet49*), falta de política de privacidad o aviso legal (RGPD, LSSI), reseñas falsas (norma de la FTC de 2024), licencias de imágenes y código, Reglamento de IA (art. 50) y accesibilidad como obligación legal (Ley de Accesibilidad Europea, ADA, *overlays*). No es asesoría jurídica.

### Para ambos
- **Checklist** de revisión final (UI y código).
- **Escáner** (`scan.py`, Python sin dependencias) para HTML/CSS/JS/TS/Vue/Svelte/Astro y Python, Go, Java, Kotlin, PHP, Ruby, C#, Rust, SQL, shell y archivos de configuración. Detecta secretos, inyección SQL, `eval`/shell, deserialización insegura, TLS desactivado, hashes débiles, CORS abierto, datos sensibles en logs, excepciones tragadas, peticiones sin timeout, tests saltados, versiones sin fijar o sin lockfile, **seguridad del frontend** (`innerHTML`/`dangerouslySetInnerHTML`/`v-html` sin sanear, secretos en variables públicas, `service_role` y `dangerouslyAllowBrowser` en el cliente, tablas de Supabase sin RLS, reglas de Firebase abiertas, tokens en `localStorage`, redirecciones abiertas, `postMessage` sin origen, polyfill.io y CDN sin SRI, CSP con `unsafe-eval` o ausente, `target="_blank"` sin `noopener`), **accesibilidad** (`div` con `role="button"`, `aria-hidden` en enfocables, ARIA que apunta a ids inexistentes, botones y enlaces sin nombre, `tabindex` positivo, `<html>` sin `lang` o con `lang="en"` en una web en español, `<title>` de plantilla, varios `<h1>` y saltos de encabezado, sin `<main>` ni enlace de salto, diálogos sin `Escape`, `placeholder` como etiqueta, `alt` genéricos, vídeo con sonido automático, carruseles automáticos y tablas sin `<th>`), **SEO** (SPA con el HTML vacío, `noindex` en la página o en `X-Robots-Tag`, `robots.txt` que bloquea todo o sin `Sitemap:`, falta de sitemap, `HashRouter` y navegación con `onClick`, `meta refresh`, `canonical` relativo, repetido o en un dominio de *preview*, títulos repetidos, largos o de plantilla, descripciones ausentes, Open Graph ausente o con imagen relativa, JSON-LD inválido o con reseñas, `meta keywords` y `hreflang` inválido), **rendimiento del frontend** (moment, lodash entero y jQuery, `import *` de librerías de iconos, `"use client"` en páginas y layouts, scripts síncronos en el `<head>`, demasiados dominios de terceros, `@import` remotos, React de desarrollo, `key` de índice o aleatoria, transiciones sobre propiedades de layout, `scroll` sin `passive`, listeners e intervalos sin limpiar, GIF, *base64* grandes, Font Awesome completo y Google Fonts con demasiados pesos), **testing del frontend** (`.only` y `fit`, `waitForTimeout` y esperas con `setTimeout`, aserciones de Playwright y `userEvent` sin `await`, `fireEvent`, `waitFor` vacío o con `getBy`, selectores por clase, `nth-child` o XPath, Enzyme, `fetch` mockeado a mano, tests sin aserciones o con `toBeTruthy()`, *snapshots* de páginas enteras, `retries` altos, `playwright.config` sin `forbidOnly`, contraseñas en los tests y falta de pruebas de accesibilidad), **apps con LLM** (SDK de LLM en el cliente, texto externo en el mensaje de sistema, salida del modelo en `eval`, comandos, SQL o `innerHTML`, `JSON.parse` de la respuesta sin salida estructurada, llamadas sin límite de tokens, bucles de agente sin máximo de pasos, falta de *rate limit*, motivo de fin sin comprobar, *prompts* en los logs, modelos y APIs retirados, búsquedas vectoriales sin filtro, `torch.load` sin `weights_only`, `trust_remote_code=True` y falta de *evals*), **coste en la nube** (Terraform de AWS o Google Cloud sin presupuesto, grupos de logs sin retención, *buckets* versionados sin ciclo de vida, instancias de 4xlarge o más, NAT Gateways, *autoscaling* con máximos altos, recursos sin etiquetas, funciones de 10 minutos o más, *crons* cada minuto, `LOG_LEVEL=debug` en producción, y *workflows* sin `concurrency`, sin caché o con *runners* grandes), **documentación** (README con muchas insignias, emojis en los títulos o secciones vacías, comandos `npm run`/`pnpm` que no están en `package.json`, adjetivos sin medir, archivos `*SUMMARY*.md` del agente, *docstrings* que repiten el nombre, `@param` y `Args:` de parámetros que no existen, tipos repetidos en JSDoc, comentarios con el historial del cambio, emojis en comentarios y logs, y `LICENSE` distinta de `package.json`), **apps móviles** (secretos en `EXPO_PUBLIC_*`, `app.json` o `Info.plist`, *tokens* en `AsyncStorage` o `SharedPreferences`, `NSAllowsArbitraryLoads`, `usesCleartextTraffic`, `debuggable` y `allowBackup`, WebView abierta o con acceso a ficheros, permisos sensibles de Android y ubicación «siempre», tamaño de texto desactivado, `ScrollView` con `.map()`, contraseñas de firma escritas y *keystores* en el repositorio), **privacidad técnica** (emails, teléfonos o DNI en parámetros de la URL, `fbq`/`gtag` con email o teléfono, datos personales en eventos de analítica, `sendDefaultPii: true`, *session replay* sin enmascarar, `Referrer-Policy: unsafe-url`, datos personales en `localStorage`, geolocalización de alta precisión, librerías de *fingerprinting* y campos de DNI, fecha de nacimiento o salud en formularios), **tiempo real** (servidores WebSocket sin comprobar el origen, `cors: { origin: "*" }` en Socket.IO, *tokens* en la URL del WebSocket, `socket.join` con la sala del cliente, el `userId` tomado del mensaje, `maxHttpBufferSize`/`maxPayload` enormes, salas en un `Map` sin adaptador, `io.emit` a todos, `new WebSocket` sin reconexión y conexiones en `useEffect` sin limpieza), **tareas en segundo plano** (`setTimeout` de minutos y `setInterval`/`node-cron` en el servidor web, hilos o tareas sueltas en los manejadores de Python, CronJob sin `concurrencyPolicy`, reintentos excesivos, infinitos o sin espera, `removeOnFail: true`, Celery sin `acks_late`, el objeto entero en la tarea y encolar dentro de `transaction.atomic()`), **autenticación** (contraseñas comparadas con `===` o con un texto fijo, `bcrypt` de coste bajo, campos de contraseña con `maxlength` corto o sin poder pegar, mensajes que revelan si la cuenta existe, JWT con secreto corto, con valor por defecto, sin caducidad o de días, cookies de sesión sin `httpOnly`, *tokens* de recuperación predecibles, enlaces construidos con la cabecera `Host` y el rol tomado de la petición), **bases de datos** (columnas `_id` sin clave foránea, email sin `UNIQUE`, `relationMode = "prisma"`, dinero en `FLOAT`/`Float`, fechas en texto, tablas `user`/`order`, demasiados campos JSON, `CASCADE` en facturas o pagos, modelos sin `createdAt`, email como clave primaria, `synchronize: true`, `sync({ alter/force })`, `db push` en despliegue, `--accept-data-loss`, stock o saldo calculados en la aplicación, contraseñas fijas en los *seeds* y conexiones como `postgres`/`root`), **agentes de IA** (proyectos sin `AGENTS.md`/`CLAUDE.md`, instrucciones de más de 500 líneas o en archivos que no se enlazan, caracteres Unicode invisibles en instrucciones, reglas y *skills*, `bypassPermissions`, `Bash(*)` y aprobación automática, `.env` legible por el agente, `--dangerously-skip-permissions` en *scripts* o CI, servidores MCP sin versión o con *tokens* escritos, y agentes en CI que cualquiera puede activar o que fusionan PRs), **internacionalización** (textos sin traducir en proyectos con i18n, `t()` concatenado, plurales con `=== 1 ?`, monedas concatenadas, `toLocaleString()` sin idioma, `getMonth() + 1`, ordenar con `<`/`>`, `utf8` sin `mb4`, recortes con `slice(0, n) + "…"`, nombres con `[A-Za-z]`, árabe o hebreo sin `dir="rtl"` y banderas en el selector de idioma), **diseño de APIs** (verbos en las rutas, `GET` que borra, `fields = "__all__"`, `findMany` sin `select` devuelto tal cual, `req.body` o `**request.json` directos a la base de datos, `Object.assign(x, req.body)`, `$guarded = []`, `limit` u orden de la petición sin tope, cuerpos de más de 10 MB, sin límite de peticiones, GraphQL sin límites, `userId` de la petición, *Server Actions* que escriben sin sesión, credenciales en la URL, `introspection: true` y rutas `/debug`), **integraciones** (*webhooks* de pago sin verificar la firma, firmas comparadas con `===`, importes de la petición, cobros sin clave de idempotencia, OAuth sin `state` ni PKCE, redirecciones abiertas, `jwt.decode` sin verificar, `allowDangerousEmailAccountLinking`, destinatario o HTML del email desde la petición, SMTP de Gmail, `fetch`/`requests` a una URL de la petición, Stripe sin `apiVersion` y nombres de archivo del usuario como ruta), **despliegue y CI/CD** (`.env` sin ignorar o con claves en `.env.example`, secretos en `ENV`/`ARG` o impresos en la CI, claves de nube fijas, proyectos sin CI, comprobaciones con `continue-on-error` o `|| true`, acciones sin fijar por SHA, `write-all` o sin `permissions`, `${{ github.event.* }}` en `run`, `pull_request_target` con *checkout* del PR, `npm install`, `FROM` sin versión, contenedores como root, `COPY . .` sin `.dockerignore`, `curl | sh`, bases de datos publicadas en `docker-compose`, `public-read`, `0.0.0.0/0` e IAM con `*` en Terraform, y sin Dependabot ni Renovate), **errores y observabilidad** (React sin *error boundary* o Next.js sin `error.tsx`, Express sin *middleware* de errores, `uncaughtException` que no termina el proceso, `err.stack`/`err.message` o `str(e)` enviados al cliente, `200` con error, `sendDefaultPii`, demasiados `console.log`, *backend* sin *logger* estructurado, sin ID de petición, sin seguimiento de errores, sin *health check* y sin `SIGTERM`), **TypeScript y arquitectura** (`strict: false` o sin `strict`, `ignoreBuildErrors`, `as unknown as`, demasiados `!`, `res.json()` y `JSON.parse` con `as`, `process.env.X!`, `Function`, `{}` y `Record<string, any>`, `catch (e: any)`, `throw "texto"`, componentes de más de 400 líneas o con muchos `useState`, componentes duplicados, componentes definidos dentro de otros, `../../../../`, `z-index` enormes, `!important` en exceso, `localhost` en el código, `eslint-disable` de archivos o de `exhaustive-deps` y proyectos sin linter), **rendimiento del backend** (`readFileSync`/`hashSync` en handlers, `time.sleep` o `requests` en `async def`, conexiones creadas dentro de funciones, escrituras en bucles, `LIKE '%…'`, `ORDER BY RAND()`, funciones sobre columnas en el `WHERE`, `fetchall()`, regex con riesgo de ReDoS, `lru_cache` sin límite), **errores de lógica** (`useEffect` con petición sin dependencias o sin cancelar, `await` en bucles y en cascada, petición en cada tecla sin *debounce*, una petición por elemento, polling frecuente, `fetch` sin `res.ok`, estado derivado en efectos, `forEach(async)`, `==`, dinero en float y fechas sin zona), **riesgos legales** (rastreadores sin gestor de consentimiento, Google Fonts, YouTube y Maps incrustados, casillas de consentimiento premarcadas, *overlays* de accesibilidad, testimonios de relleno y falta de política de privacidad o aviso legal), **código muerto** (imports, funciones y clases sin usar en Python, JS/TS y PHP, y código inalcanzable en Python), y los antipatrones de UI, incluido el **contraste** de texto (4.5:1) y del anillo de foco (3:1) calculado desde tu CSS y sus variables, las animaciones decorativas en `:hover`, el zoom bloqueado, el texto diminuto, `100vw` y `100vh`, los textos de enlace genéricos («Haz clic aquí»), `confirm()`/`alert()` y el rendimiento (imagen principal con `lazy`, sin `srcset`, fuentes sin `font-display`).

```
skills/anti-bad-practice-ia/
├── SKILL.md                         # flujo de trabajo (código y UI) + reglas rápidas
├── references/
│   ├── tendencias.md
│   ├── antipatrones.md              # UI
│   ├── buenas-practicas.md          # UI
│   ├── codigo-antipatrones.md       # backend, tests, datos, dependencias, proceso
│   ├── codigo-buenas-practicas.md
│   ├── seguridad-frontend.md        # XSS, secretos en el cliente, RLS, tokens, CSP, terceros
│   ├── accesibilidad.md             # semántica, ARIA, teclado, foco, formularios, multimedia, pruebas
│   ├── seo.md                       # renderizado, indexación, metadatos, URLs, JSON-LD, contenido, idiomas
│   ├── rendimiento-frontend.md      # bundle, dependencias, renders, hilo principal, memoria, medios, caché
│   ├── testing-frontend.md          # selectores, esperas, await, mocks de red, tests inestables, E2E
│   ├── apps-llm.md                  # prompt injection, salida del modelo, agentes, límites, datos, RAG, evals
│   ├── agentes-ia.md                # AGENTS.md, reglas de terceros, permisos, MCP, revisar el diff, CI
│   ├── bases-de-datos.md            # esquema, restricciones, tipos, multiusuario, ORM, concurrencia, seeds, roles
│   ├── autenticacion.md             # login, contraseñas, JWT y sesiones, recuperación, 2FA, registro, roles
│   ├── tareas-segundo-plano.md      # colas, cron, idempotencia, reintentos, fallidos, lotes, workers
│   ├── tiempo-real.md               # WebSocket, SSE, reconexión, origen, autenticación, réplicas, contrapresión
│   ├── typescript-arquitectura.md   # strict, aserciones, validación, componentes, estado, carpetas, CSS, linter
│   ├── errores-observabilidad.md    # error boundaries, errores de API, logs, trazas, alertas, health checks, incidentes
│   ├── despliegue-ci.md             # secretos, CI, GitHub Actions, Docker, despliegue, migraciones, infraestructura
│   ├── coste-nube.md                # presupuestos, tamaño, escalado, tráfico, logs, almacenamiento, etiquetas, CI
│   ├── integraciones.md             # pagos, webhooks, OAuth, email, SSRF, APIs externas, subidas
│   ├── diseno-apis.md               # rutas, contrato, asignación masiva, límites, BOLA, Server Actions, versionado
│   ├── internacionalizacion.md      # textos, plurales, formatos, nombres, ordenación, UTF-8, RTL, idioma en la URL
│   ├── legal.md                     # privacidad, cookies, aviso legal, reseñas, licencias, IA, accesibilidad
│   ├── privacidad-tecnica.md        # minimización, URLs, píxeles, session replay, IA, retención, borrado, exportación
│   ├── apps-moviles.md              # secretos, almacenamiento seguro, ATS, enlaces, WebView, permisos, sin red, tiendas
│   ├── documentacion.md             # README, instrucciones, comentarios, docstrings, API, ejemplos, ADR, commits, licencia
│   ├── checklist.md
│   └── fuentes.md
└── scripts/scan.py
```

## Instalación

Clona el repo:

```bash
git clone https://github.com/leo317821-star/anti-bad-practice-ia.git
```

### Claude Code

Global (todos los proyectos):

```bash
# macOS / Linux
cp -r anti-bad-practice-ia/skills/anti-bad-practice-ia ~/.claude/skills/
```
```powershell
# Windows (PowerShell)
Copy-Item -Recurse anti-bad-practice-ia\skills\anti-bad-practice-ia "$HOME\.claude\skills\"
```

Solo un proyecto: copia la carpeta a `.claude/skills/anti-bad-practice-ia/` dentro del proyecto.

### OpenCode

OpenCode también lee `~/.claude/skills/`, así que con la instalación de Claude Code ya basta. Si prefieres su carpeta propia:

```bash
# macOS / Linux
cp -r anti-bad-practice-ia/skills/anti-bad-practice-ia ~/.config/opencode/skills/
```
```powershell
# Windows (PowerShell)
Copy-Item -Recurse anti-bad-practice-ia\skills\anti-bad-practice-ia "$HOME\.config\opencode\skills\"
```

Solo un proyecto: `.opencode/skills/anti-bad-practice-ia/`.

## Uso

La skill se activa sola al diseñar o revisar UI y al escribir o revisar código generado con IA. También puedes pedirla: *«usa anti-bad-practice-ia para revisar esta API»*.

Para ignorar una línea concreta en el escáner, añade el comentario `anti-slop: ignore`.

Escáner (requiere Python 3.8+):

```bash
python skills/anti-bad-practice-ia/scripts/scan.py ./src           # informe legible
python skills/anti-bad-practice-ia/scripts/scan.py ./src --json    # JSON
python skills/anti-bad-practice-ia/scripts/scan.py ./src --min alta
```

Devuelve el código de salida `1` si encuentra hallazgos de severidad **alta**, así que puedes usarlo en CI. Las reglas son heurísticas: cada hallazgo es algo que revisar, no un error seguro.

Escanea el proyecto entero, no un solo archivo: el detector de código muerto busca las referencias en todos los archivos escaneados. Es conservador: si un nombre aparece en cualquier otro sitio (otro archivo, el HTML, un comentario), cuenta como usado. No marca funciones exportadas ni con decoradores, porque suelen ser API pública o las llama un framework.

## Fuentes

Investigación de diciembre de 2026 en Wikipedia, GitHub, Hacker News, DEV, Smashing Magazine, las guías de Vercel y W3C. Lista completa en [`references/fuentes.md`](skills/anti-bad-practice-ia/references/fuentes.md). Reddit no fue accesible durante la investigación.

## Licencia

MIT
