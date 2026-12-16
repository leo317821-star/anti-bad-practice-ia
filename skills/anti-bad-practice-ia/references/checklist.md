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
- [ ] Texto en `rem` (fluido con `clamp()` donde haga falta), cuerpo ≥ 16 px y nada < 12 px. Títulos con `text-wrap: balance`.
- [ ] Ningún estado se indica solo con color (también icono o texto). Cifras con `tabular-nums`.
- [ ] El texto sobre fotos se lee en la zona más clara. El modo oscuro tiene `color-scheme`.

## Estructura
- [ ] El layout se eligió según el contenido (no «hero + 3 tarjetas» por inercia).
- [ ] No hay tarjetas dentro de tarjetas.
- [ ] El texto largo está alineado a la izquierda.
- [ ] Al entrecerrar los ojos se ve la jerarquía.
- [ ] No hay contenido de relleno inventado (testimonios, logos, cifras).
- [ ] Layout intrínseco o con container queries; nada de `100vh` sin `dvh`/`svh`.
- [ ] Navegación visible en escritorio, con pocas opciones y la página actual marcada.
- [ ] Espaciado por proximidad: poco dentro de un grupo y más entre grupos.
- [ ] Formularios en una columna con labels visibles encima; tablas de datos en `<table>`.
- [ ] Propiedades lógicas y margen para textos más largos al traducir.

## Funcional
- [ ] Ningún `href="#"`, `onClick` vacío ni `<div>` clicable.
- [ ] Están los estados de vacío, carga (esqueleto), error y éxito.
- [ ] Ninguna pantalla sin salida.
- [ ] Todo se puede usar con teclado, con el foco visible y gestionado en los modales.
- [ ] Contraste AA, `alt` en imágenes, `label` en campos y encabezados en orden.
- [ ] Los formularios tienen errores en línea, el foco en el primer error y el botón con estado de envío.
- [ ] Probado a 375 px (y a 320 px sin scroll horizontal), con zonas táctiles de ≥ 44 px y el zoom permitido.
- [ ] Modales solo cuando hace falta interrumpir; errores en contexto, no en toasts.
- [ ] Botones con verbo + objeto, enlaces que dicen adónde llevan y errores que explican cómo arreglarlos.
- [ ] Lo que aparece con hover también aparece con foco y toque.
- [ ] Core Web Vitals: LCP ≤ 2,5 s, INP ≤ 200 ms, CLS ≤ 0,1. La imagen principal sin `lazy` y con `fetchpriority="high"`, `srcset` en las imágenes y `font-display: swap`.
- [ ] `python scripts/scan.py <ruta>` sin hallazgos de severidad **alta**.

## Código (fuera del frontend)
Detalle en [codigo-antipatrones.md](codigo-antipatrones.md) y [codigo-buenas-practicas.md](codigo-buenas-practicas.md).

**Seguridad**
- [ ] No hay secretos en el código; todo sale de variables de entorno o de un gestor de secretos.
- [ ] Todas las consultas son parametrizadas; no hay SQL concatenado.
- [ ] Ni `eval` ni `exec`, ni `shell=True` con datos externos; tampoco deserialización insegura.
- [ ] TLS verificado; criptografía adecuada (argon2id/bcrypt, generador criptográfico para tokens).
- [ ] Las entradas se validan con un esquema en el servidor.
- [ ] Cada endpoint comprueba la autorización sobre el recurso, no solo la sesión.
- [ ] Sin datos sensibles en logs ni trazas devueltas al cliente; CORS y `DEBUG` correctos.

**Dependencias**
- [ ] Cada paquete nuevo existe, es legítimo y hace falta.
- [ ] Hay lockfile subido al repo y las versiones están fijadas.

**Mantenibilidad**
- [ ] Se reutiliza lo que ya existía; no hay duplicación nueva.
- [ ] No hay abstracciones sin un uso real, ni código muerto, ni placeholders.
- [ ] Los comentarios explican el porqué, no el qué; no narran la conversación con la IA.
- [ ] Sin `any` ni `ignore` injustificados; se siguen las convenciones del repo.
- [ ] El diff es pequeño y trata un solo tema.

**Errores**
- [ ] No hay excepciones tragadas ni valores de reserva silenciosos.
- [ ] Toda llamada externa tiene timeout, y los reintentos tienen límite y backoff.
- [ ] Los mensajes de error tienen contexto y conservan la causa original.

**Tests**
- [ ] Los tests prueban el comportamiento, con aserciones concretas que fallarían si se rompe la lógica.
- [ ] No se modificaron, saltaron ni borraron tests para que pasaran.
- [ ] Hay tests de errores, límites y permisos.

