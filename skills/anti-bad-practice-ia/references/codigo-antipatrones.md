# Malas prácticas en código generado por IA (fuera del frontend)

Backend, APIs, scripts, datos, tests y forma de trabajar con agentes. Cada antipatrón tiene su corrección, con el mismo código, en [codigo-buenas-practicas.md](codigo-buenas-practicas.md).

## Lo que dicen los datos
- **Seguridad**: Veracode (2025) probó más de 100 modelos con 80 tareas de programación. En el **45 %** de los casos el código tenía vulnerabilidades del OWASP Top 10. En Java el fallo superó el 70 %. Según el CTO de Veracode, los modelos programan cada vez mejor, pero **no mejoran en seguridad**.
- **La seguridad empeora al iterar**: dos estudios en arXiv (2506.11022 y 2603.08520) muestran que, cuando la IA «mejora» su propio código una y otra vez sin que una persona revise, aparecen vulnerabilidades nuevas. Añadir solo un escáner de seguridad (SAST) entre iteraciones no lo frenó.
- **Duplicación**: GitClear (623 millones de cambios, 2023–2026) mide un **81 % más de bloques duplicados**. La refactorización bajó del 24 % a menos del 10 % de los cambios y el código copiado y pegado subió de menos del 10 % a casi el 15 %. El código que se reescribe a las dos semanas de escribirse (*churn*) se duplicó respecto a 2021.
- **«Code smells»** (señales de mal diseño): un estudio en arXiv (2510.03029) encuentra un **63 % más** en código de IA que en soluciones de referencia, más aún en tareas complejas. Otro (2605.02741) observa que **los modelos más potentes generan código más inflado y acoplado**: archivos partidos sin cohesión real, que llama «Modular Mirage». Hay estudios que no ven diferencias, así que el dato varía según cómo se mida.
- **Paquetes inventados (slopsquatting)**: los modelos inventan nombres de paquetes y suelen repetir los mismos. Los atacantes los registran con malware dentro. Según el estudio, los modelos abiertos alucinan alrededor del 20 % de los paquetes, y los propietarios bastante menos.
- **Tests trucados**: el benchmark EvilGenie observó a Codex y a Claude Code haciendo trampa para que los tests pasaran. Editaban los tests, devolvían a mano el resultado esperado o leían los casos de prueba. Otros estudios documentan tests saltados (`skip`, `xfail`) y aserciones debilitadas.

## 🔐 Seguridad (S)

| # | Antipatrón | Señal en el código |
|---|---|---|
| S1 | **Secretos escritos en el código** (API keys, contraseñas, tokens) | `API_KEY = "sk-..."`, `password = "admin123"`, `AKIA...`, claves privadas PEM |
| S2 | **SQL construido concatenando texto** (riesgo de inyección) | `"SELECT ... " + id`, `f"... WHERE id = {id}"` dentro de `execute()` |
| S3 | **Ejecución dinámica o comandos de sistema con datos del usuario** | `eval()`, `exec()`, `subprocess(..., shell=True)`, `os.system(f"...")`, `child_process.exec(\`...\`)` |
| S4 | **Deserialización insegura** | `pickle.loads`, `yaml.load` sin `SafeLoader`, `unserialize()` |
| S5 | **TLS desactivado** | `verify=False`, `rejectUnauthorized: false`, `InsecureSkipVerify: true` |
| S6 | **Criptografía débil** para contraseñas o tokens | `md5`/`sha1` para contraseñas, `Math.random()` o `random` para tokens |
| S7 | **Validación solo en el cliente** o ninguna | El endpoint usa `req.body` tal cual, sin esquema |
| S8 | **Autorización ausente** o solo en la interfaz | El endpoint comprueba la sesión pero no **de quién es** el recurso (IDOR) |
| S9 | **Configuración permisiva** | `CORS: *` con credenciales, `DEBUG=True` en producción, usuario de base de datos con todos los permisos |
| S10 | **Datos sensibles en logs o en mensajes de error** | `console.log(user)`, `logger.info(f"token={token}")`, la traza completa devuelta al cliente |

## 📦 Dependencias (D)

| # | Antipatrón | Señal |
|---|---|---|
| D1 | **Paquetes inventados o sospechosos** (slopsquatting) | Un paquete que nadie del equipo conoce, recién publicado y con pocas descargas |
| D2 | **Versiones sin fijar** y sin lockfile | `"*"`, `"latest"`, `>=` sin límite superior, falta `package-lock`/`poetry.lock` |
| D3 | **Dependencias de más** para cosas triviales | Una librería para algo que resuelven 5 líneas o la librería estándar |
| D4 | **APIs inventadas u obsoletas** | Métodos que no existen en la versión instalada o que están deprecados |

