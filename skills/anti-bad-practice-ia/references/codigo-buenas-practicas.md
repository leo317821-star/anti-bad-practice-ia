# Buenas prácticas para corregir el código generado por IA (fuera del frontend)

La seguridad se basa en **OWASP**: la guía rápida de *Secure Coding Practices*, la *Developer Guide* y los *Cheat Sheets*. Lo demás son prácticas habituales de ingeniería. Los códigos (S1, D1, M1…) remiten a [codigo-antipatrones.md](codigo-antipatrones.md).

**Principio general**: el código de la IA se trata como el de una persona nueva en el equipo: **se lee, se prueba y se revisa** antes de fusionarlo. La IA propone y una persona decide.

---

## 🔐 Seguridad

| # | Lo correcto |
|---|---|
| S1 | **Secretos fuera del código**: variables de entorno, un gestor de secretos (Vault, AWS/GCP Secret Manager, Doppler) y `.env` en `.gitignore`. Un detector de secretos (gitleaks, trufflehog) en pre-commit y en CI. Si un secreto llegó a subirse, **se rota**: borrarlo del historial no basta. |
| S2 | **Consultas parametrizadas** o un ORM, nunca concatenando texto. Los nombres de tabla o columna dinámicos, solo desde una lista blanca. |
| S3 | Ni `eval` ni `exec`. Los comandos de sistema se pasan como **lista de argumentos** (`subprocess.run(["git", "log"])`, `execFile`), sin shell. Si hace falta ejecutar algo dinámico, una lista blanca de operaciones. |
| S4 | Formatos seguros (JSON), `yaml.safe_load` y nunca deserializar datos no confiables con `pickle`. |
| S5 | TLS siempre verificado. Si hay una CA propia, se configura su certificado en vez de desactivar la verificación. |
| S6 | Contraseñas con **argon2id, bcrypt o scrypt**. Tokens con un generador criptográfico (`secrets.token_urlsafe`, `crypto.randomBytes`, `crypto.randomUUID`). |
| S7 | **Validar en el servidor** con un esquema (Zod, Pydantic, Joi, JSON Schema): tipos, rangos, longitudes y formato. Rechazar lo que no encaja; no intentar «arreglarlo». |
| S8 | **Autorización en cada endpoint y recurso**: comprobar que el recurso pertenece al usuario o que su rol lo permite. Denegar por defecto. Hacer tests de acceso cruzado (el usuario A pide un recurso del usuario B). |
| S9 | CORS con una lista de orígenes concreta. `DEBUG` apagado en producción. **Mínimo privilegio** en la base de datos, las claves de API y la nube. Cabeceras de seguridad (CSP, HSTS). |
| S10 | **Logs estructurados sin datos sensibles** (ocultar tokens, contraseñas y datos personales). Al cliente, un mensaje genérico con un ID de correlación; el detalle, solo en el log del servidor. |

## 📦 Dependencias

| # | Lo correcto |
|---|---|
| D1 | **Comprobar que cada paquete nuevo existe y es legítimo**: autor, repositorio, descargas y antigüedad. Mejor usar un registro interno o una lista aprobada. Un análisis de dependencias (SCA) que avise de paquetes nuevos o raros. |
| D2 | **Versiones fijadas con lockfile** subido al repo. En CI, `npm ci`, `pip install --require-hashes` o similar. Actualizaciones controladas (Renovate, Dependabot). |
| D3 | Antes de añadir una dependencia, preguntar si la librería estándar o el código existente ya lo resuelve. |
| D4 | Revisar la documentación de la **versión instalada**. Los tipos y el compilador o linter detectan APIs inexistentes. Pide a la IA que cite la documentación o que lea el código fuente del paquete. |

## 🧩 Mantenibilidad