**Datos**
- [ ] No hay consultas N+1; los listados están paginados y tienen índices.
- [ ] **Rendimiento del backend**: nada síncrono que bloquee en handlers ni en `async def`; un pool de conexiones creado al arrancar; trabajo pesado en colas.
- [ ] Sin cargar todo en memoria (streaming o paginación), escrituras por lotes, solo las columnas necesarias y consultas que usan índices (`EXPLAIN`).
- [ ] Caché con caducidad donde haga falta; ninguna llamada externa dentro de una transacción; servicios independientes en paralelo.
- [ ] Medido: objetivo de latencia (p. ej. p95 < 300 ms), profiler y prueba de carga.
- [ ] **Lógica y peticiones**: en la pestaña Red, cada pantalla y cada acción hace solo las peticiones necesarias (sin repeticiones, sin cascadas, sin una por tecla ni una por elemento).
- [ ] Las peticiones de los efectos se cancelan al cambiar o desmontar; `res.ok` se comprueba y la respuesta se valida.
- [ ] Los envíos no se pueden duplicar (botón deshabilitado y clave de idempotencia en el servidor).
- [ ] Nada de estado derivado guardado aparte ni lógica de eventos en efectos.
- [ ] Casos límite probados: vacío, nulo, 0, último elemento, última página.
- [ ] Dinero en céntimos o decimal; fechas en UTC con zona explícita; precios y permisos los decide el servidor.
- [ ] `===` y `??`; ningún `forEach(async)` ni promesas sueltas.
- [ ] Las migraciones son reversibles y las escrituras relacionadas van en transacción.

**Proceso**
- [ ] Ejecuté los tests, el linter y el comprobador de tipos antes de decir que funciona.
- [ ] Una persona revisó y entiende el cambio.
- [ ] `python scripts/scan.py <ruta>` no da hallazgos de severidad **alta**.

## Seguridad del frontend
Detalle en [seguridad-frontend.md](seguridad-frontend.md).

- [ ] Ningún secreto en el bundle ni en variables `NEXT_PUBLIC_`/`VITE_`/`REACT_APP_`; las APIs con secreto se llaman desde el servidor.
- [ ] RLS activada en todas las tablas (o reglas de Firebase con `request.auth`), probada con la clave pública.
- [ ] Ningún HTML sin sanear (`innerHTML`, `dangerouslySetInnerHTML`, `v-html`); DOMPurify si hace falta HTML. URLs del usuario validadas.
- [ ] Sesión en cookie `HttpOnly; Secure; SameSite`, no en `localStorage`. Protección CSRF si la sesión va en cookie.
- [ ] El servidor comprueba permisos y datos; ocultar cosas en la interfaz no es control de acceso.
- [ ] Redirecciones solo a rutas internas; `postMessage` con origen comprobado.
- [ ] Scripts de terceros empaquetados o con SRI; CSP estricta y cabeceras de seguridad.
- [ ] Sin *source maps* públicos ni datos sensibles en la URL o en `console.log`.

## Accesibilidad
Detalle en [accesibilidad.md](accesibilidad.md). Objetivo: WCAG 2.2 AA.

- [ ] Elementos nativos antes que ARIA; ningún `div`/`span` con `role="button"` o `role="link"`.
- [ ] Todos los botones y enlaces tienen nombre accesible (los de icono, `aria-label`); `aria-hidden` nunca en algo enfocable; los `id` que usa ARIA existen.
- [ ] `<html lang>` con el idioma real y un `<title>` único por página (también al cambiar de ruta en la SPA).
- [ ] Un `<h1>` por página y encabezados sin saltos; `<header>`, `<nav>`, `<main>`, `<footer>` y enlace «Saltar al contenido».
- [ ] Ningún `tabindex` positivo; el orden de tabulación sigue el orden visual.
- [ ] Modales con `<dialog>`/`showModal()` o una librería accesible: cierran con `Escape` y devuelven el foco.
- [ ] Cambios dinámicos (ruta, resultados, carrito, errores) anunciados con el foco o `role="status"`.
- [ ] Widgets a medida según la WAI-ARIA APG (`aria-expanded`, `aria-selected`, flechas del teclado).
- [ ] `<label>` visible en cada campo (no solo `placeholder`), `fieldset`/`legend` en grupos y `autocomplete` en datos personales.
- [ ] `alt` útiles (no «imagen», ni el nombre del archivo); iconos decorativos con `aria-hidden`.
- [ ] Nada suena solo; carruseles con pausa; vídeos con subtítulos.
- [ ] Arrastrar, gestos y CAPTCHA tienen alternativa; el inicio de sesión permite pegar y usar el gestor de contraseñas.
- [ ] Tablas de datos con `<caption>` y `<th scope>`.
- [ ] Probado solo con teclado, con un lector de pantalla (NVDA/Narrador, VoiceOver o TalkBack), al 200 % de zoom y a 320 px; axe en los tests.

## Rendimiento del frontend
Detalle en [rendimiento-frontend.md](rendimiento-frontend.md).

- [ ] Ninguna dependencia pesada para algo que hace el navegador (moment, lodash entero, axios, jQuery); se comprobó el peso de cada dependencia nueva.
- [ ] Imports directos, sin `import *` de iconos ni barriles que reexportan todo.
- [ ] Código dividido por ruta y lo pesado (editor, gráficos, mapas, modales) cargado con `import()` al usarse.
- [ ] Componentes de servidor por defecto; `"use client"` solo en las hojas interactivas.
- [ ] Scripts de terceros inventariados, con `defer` o tras la interacción; ninguno síncrono en el `<head>`; build de producción.
- [ ] Estado local donde se usa, contextos separados; `memo` solo donde el Profiler lo pide.
- [ ] Listas largas paginadas o virtualizadas, con `key` estable (nunca índice ni aleatoria).
- [ ] Nada pesado en el hilo principal: memorizado, en un Worker o en el servidor; INP ≤ 200 ms.
- [ ] Animaciones solo con `transform`/`opacity`; `IntersectionObserver` y listeners `passive`.
- [ ] Cada efecto limpia listeners, intervalos, suscripciones y *observers*.
- [ ] Vídeo en vez de GIF, imágenes al tamaño mostrado, sin *base64* grandes; fuentes pocas, con *subset* y en WOFF2.
- [ ] Recursos con *hash* y caché larga, Brotli y CDN; `preload` solo de lo crítico.
- [ ] Medido con datos reales y CPU/red de móvil medio; presupuesto de tamaño en CI.