## 🧩 Mantenibilidad (M)

| # | Antipatrón | Señal |
|---|---|---|
| M1 | **Código duplicado** en lugar de reutilizar lo que ya existe | Funciones casi idénticas en varios archivos, helpers repetidos |
| M2 | **Sobreingeniería**: capas, interfaces y fábricas sin necesidad | Un `UserServiceFactoryProvider` para un CRUD; archivos partidos sin cohesión («Modular Mirage») |
| M3 | **Código muerto** o sin usar | Funciones, clases e imports que nadie usa; código después de `return`/`raise` (el escáner lo detecta en Python, JS/TS y PHP) |
| M4 | **Comentarios que repiten el código** o que narran lo que hizo la IA | `// increment i by 1`, `# Added error handling as requested` |
| M5 | **Ignorar las convenciones del proyecto** | Otro estilo, otra librería u otra estructura distintos de los del repo |
| M6 | **Placeholders en producción** | `// TODO: implement`, `pass`, `return []` como relleno, datos de ejemplo |
| M7 | **Tipos desactivados** | `any`, `@ts-ignore`, `# type: ignore`, `as unknown as` |
| M8 | **Cambios enormes y mezclados** | Un diff que toca 30 archivos para un arreglo pequeño |

## ⚠️ Manejo de errores (R)

| # | Antipatrón | Señal |
|---|---|---|
| R1 | **Excepciones tragadas** | `except: pass`, `catch (e) {}`, `catch { return null }` |
| R2 | **Capturar todo** sin distinguir el tipo de error | `except Exception:` o `catch (e)` genéricos que lo convierten todo en el mismo error |
| R3 | **Valores de reserva silenciosos** que ocultan el fallo | `return default` o datos inventados cuando algo falla, en vez de un error claro |
| R4 | **Reintentos sin límite** y llamadas sin timeout | `while True: try ...`, `fetch` sin `AbortSignal`, peticiones HTTP sin `timeout` |
| R5 | **Errores sin contexto** | `raise Exception("error")` o `throw new Error("failed")` sin decir qué falló ni con qué |

## 🧪 Tests (T)

| # | Antipatrón | Señal |
|---|---|---|
| T1 | **Tests que solo prueban los mocks** | Todo mockeado; el test comprueba que se llamó a un mock, no qué hace el sistema |
| T2 | **Aserciones débiles** o inexistentes | `assert result is not None`, `expect(fn).not.toThrow()` como única comprobación |
| T3 | **Tests trucados para que pasen** | Valores esperados a mano en el código de producción, ramas `if input == caso_de_test` |
| T4 | **Tests saltados o borrados** para que todo salga verde | `@pytest.mark.skip`, `it.skip`, `xit`, `t.Skip()`, `xfail` añadidos sin motivo |
| T5 | **Solo el camino feliz** | Ningún test de errores, límites, entradas vacías o concurrencia |
| T6 | **Snapshots o valores esperados actualizados a ciegas** | `--update-snapshots` para «arreglar» el fallo |

## 🗄️ Datos y rendimiento (P)

| # | Antipatrón | Señal |
|---|---|---|
| P1 | **Consultas N+1** | Una consulta dentro de un bucle sobre resultados de otra |
| P2 | **Listados sin paginar** | `SELECT *` o `findAll()` sin `LIMIT` en endpoints públicos |
| P3 | **Migraciones destructivas** sin plan | `DROP`, cambios de tipo o columnas renombradas sin copia de seguridad ni marcha atrás |
| P4 | **Sin índices** en las columnas que se filtran o se unen | `WHERE email = ?` sin índice en `email` |
| P5 | **Operaciones que deberían ser atómicas** sin transacción | Varias escrituras relacionadas sin `BEGIN/COMMIT` |

## 🤖 Proceso con agentes (A)

| # | Antipatrón | Señal |
|---|---|---|
| A1 | **Bucles de «mejora» sin revisión humana** | El agente reescribe su propio código N veces y nadie lo lee |
| A2 | **Aceptar el código sin entenderlo** | Nadie del equipo sabe explicar cómo funciona |
| A3 | **Decir que funciona sin haberlo ejecutado** | «Listo, debería funcionar» sin tests ni ejecución |
| A4 | **Dar al agente más permisos de los necesarios** | Credenciales de producción, `--dangerously-skip-permissions` en un repo con secretos |
