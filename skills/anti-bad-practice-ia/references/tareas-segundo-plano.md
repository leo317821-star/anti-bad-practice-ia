# Tareas en segundo plano: malas prácticas de la IA y cómo corregirlas

La regla de fondo: **una tarea en segundo plano se ejecutará dos veces, a destiempo o ninguna; el diseño tiene que aguantar las tres.** Las colas entregan «al menos una vez», los *cron* se solapan, los procesos se reinician a mitad y los despliegues cambian el código con tareas viejas en la cola. La IA escribe tareas como si fueran una función normal: `setTimeout` para «enviar el email en 5 minutos», una promesa sin `await` en una función *serverless*, un `setInterval` en el servidor web que corre en cada réplica, el objeto entero del usuario dentro del mensaje, reintentos infinitos y ningún aviso cuando algo falla.

Esta es la familia **Y** (trabajo asíncrono); el tiempo real (WebSocket, SSE, canales) sigue en [tiempo-real.md](tiempo-real.md), Y17–Y32. Lo básico ya está en P8 (usar colas para el trabajo pesado) de [codigo-buenas-practicas.md](codigo-buenas-practicas.md), J8 (operaciones largas con `202`) de [diseno-apis.md](diseno-apis.md), K2 (*webhooks* idempotentes y en cola) y K4 (cobros con clave de idempotencia) de [integraciones.md](integraciones.md), G7 (efectos dobles) de [codigo-antipatrones.md](codigo-antipatrones.md), O11 y O13 (tareas que fallan en silencio y apagado brusco) de [errores-observabilidad.md](errores-observabilidad.md) y P27 (operaciones atómicas) de [bases-de-datos.md](bases-de-datos.md).

## Lo que dicen los datos
- **Ni el planificador promete una sola ejecución**: la documentación de Kubernetes dice que un CronJob crea su tarea «aproximadamente una vez» por horario, que **a veces se crean dos o ninguna**, y que por eso las tareas **deben ser idempotentes**. Además, `concurrencyPolicy` es `Allow` por defecto: si una ejecución tarda más que el intervalo, se solapa con la siguiente.
- **Las colas tampoco**: las colas estándar de Amazon SQS entregan cada mensaje **al menos una vez**, y la documentación pide diseñar las aplicaciones para que procesar un mensaje dos veces no cause problemas.
- **Pasa en productos maduros**: Adobe Commerce publicó un parche (ACP2E-5059) porque **dos *cron* de emails ejecutándose a la vez enviaban dos veces la confirmación del mismo pedido**.

---

## 📬 Dónde y cómo se ejecuta

| # | Mala práctica | Lo correcto |
|---|---|---|
| Y1 | **Trabajo «en segundo plano» sin cola**: `setTimeout(enviarEmail, 5 * 60_000)`, una promesa sin `await` (`enviarEmail(user)` y responder), `threading.Thread` o `asyncio.create_task` en la petición. Se pierde en cada reinicio, despliegue o escalado a cero, y en *serverless* la función se congela al responder. | **Una cola persistente** (BullMQ, Celery, RQ, Sidekiq, pg-boss, Graphile Worker, Inngest, Trigger.dev, SQS, Cloud Tasks) con *workers* aparte. En *serverless*, lo corto con `waitUntil`/`after()` y lo que importa, a la cola. |
| Y2 | **Tareas programadas dentro del servidor web**: `setInterval` o `node-cron` en el proceso de la API (con 3 réplicas se ejecuta 3 veces; con escalado a cero, ninguna), `@app.on_event("startup")` con un bucle infinito. | **Un único planificador**: el *cron* de la plataforma (Vercel Cron, Cloud Scheduler, CronJob de Kubernetes, GitHub Actions para lo no crítico) o el planificador de la cola (*repeatable jobs*, Celery beat) **una sola vez**, con un bloqueo si puede haber varias instancias. |
| Y3 | **Ejecuciones que se solapan**: un *cron* cada 5 minutos que a veces tarda 7, `concurrencyPolicy` sin fijar, dos *workers* que cogen el mismo lote, el *cron* añadido otra vez en cada despliegue. | **`concurrencyPolicy: Forbid`** (o equivalente), **bloqueo** (`pg_try_advisory_lock`, `SELECT … FOR UPDATE SKIP LOCKED`, Redis con caducidad), y reclamar el trabajo fila a fila marcándola como «en proceso». |
| Y4 | **Tareas encoladas antes de que exista lo que procesan**: encolar «enviar factura» dentro de la transacción que crea el pedido (el *worker* la coge antes del `COMMIT` y no encuentra el pedido) o después del `COMMIT` sin garantía (si el proceso muere entre medias, la tarea no existe). | **Encolar después del `COMMIT`** (`transaction.on_commit`, `afterCommit`) y, si no se puede perder, **patrón *outbox***: guardar el evento en una tabla dentro de la misma transacción y que otro proceso lo publique. O una cola sobre la propia base de datos (pg-boss, Graphile Worker, Solid Queue). |