## Testing del frontend
Detalle en [testing-frontend.md](testing-frontend.md).

- [ ] Los tests buscan por rol, etiqueta o texto; sin clases CSS, `nth-child`, XPath ni `querySelector`.
- [ ] Se prueba lo que ve y hace el usuario, no el estado interno; sin Enzyme ni hijos mockeados.
- [ ] `userEvent.setup()` con `await`; ningún `fireEvent` para interacciones de usuario.
- [ ] Ninguna espera fija; toda aserción de Playwright lleva `await` (y `no-floating-promises` activo).
- [ ] Cada test crea sus datos y pasa en paralelo y en orden aleatorio.
- [ ] Reintentos ≤ 2 y los tests que solo pasan al reintentar se tratan como fallos.
- [ ] Reloj, zona horaria, aleatoriedad, animaciones y *viewport* controlados; terceros simulados.
- [ ] Red simulada con MSW según la API real, con casos de error, vacío y lentitud.
- [ ] Ningún test sin aserción ni con `toBeTruthy()` como única comprobación; ningún *snapshot* de página entera.
- [ ] Muchos tests de integración y pocos E2E de los flujos críticos, en móvil y escritorio, con axe.
- [ ] Sesión reutilizada en los E2E (`storageState`, `cy.session`) y credenciales desde variables de entorno.
- [ ] Sin `.only`: `forbidOnly` en CI y `no-focused-tests` en ESLint; todos los tests corren en cada PR.
- [ ] Cada test generado por IA se revisó: ¿fallaría si se rompe la funcionalidad?

## TypeScript y arquitectura del frontend
Detalle en [typescript-arquitectura.md](typescript-arquitectura.md).

- [ ] `"strict": true` en `tsconfig`; el *build* y la CI fallan con errores de tipos y de linter (sin `ignoreBuildErrors`).
- [ ] Sin `any`, `as unknown as`, `!` ni `@ts-ignore` para que compile; los tipos se estrechan comprobando.
- [ ] Datos de la API, `localStorage`, la URL y las variables de entorno validados con un esquema.
- [ ] Tipos de la API generados o compartidos, no copiados a mano.
- [ ] Estados con uniones de literales o discriminadas, no `string` ni varios booleanos.
- [ ] `catch (e: unknown)` y solo se lanzan `Error`.
- [ ] Componentes pequeños, con la lógica en funciones y *hooks*; ninguno definido dentro de otro.
- [ ] Sin componentes duplicados con otro nombre: una biblioteca con variantes.
- [ ] Datos del servidor en una capa con caché; filtros, búsqueda y paginación en la URL.
- [ ] Estructura por funcionalidad, alias `@/`, una capa de API y sin dependencias circulares.
- [ ] Una estrategia de estilos, escala de `z-index` en los tokens y sin `!important` para ganar.
- [ ] Sin URLs de `localhost`, rutas ni claves escritas a mano por el código.
- [ ] ESLint o Biome con reglas de TypeScript, React y accesibilidad; cada `eslint-disable` con regla y motivo.

## Documentación
Detalle en [documentacion.md](documentacion.md).

- [ ] README con lo que necesita quien llega (qué es, instalar, ejecutar, probar, configurar); sin insignias decorativas, emojis ni secciones vacías.
- [ ] Instrucciones probadas en limpio; comandos que existen en `package.json`/`Makefile`; `.env.example` completo.
- [ ] Sin adjetivos sin medir; cifras con cómo se midieron y el estado real del proyecto.
- [ ] Una fuente por tema; sin `SUMMARY.md`, `IMPLEMENTATION_NOTES.md` ni informes del agente en el repositorio.
- [ ] *Docstrings* solo donde aportan, sin repetir la firma ni los tipos.
- [ ] Comentarios y *docstrings* coherentes con el código (linter de documentación en CI).
- [ ] Comentarios con el porqué, sin historial de cambios ni «as requested».
- [ ] Sin emojis ni banners en comentarios y logs.
- [ ] Documentación de API generada del contrato o del código.
- [ ] Ejemplos de código ejecutables y comprobados en la CI.
- [ ] Diagramas del sistema real o ninguno.
- [ ] Decisiones importantes en ADR cortos.
- [ ] Commits con asunto claro y el porqué; un cambio lógico por commit.
- [ ] *Changelog* generado del historial, con los cambios que rompen destacados.
- [ ] Licencia coherente en `LICENSE` y `package.json`; guía de contribución con los pasos reales.
- [ ] Documentación actualizada en el mismo PR que el código; enlaces rotos comprobados en CI.

## Apps móviles
Detalle en [apps-moviles.md](apps-moviles.md).