| # | Lo correcto |
|---|---|
| M1 | **Buscar antes de escribir**: buscar en el repo funciones o utilidades que ya hagan lo necesario y reutilizarlas. Un detector de duplicados (jscpd, PMD CPD, Sonar) en CI. |
| M2 | **La solución más simple que funcione** (YAGNI). Abstraer cuando aparece el tercer caso real, no antes. Los módulos se separan por responsabilidad, no por tamaño. |
| M3 | Borrar el código muerto: el linter avisa de lo que no se usa (`ruff`, `eslint no-unused-vars`, `knip`, `ts-prune`). |
| M4 | Los comentarios explican el **porqué** (una decisión, una restricción, un enlace a una incidencia), nunca el qué. Ninguna narración de la conversación con la IA. |
| M5 | Dar a la IA el contexto del proyecto (`CLAUDE.md`, `AGENTS.md`) con su estilo, librerías y estructura, y comprobar que el diff lo sigue. |
| M6 | Nada de placeholders: si algo no está implementado, **falla de forma explícita** (`raise NotImplementedError`) o no se incluye. Buscar `TODO`/`FIXME` antes de fusionar. |
| M7 | Tipado estricto (`strict: true`, mypy o pyright en modo estricto). Cada `any` o `ignore` lleva un comentario que lo justifica. |
| M8 | **Cambios pequeños y enfocados**, un tema por PR, fáciles de revisar. |

## ⚠️ Manejo de errores

| # | Lo correcto |
|---|---|
| R1 | Nunca tragarse una excepción. **Gestionarla** (reintentar, compensar, devolver un error claro) o **dejar que suba**, y como mínimo registrarla. |
| R2 | Capturar **tipos concretos** cerca de donde se pueden resolver. La captura genérica, solo en el borde (el handler global), y que registre y responda con un error claro. |
| R3 | **Fallar ruidosamente** en lugar de devolver datos falsos. Si hay un valor de reserva, que sea explícito, documentado y que deje rastro en el log o en las métricas. |
| R4 | **Timeouts en toda llamada externa.** Reintentos con límite, espera creciente y aleatoria (backoff + jitter) y solo en operaciones que se pueden repetir sin efectos dobles. Un *circuit breaker* si un servicio externo falla a menudo. |
| R5 | Mensajes de error con contexto: qué operación, con qué IDs y por qué falló. Encadenar la causa original (`raise ... from e`, `new Error(msg, { cause })`). |

## 🧪 Tests

| # | Lo correcto |
|---|---|
| T1 | **Probar el comportamiento visible, no la implementación.** Mockear solo los límites del sistema (red, reloj, servicios de terceros). Para la base de datos, mejor una real de test (Testcontainers, SQLite en memoria) que mocks. |
| T2 | Aserciones sobre **valores concretos** y efectos observables. Cada test, si se rompe la lógica, **debe fallar**. Compruébalo rompiéndola a propósito o con *mutation testing* (Stryker, mutmut). |
| T3 | Prohibir en el `CLAUDE.md` o `AGENTS.md` modificar los tests para que pasen. Revisar en el diff cualquier cambio en tests y cualquier condición que dependa de entradas concretas. Tener tests de reserva que el agente no vea. |
| T4 | Saltar un test solo con una incidencia enlazada y un motivo. En CI, contar los tests saltados y fallar si aumentan. |
| T5 | Probar los errores, los límites (vacío, nulo, máximo, Unicode), la concurrencia y los permisos (incluido el acceso cruzado de la regla S8). |
| T6 | Revisar el diff de cada snapshot. Nunca actualizarlos a ciegas para pasar CI. |

## 🗄️ Datos y rendimiento

