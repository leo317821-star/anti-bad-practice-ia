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