- [ ] En la app solo claves públicas (nada secreto en `EXPO_PUBLIC_*`, `app.json`, `Info.plist` o `BuildConfig`).
- [ ] *Tokens* en Keychain/Keystore, nunca en `AsyncStorage`, `SharedPreferences` o `UserDefaults`.
- [ ] Solo HTTPS en producción; excepciones de ATS y de tráfico en claro solo en depuración.
- [ ] *Universal Links*/*App Links* verificados, OAuth con PKCE y parámetros de los enlaces validados.
- [ ] WebView solo con dominios propios, sin acceso a ficheros, y puente JS ↔ nativo con lista permitida.
- [ ] *Release* sin `debuggable`, con `allowBackup` controlado, sin logs sensibles y con informe de fallos.
- [ ] Permisos en contexto, mínimos y con texto de propósito concreto; sin permisos sensibles que no se usen.
- [ ] *Privacy manifest*, etiqueta de privacidad y sección de seguridad de los datos que coinciden con el código; ATT antes de rastrear.
- [ ] Estados sin conexión, caché local y cola de envíos sin duplicados.
- [ ] Versión mínima comprobada al abrir; API compatible con las versiones instaladas; OTA ligadas a la versión nativa.
- [ ] Estado guardado al pasar a segundo plano; tareas largas con las APIs del sistema.
- [ ] *Safe areas*, teclado, zonas táctiles de 44 pt / 48 dp y «Atrás» de Android.
- [ ] Tamaño de texto, modo oscuro, etiquetas de accesibilidad y reducir movimiento; probado con VoiceOver y TalkBack.
- [ ] Notificaciones pedidas en contexto, por categorías, sin datos sensibles en el texto.
- [ ] Listas virtualizadas, imágenes al tamaño de pantalla y pruebas en un Android de gama baja en *release*.
- [ ] Claves de firma fuera del repositorio, versionado automático, borrado de cuenta en la app y guías de las tiendas revisadas.

## Tiempo real
Detalle en [tiempo-real.md](tiempo-real.md).

- [ ] La tecnología más simple que sirva (*polling*, SSE, WebSocket o servicio gestionado).
- [ ] Reconexión con espera exponencial y *jitter*; indicador de «Reconectando…».
- [ ] Latido cada 20–30 s y *timeouts* del proxy mayores que el latido.
- [ ] Lo perdido se recupera al reconectar (último identificador o estado completo).
- [ ] Lista exacta de orígenes en el *handshake* (sin `origin: "*"`).
- [ ] Autenticación en el *handshake* con *ticket* corto (sin *tokens* largos en la URL); conexiones cerradas al cerrar sesión o perder permisos.
- [ ] Identidad tomada de la conexión; permisos en cada `join` y mensaje; mensajes validados con esquema; RLS en los canales.
- [ ] Tamaño máximo de mensaje, límite de conexiones y de mensajes por segundo; librerías al día.
- [ ] Con varias réplicas, adaptador de Redis/Postgres o servicio gestionado.
- [ ] Salas por recurso y permiso; solo los cambios; eventos frecuentes agrupados.
- [ ] Contrapresión para clientes lentos.
- [ ] Mensajes con versión o secuencia, aplicados de forma idempotente; CRDT/OT con librería para edición colaborativa.
- [ ] Una conexión por app; limpieza al desmontar (`close`, `unsubscribe`, `off`).
- [ ] Confirmación del servidor por mensaje y estados visibles (enviando, error, reintentar).
- [ ] Drenaje ordenado en los despliegues; métricas de conexiones, reconexiones y latencia.

## Tareas en segundo plano
Detalle en [tareas-segundo-plano.md](tareas-segundo-plano.md).

- [ ] El trabajo diferido va a una cola persistente con *workers*; nada de `setTimeout`, promesas sueltas o hilos en la petición.
- [ ] Las tareas programadas, en un único planificador (no en cada réplica del servidor web).
- [ ] Sin ejecuciones solapadas: `concurrencyPolicy: Forbid`, bloqueo o `SKIP LOCKED`.
- [ ] Se encola después del `COMMIT` (`on_commit`) o con el patrón *outbox*.
- [ ] Cada tarea es idempotente: repetirla no duplica cobros, emails ni puntos.
- [ ] Reintentos limitados con espera exponencial y *jitter*, solo para errores transitorios.
- [ ] Cola de fallidos con alerta, panel y reintento manual; límite de entregas para mensajes envenenados.
- [ ] Los mensajes llevan identificadores, no objetos enteros ni secretos.
- [ ] Trabajo grande en lotes reanudables con *timeout* por tarea.
- [ ] Formato de las tareas compatible durante los despliegues.
- [ ] Concurrencia y ritmo limitados por proveedor; colas separadas por prioridad.
- [ ] *Timeout* de visibilidad mayor que la tarea; latido en cada *cron*.
- [ ] Apagado ordenado de los *workers* y confirmación del mensaje después de procesarlo.
- [ ] Horarios con zona explícita, fuera del cambio de hora y repartidos.
- [ ] La infraestructura de colas más simple que aguante la carga medida.

## Autenticación y cuentas
Detalle en [autenticacion.md](autenticacion.md).

- [ ] Autenticación con una librería o proveedor mantenido, no escrita a mano.
- [ ] Contraseñas con Argon2id (o bcrypt ≥ 10), de 8 a 64+ caracteres, sin reglas de composición, comprobadas contra filtraciones; se puede pegar.
- [ ] Límite de intentos por cuenta e IP en *login*, 2FA y recuperación; bloqueo temporal, no permanente.
- [ ] El mismo mensaje y tiempo exista o no la cuenta (*login*, registro, recuperación).
- [ ] JWT (si hay): secreto largo desde el entorno, algoritmo fijado, caducidad de minutos y *refresh token* rotado.
- [ ] Cerrar sesión invalida en el servidor; cambiar la contraseña cierra las demás sesiones.
- [ ] Cookie de sesión `HttpOnly; Secure; SameSite=Lax`, regenerada al iniciar sesión.
- [ ] Caducidad por inactividad y reautenticación para cambiar email, contraseña o borrar la cuenta.
- [ ] *Token* de recuperación aleatorio, de un solo uso, con caducidad, guardado como *hash* y con el dominio de la configuración.
- [ ] Email verificado antes de dar permisos; cambio de email confirmado y avisado en la dirección antigua.
- [ ] 2FA (*passkeys* o TOTP) obligatorio para administradores y comprobado en el servidor en todas las rutas.
- [ ] Registro solo para quien debe (invitación, dominio, SSO); el rol lo asigna el servidor.
- [ ] Permisos comprobados en cada acción del servidor y en los datos, no solo en el *middleware* o la interfaz.
- [ ] Sin contraseñas maestras ni cuentas de prueba en producción; suplantación registrada y visible.
- [ ] Borrado de cuenta en la app, con reautenticación, que cierra sesiones y revoca *tokens*.

## Bases de datos y modelado
Detalle en [bases-de-datos.md](bases-de-datos.md).

- [ ] Claves foráneas en cada relación, `NOT NULL` por defecto, `UNIQUE` en lo único (email normalizado) y `CHECK` en rangos y estados.
- [ ] Tipos correctos: dinero en `NUMERIC` o céntimos, fechas en `DATE`/`TIMESTAMPTZ`, `BIGINT` o UUID para identificadores.
- [ ] Columnas para lo que se consulta o restringe; JSON solo para lo variable y validado.
- [ ] Lo histórico (precio y dirección del pedido) copiado a propósito; lo derivado, calculado o mantenido en la misma transacción.
- [ ] Una convención de nombres, sin palabras reservadas, y `created_at`/`updated_at` en cada tabla.
- [ ] Facturas, pagos y pedidos sin borrado físico ni `CASCADE`; borrado lógico con índices parciales donde se use.
- [ ] `tenant_id`/`owner_id` en todas las tablas con datos de cliente; RLS activada y probada si la base de datos se expone.
- [ ] Identificadores públicos no enumerables; email y NIF como `UNIQUE`, no como clave primaria.
- [ ] Migraciones versionadas y revisadas; sin `synchronize`, `sync({ alter })` ni `db push` en producción; *drift* comprobado en CI.
- [ ] Stock, saldos y plazas con operaciones atómicas o `SELECT … FOR UPDATE`.
- [ ] `statement_timeout`, transacciones cortas y *pooler* en *serverless*.
- [ ] *Seeds* solo para desarrollo, sin contraseñas fijas; datos anonimizados fuera de producción; base de datos efímera en los tests.
- [ ] Contraseñas con Argon2id o bcrypt, *tokens* como *hash*, lo muy sensible cifrado, retención y borrado definidos.
- [ ] La app con un rol de privilegios mínimos (otro para migrar); base de datos en red privada con TLS.

## Trabajar con agentes de IA
Detalle en [agentes-ia.md](agentes-ia.md).

- [ ] Un `AGENTS.md`/`CLAUDE.md` corto y al día (los demás apuntando a él) con comandos de tests, tipos y linter y lo que no se debe tocar.
- [ ] Reglas, *skills*, comandos y servidores MCP de terceros revisados (sin caracteres invisibles) y con versión fija.
- [ ] Tareas pequeñas con criterio de aceptación; plan antes del código en lo no trivial; una sesión por tarea.
- [ ] Sin `bypassPermissions`, `Bash(*)` ni aprobación automática fuera de un contenedor desechable; lista prohibida para lo destructivo.
- [ ] `.env`, credenciales y datos reales fuera del alcance del agente y del chat; entornos de desarrollo separados de producción.
- [ ] *Tokens* de MCP desde variables de entorno y con el mínimo alcance; nunca contenido de desconocidos + datos privados + salida a la red.
- [ ] Contenido externo tratado como datos; acciones con efectos confirmadas por una persona.
- [ ] Criterios de aceptación y tests definidos por una persona; cambios en tests revisados aparte.
- [ ] Diff completo revisado (tests, configuración, dependencias, CI, migraciones), no solo el resumen del agente.
- [ ] Alcance limitado, rama o *worktree* por tarea y commits pequeños.
- [ ] El agente abre PR y una persona aprueba; agentes en CI solo para colaboradores.
- [ ] Productividad medida con datos, no por sensación; quien fusiona sabe explicar el código.
- [ ] Varios agentes, en archivos o ramas distintos y con límites de gasto.

## Internacionalización
Detalle en [internacionalizacion.md](internacionalizacion.md).

- [ ] Si hay traducción: ningún texto visible escrito en el código (también errores de validación y de la API).
- [ ] Frases completas por clave con variables con nombre; nada de concatenar trozos traducidos.
- [ ] Plurales y género con ICU MessageFormat o `Intl.PluralRules`, no con `=== 1 ?`.
- [ ] Claves por significado, con contexto para el traductor; idioma de respaldo y comprobación de claves en CI.
- [ ] Números y monedas con `Intl.NumberFormat`; fechas con `Intl.DateTimeFormat` y zona horaria; idioma siempre explícito.
- [ ] Nombres sin restringir caracteres; direcciones según el país; teléfonos en E.164.
- [ ] Ordenación con `Intl.Collator`/`localeCompare`; búsqueda sin acentos ni mayúsculas.
- [ ] UTF-8 en todo (`utf8mb4`), recortes por grafemas, CSV que se abren bien en Excel.
- [ ] `dir="rtl"` en idiomas de derecha a izquierda, propiedades CSS lógicas e iconos direccionales invertidos.
- [ ] Fuentes con los alfabetos publicados; sin `uppercase` ni `letter-spacing` en escrituras que no lo usan.
- [ ] Selector de idioma visible con el nombre de cada idioma (sin banderas); elección recordada; sin redirección forzada.
- [ ] El idioma en la URL y enlaces con el *helper* de rutas.
- [ ] Emails, notificaciones y documentos en el idioma y la zona horaria de cada usuario.
- [ ] Pseudolocalización y pruebas visuales con un idioma largo y uno RTL.

## Diseño de APIs
Detalle en [diseno-apis.md](diseno-apis.md).

- [ ] Recursos en plural con métodos HTTP; ningún verbo en la ruta; `GET` nunca modifica.
- [ ] Contrato OpenAPI (o esquema tRPC/GraphQL) con tipos generados, linter y detección de cambios incompatibles en CI.
- [ ] Salida con campos elegidos (sin *hash*, *tokens* ni datos internos); entrada con lista permitida de campos (sin asignación masiva).
- [ ] Convención única: sobre con paginación, fechas ISO 8601, dinero en céntimos, IDs grandes como cadena.
- [ ] Listados con máximo del servidor, cursor en tablas grandes y orden o filtros de una lista permitida.
- [ ] Límite de peticiones por usuario, IP y endpoint; tamaño máximo de cuerpo; GraphQL con límites de profundidad y coste.
- [ ] Operaciones largas con `202` y tarea en cola.
- [ ] `Cache-Control` explícito: `private, no-store` para lo personal.
- [ ] El usuario sale de la sesión; cada consulta filtra por dueño; las acciones de administración comprueban el rol.
- [ ] Cada *Server Action* o procedimiento tRPC comprueba sesión y permiso y valida sus argumentos.
- [ ] Credenciales en cabeceras, nunca en la URL; cookies con `SameSite` y comprobación de `Origin`.
- [ ] Sin rutas de depuración ni *introspection* abiertas en producción; versiones viejas retiradas con fecha.
- [ ] Cambios incompatibles en una versión nueva con `Deprecation`/`Sunset`; `If-Match` e `Idempotency-Key` en las escrituras importantes.
- [ ] Endpoints por caso de uso con la lógica de negocio en el servidor.

## Integraciones de terceros
Detalle en [integraciones.md](integraciones.md).

- [ ] Cada *webhook* verifica la firma con el SDK del proveedor sobre el cuerpo sin procesar; sin firma, `400`.
- [ ] *Webhooks* idempotentes (`event.id` guardado), con respuesta `2xx` rápida, proceso en cola y sin depender del orden.
- [ ] El pago se confirma por el *webhook* o una consulta del servidor, nunca por la redirección a `/success`.
- [ ] El precio lo fija el servidor; cada cobro o reembolso lleva clave de idempotencia; se gestionan 3-D Secure, reembolsos y disputas.
- [ ] OAuth con librería, `state` ligado a la sesión, PKCE y `redirect_uri` exactos; `next` solo a rutas internas.
- [ ] Los `id_token` se verifican (firma, `aud`, `iss`, `exp`); el usuario se identifica por proveedor + `sub`; cuentas unidas solo con email verificado.
- [ ] Permisos mínimos con los proveedores; *tokens* de terceros cifrados y con gestión de caducidad y revocación.
- [ ] Email con proveedor transaccional, SPF, DKIM y DMARC; destinatario decidido por el servidor; plantillas que escapan; límite de envíos.
- [ ] Emails en cola; enlaces y códigos de un solo uso que caducan; rebotes y quejas gestionados; baja en un clic en lo comercial.
- [ ] Ninguna descarga de URLs del usuario sin lista permitida o bloqueo de IP internas (SSRF).
- [ ] *Timeouts*, reintentos con espera creciente, respeto de `429`/`Retry-After` y degradación ante caídas del proveedor.
- [ ] Versión de la API fijada; respuestas validadas; claves restringidas, una por entorno y rotables.
- [ ] Un adaptador por proveedor; los tests usan el modo de prueba o un simulado, nunca la cuenta real.
- [ ] Subidas con ruta decidida por el servidor, límite de tamaño y tipo, y servidas desde otro dominio.

## Coste en la nube
Detalle en [coste-nube.md](coste-nube.md).

- [ ] Recursos del tamaño mínimo que aguanta la carga real; *multi-AZ* y réplicas solo donde hace falta.
- [ ] Máximo de *autoscaling* y de concurrencia; ningún disparador que se active con su propia salida.
- [ ] Presupuesto con alertas al 50, 80 y 100 % y límite de gasto en las plataformas de pago por uso.
- [ ] CDN y caché para lo estático; ficheros grandes desde almacenamiento de objetos; tráfico en la misma región.
- [ ] Funciones cortas, sin *crons* para mantenerlas calientes; lo largo, a una cola o un contenedor.
- [ ] Logs en `info`, con retención definida; trazas muestreadas; métricas sin alta cardinalidad.
- [ ] Consultas arregladas antes de subir el tamaño de la base de datos.
- [ ] Reglas de ciclo de vida en los *buckets*; limpieza de *snapshots*, volúmenes e imágenes viejas.
- [ ] Etiquetas en todos los recursos; entornos efímeros que se borran al cerrar el PR.
- [ ] Coste fijo conocido antes de añadir un servicio gestionado (NAT, balanceadores, Kafka, Kubernetes).
- [ ] CI con `concurrency`/`cancel-in-progress`, filtros por rama y caché de dependencias.
- [ ] SMS, emails, mapas e IA con límites por usuario, IP y país, caché y protección contra fraude.
- [ ] Compromisos de uso para la carga estable, *spot* para lo interrumpible, ARM cuando se pueda.
- [ ] Coste por unidad (cliente, pedido, petición) y coste estimado en los PR de infraestructura.
- [ ] Entornos de pruebas pequeños y apagados fuera de horario.
- [ ] Revisión mensual de la factura con responsable y alertas de anomalías.

## Despliegue y CI/CD
Detalle en [despliegue-ci.md](despliegue-ci.md).

- [ ] `.env*` en `.gitignore` y `.dockerignore`; `.env.example` sin valores reales; escáner de secretos en *pre-commit* y CI.
- [ ] Ningún secreto en `ENV`/`ARG` del Dockerfile ni impreso en la CI; OIDC en vez de claves de nube fijas.
- [ ] CI en cada PR: instalar con el lockfile, tipos, linter, tests y *build*, todo obligatorio (sin `continue-on-error` ni `|| true`).
- [ ] Acciones de terceros fijadas por SHA; `permissions` mínimos en cada *workflow*.
- [ ] Ningún `${{ github.event.* }}` interpolado en `run`; sin `pull_request_target` que ejecute el código del PR.
- [ ] Rama principal protegida: PR, revisión humana, comprobaciones obligatorias y sin *force push*.
- [ ] Dockerfile con base fijada, varias etapas, `npm ci`, `USER` sin privilegios y sin `curl | sh`.
- [ ] Bases de datos y servicios internos sin publicar en internet.
- [ ] Se construye una vez y se promueve la misma imagen; vuelta atrás en un paso.
- [ ] Migraciones compatibles hacia atrás, ejecutadas una vez y con copia previa.
- [ ] Entornos separados con sus propias claves y datos; *previews* sin datos ni claves de producción.
- [ ] Infraestructura como código; sin *buckets* públicos, `0.0.0.0/0` en SSH o bases de datos, ni IAM con `*`.
- [ ] Dependabot o Renovate y auditoría de dependencias en CI.
- [ ] Copias de seguridad con restauración probada y alertas de presupuesto.

## Errores y observabilidad
Detalle en [errores-observabilidad.md](errores-observabilidad.md).

- [ ] *Error boundaries* por zonas (o `error.tsx`/`global-error.tsx`) con reintentar; ningún error deja la pantalla en blanco.
- [ ] Un *middleware* central de errores; `uncaughtException` registra, reporta y termina el proceso.
- [ ] Al usuario: mensaje claro y ID de la petición; ninguna traza, SQL ni `err.message` interno.
- [ ] Códigos HTTP correctos (nada de `200` con `{ error }`) y un formato de error único (Problem Details).
- [ ] *Logger* estructurado con niveles y `request_id`; sin `console.log`, contraseñas, *tokens* ni datos personales.
- [ ] ID de petición propagado a logs, colas y respuestas (`X-Request-Id`).
- [ ] Seguimiento de errores en frontend y backend, con *source maps* privados, versión y entorno, y avisos de errores nuevos.
- [ ] Pocas métricas y alertas sobre lo que nota el usuario, cada una con responsable y *runbook*.
- [ ] `/livez` y `/readyz` separados; latido de las tareas programadas y cola de mensajes fallidos con alerta.
- [ ] *Timeouts* y degradación ante fallos de servicios externos; apagado ordenado con `SIGTERM`.
- [ ] Registro de auditoría de las acciones sensibles y retención de logs definida.
- [ ] Alertas probadas, página de estado y análisis posterior de cada incidente.

## Apps con un LLM
Detalle en [apps-llm.md](apps-llm.md).

- [ ] El modelo se llama solo desde el servidor, con la sesión comprobada; ninguna clave ni SDK de LLM en el cliente.
- [ ] El endpoint hace una tarea concreta, no reenvía mensajes arbitrarios al proveedor.
- [ ] Límites de peticiones por usuario, de longitud de entrada, de tokens de salida, de pasos del agente y de gasto (con alertas).
- [ ] Instrucciones fijas en el mensaje de sistema; texto del usuario y contenido externo en su propio mensaje.
- [ ] La salida del modelo se escapa al mostrarla y nunca se ejecuta como código, comando o SQL.
- [ ] Herramientas mínimas, con los permisos del usuario y confirmación humana para lo irreversible; sin la trifecta letal.
- [ ] Solo se envían al proveedor los datos necesarios; retención, entrenamiento y contrato revisados; logs sin datos personales.
- [ ] Ni secretos ni reglas de permisos en el *prompt* del sistema.
- [ ] Datos críticos desde la base de datos; respuestas con fuentes; se permite «no lo sé»; se avisa de que es una IA.
- [ ] Salidas estructuradas validadas con un esquema; se comprueba el motivo de fin y se gestionan los errores.
- [ ] *Streaming*, botón de parar y valoración de respuestas.
- [ ] Modelo y API comprobados en la documentación actual; nombre del modelo en configuración.
- [ ] RAG filtrado por usuario o cliente en la propia búsqueda, con fuentes citadas.
- [ ] Servidores MCP, *plugins* y modelos de terceros revisados y con versión fija; `safetensors`.
- [ ] *Prompts* versionados, *evals* en CI y trazas de coste, latencia y errores.

## SEO (si la web es pública)
Detalle en [seo.md](seo.md).

- [ ] `curl` de las páginas clave devuelve el texto, el `<title>` y los enlaces en el HTML (SSR, estático o *prerendering*).
- [ ] Ni `noindex`, ni `X-Robots-Tag: noindex`, ni `Disallow: /` en producción; el *staging* y el dominio de *preview*, fuera del índice.
- [ ] Cada página con su URL legible y sin `#`, enlazada con `<a href>`.
- [ ] `robots.txt` con la línea `Sitemap:` y `sitemap.xml` solo con URLs canónicas que devuelven 200.
- [ ] Las URLs inexistentes dan 404; redirecciones 301 en el servidor, nunca con `meta refresh` ni JavaScript.
- [ ] Una sola versión del dominio (https, www, barra final) y un `canonical` absoluto y propio en cada página.
- [ ] `<title>` (≤ 60 caracteres) y `meta description` únicos por página; ninguno de plantilla.
- [ ] Open Graph y tarjeta de Twitter/X con `og:image` absoluta.
- [ ] JSON-LD válido y que coincide con lo visible; sin reseñas inventadas.
- [ ] Ninguna página de relleno, generada a escala o con texto oculto; sin `meta keywords`.
- [ ] `hreflang` recíproco con códigos válidos y `x-default`; sin redirecciones forzadas por idioma o IP.
- [ ] Alta en Search Console y Bing Webmaster Tools, con el sitemap enviado.

## Privacidad técnica
Detalle en [privacidad-tecnica.md](privacidad-tecnica.md).

- [ ] Solo los datos necesarios, cuando hacen falta; ubicación aproximada si basta.
- [ ] Categorías especiales (salud, biometría, menores…) identificadas, cifradas y fuera de analítica, píxeles y logs.
- [ ] Sin *fingerprinting*; un *hash* del email se trata como dato personal.
- [ ] Ningún dato personal en URLs; `Referrer-Policy: strict-origin-when-cross-origin`.
- [ ] Analítica y píxeles sin email, teléfono, nombre ni texto libre; sin píxeles en zonas privadas.
- [ ] *Session replay* y Sentry enmascarados (`sendDefaultPii: false`, `maskAllInputs`).
- [ ] Datos a servicios de IA con contrato, sin entrenamiento, con retención mínima y minimizados.
- [ ] Registro de proveedores con DPA y mecanismo de transferencia fuera del EEE.
- [ ] Nada sensible en `localStorage`, IndexedDB o caché; limpieza al cerrar sesión.
- [ ] Datos anonimizados o sintéticos fuera de producción.
- [ ] Seudonimizar no es anonimizar; HMAC para identificadores estables.
- [ ] Plazos de conservación por tipo de dato con borrado automático.
- [ ] El borrado de cuenta llega a la base de datos, los ficheros, los proveedores y (con plazo) las copias.
- [ ] Exportación de datos desde la cuenta y procedimiento para las peticiones de derechos.
- [ ] Consentimiento registrado (fecha, versión, opciones) y tan fácil de retirar como de dar.
- [ ] Revisión de privacidad al añadir analítica, IA o un SDK; registro de actividades al día.

## Legal (antes de publicar)
Detalle en [legal.md](legal.md). No es asesoría jurídica: depende del país.

- [ ] Ningún rastreador ni recurso de terceros que se cargue antes del consentimiento (fuentes alojadas en tu servidor, vídeos y mapas tras un clic).
- [ ] Si hay aviso de cookies: «Rechazar todo» en la primera capa, igual de visible que «Aceptar todo».
- [ ] Hay política de privacidad basada en los datos reales, enlazada desde el pie y desde cada formulario.
- [ ] Los formularios piden solo lo necesario y sus casillas de consentimiento están desmarcadas.
- [ ] Hay aviso legal con la identificación del titular, si hay actividad económica en la UE.
- [ ] Si es una tienda: precio final, gastos de envío, condiciones y derecho de desistimiento.
- [ ] No hay reseñas, testimonios, cifras ni logos inventados.
- [ ] Imágenes, fuentes, iconos y código tienen licencia válida y hay constancia de ella.
- [ ] Se cumple la accesibilidad AA, sin overlays.
- [ ] Si hay chatbot o contenido generado por IA de interés público, se indica.
- [ ] `python scripts/scan.py <ruta>` no da hallazgos L de severidad **alta**.