| # | Lo correcto |
|---|---|
| P1 | Cargar las relaciones de golpe (`select_related`, `include`, `JOIN`, DataLoader). Contar las consultas que hace cada endpoint en los tests. |
| P2 | **Paginación por cursor o por `LIMIT/OFFSET`, con un máximo** en todo listado. Seleccionar solo las columnas necesarias. |
| P3 | Migraciones **reversibles** y en pasos (añadir, copiar datos y luego borrar). Probarlas con una copia de producción. Copia de seguridad antes de ejecutarlas. |
| P4 | Índices en las columnas que se filtran, ordenan o unen. Revisar las consultas lentas con `EXPLAIN`. |
| P5 | **Transacciones** en las escrituras relacionadas. Operaciones idempotentes (que se pueden repetir sin efectos dobles) cuando hay reintentos. |
| P6 | En Node, solo APIs asíncronas en los handlers (`fs.promises`, `bcrypt.hash`) y el cálculo pesado en `worker_threads` o en una cola. En Python, en `async def` solo librerías asíncronas (`httpx.AsyncClient`, `asyncpg`, `asyncio.sleep`); lo síncrono, en `def` normal o con `asyncio.to_thread`. Vigila el retraso del event loop (`monitorEventLoopDelay`). |
| P7 | **Un pool de conexiones** creado una vez al arrancar y reutilizado (un único `PrismaClient`, `create_engine` global, `Pool` de `pg`). Clientes HTTP reutilizados (`requests.Session`, `httpx.Client`, `keep-alive`). Tamaño del pool ajustado a la base de datos. |
| P8 | **Colas y tareas en segundo plano** (BullMQ, Celery, RQ, Sidekiq, cron): la petición responde enseguida con `202 Accepted` y el trabajo se hace aparte, con reintentos y estado consultable. |
| P9 | **Streaming e iteradores**: cursores del servidor (`yield_per`, `iterator()`, `cursor.stream`), leer ficheros por trozos y responder con *streams* o paginación. Límite de tamaño en lo que se sube y en lo que se devuelve. |
| P10 | **Inserciones por lotes** (`bulk_create`, `insertMany`, `executemany`, `COPY`) dentro de una transacción. |
| P11 | Búsqueda de texto con un índice adecuado (full-text, trigramas `pg_trgm`, un motor de búsqueda). Índices funcionales o columnas normalizadas en vez de funciones en el `WHERE`. Paginación **por cursor** (`WHERE id > ?`). Recuentos aproximados o cacheados. Revisa con `EXPLAIN ANALYZE`. |
| P12 | Selecciona **solo las columnas necesarias** (`select`, `only()`, `values()`, proyecciones). |
| P13 | Caché de lo caro y repetido (Redis, memoria con LRU y TTL, caché HTTP) con **caducidad e invalidación** definidas. Nada de diccionarios globales sin límite. Mide antes de cachear. |
| P14 | **Transacciones cortas**: llama a servicios externos antes o después, nunca con filas bloqueadas. Para coordinar, el patrón *outbox* o sagas. |
| P15 | Estructuras adecuadas (`set`, `dict`, `Map`, índices), `join` o *builders* para el texto, regex sin cuantificadores anidados (o con límite de tiempo y de longitud de entrada). **Mide con un profiler** antes de optimizar. |
| P16 | En paralelo lo independiente (`Promise.all`, `asyncio.gather`), con timeouts y límite de concurrencia. |
| P17 | Compresión (gzip/brotli) y `Cache-Control`/`ETag` en las respuestas. Logs a nivel `INFO` en producción, estructurados y con muestreo en las rutas calientes. |

**Medir antes de optimizar**: define un objetivo (por ejemplo, p95 < 300 ms), mide con un profiler y con APM o *tracing* (OpenTelemetry), y haz una prueba de carga (k6, Locust) antes de dar algo por rápido.

## 🔁 Lógica y peticiones

Regla general: **cada petición al servidor debe tener un motivo**. Abre la pestaña Red del navegador y mira cuántas peticiones hace cada pantalla y cada acción.