## 🔁 Repetición y fallos

| # | Mala práctica | Lo correcto |
|---|---|---|
| Y5 | **Tareas que no aguantan repetirse**: «cobrar la suscripción», «enviar el email», «sumar puntos» sin comprobar si ya se hizo; un reintento tras un fallo a medias repite lo que ya salió bien. | **Idempotentes**: clave única por efecto (`job_id`, `pedido_id + tipo`) guardada con `UNIQUE`, comprobar el estado antes de actuar, clave de idempotencia al llamar a pagos (K4) y pasos divididos en tareas pequeñas que se puedan repetir. |
| Y6 | **Reintentos sin criterio**: infinitos o ninguno, sin espera creciente (el servicio caído recibe una avalancha), reintentar errores que nunca se arreglarán solos (datos inválidos, 400, 404). | **Reintentos limitados** (3–10) con **espera exponencial y *jitter***, solo para errores transitorios (red, 429, 5xx), y los errores permanentes directamente a fallidos. |
| Y7 | **Fallos que desaparecen**: tareas que agotan los reintentos y se borran, sin cola de mensajes fallidos (*dead letter queue*), sin alerta, sin forma de volver a lanzarlas (O11); `removeOnFail: true`. | **Cola de fallidos** con el error y el contexto, **alerta** cuando crece, panel (Bull Board, Flower, el de Sidekiq) y **reintento manual** después de corregir la causa. |
| Y8 | **Mensajes envenenados**: un mensaje que siempre hace fallar al *worker* (o lo tumba) y vuelve a la cola una y otra vez, bloqueando las demás tareas. | **Límite de entregas** por mensaje, separación a la cola de fallidos al superarlo, y capturar errores por tarea para que una no tumbe el proceso. |

## 📦 Contenido y tamaño

| # | Mala práctica | Lo correcto |
|---|---|---|
| Y9 | **Mensajes que llevan el objeto entero**: el usuario, el pedido o el fichero completo dentro de la tarea (datos viejos cuando se procesa, mensajes enormes, datos personales y secretos copiados en Redis y en los logs de la cola). | **Solo identificadores** (`{ pedidoId }`) y leer el estado actual al procesar; ficheros en almacenamiento de objetos y en la tarea solo su clave; nada de *tokens* ni contraseñas en el mensaje. |
| Y10 | **Tareas gigantes**: «procesar a los 2 millones de usuarios» en una sola tarea que tarda horas, no se puede reanudar y, si falla, empieza de cero; cargar todo en memoria. | **Dividir en lotes** (una tarea que encola tareas de 500), procesar por cursor (`WHERE id > ?`), guardar el progreso para **reanudar** y fijar un ***timeout* por tarea**. |
| Y11 | **Cambiar el formato de las tareas con tareas en la cola**: desplegar un *worker* que espera `{ orderId }` cuando la cola aún tiene `{ order_id }`, renombrar o borrar una tarea que todavía tiene mensajes pendientes. | **Formatos versionados** o compatibles hacia atrás, el *worker* nuevo acepta los dos formatos durante la transición, y retirar un tipo de tarea solo cuando su cola está vacía. |

## ⚙️ Operación

| # | Mala práctica | Lo correcto |
|---|---|---|
| Y12 | **Sin límites de concurrencia**: 200 *workers* llamando a la vez a una API con límite de 10 por segundo (todos reciben 429), una tarea pesada que agota las conexiones de la base de datos, un cliente grande que bloquea a los demás. | **Concurrencia y ritmo limitados** por cola y por proveedor (`limiter` de BullMQ, `rate_limit` de Celery), **colas separadas por prioridad** y **reparto justo** por cliente. |
| Y13 | **Tareas sin *timeout* ni latido**: una tarea colgada ocupa el *worker* para siempre; el *timeout* de visibilidad de la cola es menor que lo que tarda la tarea (otro *worker* la coge a la vez); nadie sabe si el *cron* dejó de ejecutarse. | ***Timeout* por tarea**, visibilidad o bloqueo mayor que la duración y renovado en las largas, y **latido** (*heartbeat*: Healthchecks.io, Cronitor, Sentry Crons) que avisa si una tarea programada no se ejecuta (O11). |
| Y14 | ***Workers* que se pierden tareas al apagarse**: el proceso muere con `SIGKILL` a mitad de tarea (O13), Celery con `acks_late` desactivado confirma el mensaje antes de procesarlo, el despliegue reinicia los *workers* sin esperar. | **Apagado ordenado**: dejar de coger tareas, terminar las actuales dentro del plazo, y **confirmar el mensaje después de procesarlo** (`acks_late=True`, `task_reject_on_worker_lost`), aceptando que alguna se repetirá (Y5). |
| Y15 | **Horarios mal pensados**: `0 0 * * *` en UTC para «a medianoche del cliente», tareas a las 02:30 que el cambio de hora salta o repite, todos los *cron* a la hora en punto. | **Zona horaria explícita** cuando el horario es del usuario, evitar la franja del cambio de hora, y **repartir** las ejecuciones (minutos aleatorios, *jitter*). |
| Y16 | **Cada tarea, su propia infraestructura**: Redis para BullMQ, RabbitMQ para otra cosa, Kafka para eventos y un servicio de *cron* externo en una app con un usuario por minuto. | **La infraestructura más simple que aguante la carga medida**: una cola sobre Postgres (pg-boss, Graphile Worker, Solid Queue, Oban) o la de la plataforma; Kafka y similares solo con un volumen que lo justifique (P33). |

---

## Prompt útil

> Todo trabajo que no deba bloquear la respuesta va a una cola persistente con *workers* aparte, nunca `setTimeout`, promesas sin `await` ni hilos en la petición. Las tareas programadas, en un único planificador, sin solaparse (bloqueo o `concurrencyPolicy: Forbid`). Encola después del `COMMIT` (o patrón *outbox*). Cada tarea es idempotente (clave única por efecto), recibe solo identificadores, tiene *timeout*, reintentos limitados con espera exponencial solo para errores transitorios, y acaba en una cola de fallidos con alerta. Lotes pequeños y reanudables para el trabajo grande. Concurrencia limitada por proveedor. Confirma el mensaje después de procesarlo y apaga los *workers* de forma ordenada. Latido para cada *cron*.

Ejecuta `python scripts/scan.py <ruta>`: los hallazgos Y1–Y16 señalan lo que se puede detectar en el código (`setTimeout` de minutos u horas, `setInterval`/`node-cron`/`cron.schedule` en el servidor web, hilos o tareas sueltas en los manejadores de Python, CronJob de Kubernetes sin `concurrencyPolicy`, colas con `attempts` muy altos, sin espera exponencial o con `removeOnFail: true`, Celery sin `acks_late`, objetos enteros del usuario o la petición dentro de la tarea y `transaction.on_commit` olvidado al encolar dentro de `atomic()`).