| # | Lo correcto |
|---|---|
| G1 | **Una capa de datos con caché y deduplicación** (TanStack Query, SWR, RTK Query, el caché de `fetch` de tu framework o los loaders de React Router y Remix): varios componentes que piden lo mismo comparten una sola petición. Dependencias de efecto estables (valores primitivos, `useCallback`/`useMemo` cuando haga falta). Tras una acción, **invalida solo lo que cambió**. Cabeceras de caché HTTP (`Cache-Control`, `ETag`) en el servidor. |
| G2 | **En paralelo lo que es independiente**: `await Promise.all([a(), b()])`. Para listas, `Promise.all(items.map(...))` con un límite de concurrencia, o mejor un endpoint que acepte varios IDs. Carga los datos de la ruta en el servidor o en el loader, no componente a componente. |
| G3 | **Debounce** de 250–400 ms en buscadores, mínimo 2–3 caracteres y **cancelar la petición anterior**. **Throttle** en scroll y resize. Si los datos son pocos, cárgalos una vez y filtra en el cliente. |
| G4 | En cada efecto que pide datos, **limpieza**: `AbortController` (`return () => controller.abort()`) o una bandera `ignore`. Las librerías de la regla G1 ya lo resuelven. Muestra siempre el resultado de **la última** petición. |
| G5 | Intervalos razonables (30–60 s o más), **pausa con la pestaña oculta** (`document.visibilityState`), espera creciente si no hay cambios y peticiones condicionales (`If-None-Match` → 304). Si de verdad es tiempo real, SSE o WebSocket. |
| G6 | **Filtrar, ordenar y paginar en el servidor** y pedir solo los campos que se usan. Endpoints que devuelven lo que necesita la pantalla en una sola petición (o *batch* por IDs). |
| G7 | Botón **deshabilitado y con estado** («Enviando…») mientras se envía. En el servidor, **clave de idempotencia** (`Idempotency-Key`) o restricciones únicas para que repetir la petición no duplique nada. Los reintentos, solo en operaciones idempotentes. |
| G8 | `` if (!res.ok) throw new Error(`HTTP ${res.status}`) `` antes de leer el cuerpo. **Valida la respuesta con un esquema** (Zod, Valibot) en el límite, igual que validas lo que entra en el servidor. |
| G9 | **Una sola fuente de verdad.** Lo que se puede calcular a partir de otros datos se calcula **al renderizar** (`const total = items.reduce(...)`), con `useMemo` solo si es caro. Ver *You Might Not Need an Effect* (react.dev). |
| G10 | La lógica que responde a una acción va **en el manejador del evento**. Los efectos, solo para sincronizar con sistemas externos (suscripciones, APIs del navegador, widgets de terceros). |
| G11 | **Cláusulas de guarda** al principio (vacío, nulo, fuera de rango) y tests de límites: 0, 1, el máximo, el último elemento, la última página, Unicode. Antes de dar algo por bueno, pregúntate qué pasa con la lista vacía. |
| G12 | Dinero en **enteros de la unidad mínima** (céntimos) o en `Decimal` (Python), `BigDecimal` (Java), `NUMERIC` (SQL). Redondeo explícito y en un solo punto, con la regla que marque la normativa. Formato con `Intl.NumberFormat`. |
| G13 | **UTC en el servidor y en la base de datos**, ISO 8601 con zona (`2026-01-15T10:00:00Z`), fechas sin hora como texto `YYYY-MM-DD` sin convertirlas a `Date`. Convierte a la zona del usuario solo al mostrar (`Intl.DateTimeFormat`, `Temporal`, `date-fns-tz`). En Python, `datetime.now(timezone.utc)`. |
| G14 | **El servidor recalcula y decide**: precios, descuentos, stock y permisos. El cliente solo muestra una estimación. |
| G15 | Índices con `Map`/`Set` (`const byId = new Map(items.map(i => [i.id, i]))`), cálculos invariantes fuera del bucle y memorizar solo lo que se ha medido como lento. |
| G16 | `===` siempre. `??` para valores por defecto (`value ?? 10` respeta el 0 y el texto vacío). Comprobaciones explícitas (`count !== undefined`, `list.length > 0`). |
| G17 | `for…of` con `await` si tiene que ser en orden, `Promise.all` si puede ir en paralelo; nunca `forEach(async)`. Toda promesa con `await` o con `.catch`; activa `@typescript-eslint/no-floating-promises`. |

## 🤖 Proceso con agentes

| # | Lo correcto |
|---|---|
| A1 | **Revisión humana en cada iteración.** Los bucles automáticos de «mejora» tienen límite y punto de control. Repasar la seguridad después de cada cambio grande, no solo al final. |
| A2 | Si no lo entiendes, no lo fusiones: pide a la IA que lo explique o que lo simplifique. |
| A3 | **Pruebas antes de afirmar**: ejecutar los tests, el linter, el comprobador de tipos y la app antes de decir que algo funciona. |
| A4 | **Mínimo privilegio para el agente**: credenciales de desarrollo, sandbox, acciones destructivas con confirmación, secretos fuera de su alcance. |

---

## Configuración recomendada en el repo
- `CLAUDE.md` o `AGENTS.md` con el estilo, las librerías aprobadas, «no modificar tests para que pasen», «no añadir dependencias sin avisar» y «buscar utilidades existentes antes de escribir».
- **Pre-commit**: formateador, linter, comprobación de tipos y detector de secretos (gitleaks).
- **CI**: tests, cobertura de los cambios, SAST (Semgrep, CodeQL), análisis de dependencias (SCA), detector de duplicados, recuento de tests saltados.
- Revisión de cada PR por una persona.
