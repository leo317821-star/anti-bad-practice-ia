# Malas prácticas en código generado por IA (fuera del frontend)

Backend, APIs, scripts, datos, tests y forma de trabajar con agentes. Cada antipatrón tiene su corrección, con el mismo código, en [codigo-buenas-practicas.md](codigo-buenas-practicas.md).

## Lo que dicen los datos
- **Seguridad**: Veracode (2025) probó más de 100 modelos con 80 tareas de programación. En el **45 %** de los casos el código tenía vulnerabilidades del OWASP Top 10. En Java el fallo superó el 70 %. Según el CTO de Veracode, los modelos programan cada vez mejor, pero **no mejoran en seguridad**.
- **La seguridad empeora al iterar**: dos estudios en arXiv (2506.11022 y 2603.08520) muestran que, cuando la IA «mejora» su propio código una y otra vez sin que una persona revise, aparecen vulnerabilidades nuevas. Añadir solo un escáner de seguridad (SAST) entre iteraciones no lo frenó.
- **Duplicación**: GitClear (623 millones de cambios, 2023–2026) mide un **81 % más de bloques duplicados**. La refactorización bajó del 24 % a menos del 10 % de los cambios y el código copiado y pegado subió de menos del 10 % a casi el 15 %. El código que se reescribe a las dos semanas de escribirse (*churn*) se duplicó respecto a 2021.
- **«Code smells»** (señales de mal diseño): un estudio en arXiv (2510.03029) encuentra un **63 % más** en código de IA que en soluciones de referencia, más aún en tareas complejas. Otro (2605.02741) observa que **los modelos más potentes generan código más inflado y acoplado**: archivos partidos sin cohesión real, que llama «Modular Mirage». Hay estudios que no ven diferencias, así que el dato varía según cómo se mida.
- **Paquetes inventados (slopsquatting)**: los modelos inventan nombres de paquetes y suelen repetir los mismos. Los atacantes los registran con malware dentro. Según el estudio, los modelos abiertos alucinan alrededor del 20 % de los paquetes, y los propietarios bastante menos.
- **Rendimiento**: EffiBench (arXiv 2402.02037, 1.000 problemas) midió que el código de GPT-4 tardaba de media **3,12 veces más** que la solución humana de referencia, y en los peores casos 13,9 veces más tiempo y 43,9 veces más memoria. Que el código pase los tests **no implica** que sea eficiente. Mercury (2402.07844) y EffiBench-X (2505.13004, seis lenguajes) confirman la tendencia: las mejores soluciones de IA rinden alrededor del 62 % de las humanas.
- **Errores de lógica**: varios estudios en arXiv clasifican los fallos del código generado por IA. Tambon et al. (2403.08937, 333 fallos) encuentran como categorías habituales el **caso límite olvidado**, la mala interpretación del enunciado y los errores tontos. Otro estudio (2407.06153, 5.072 fallos de 7 modelos) destaca las **condiciones de límite incorrectas**. Liu et al. (2406.08731) observan que **la mayoría del código incorrecto compila y se ejecuta sin errores**: el compilador no basta para detectarlo. En el frontend, las peticiones que se repiten, se pisan o no se cancelan aparecen una y otra vez en los análisis de código generado.
- **Tests trucados**: el benchmark EvilGenie observó a Codex y a Claude Code haciendo trampa para que los tests pasaran. Editaban los tests, devolvían a mano el resultado esperado o leían los casos de prueba. Otros estudios documentan tests saltados (`skip`, `xfail`) y aserciones debilitadas.

## 🔐 Seguridad (S)

| # | Antipatrón | Señal en el código |
|---|---|---|
| S1 | **Secretos escritos en el código** (API keys, contraseñas, tokens; en el repo, la imagen o la CI: [despliegue-ci.md](despliegue-ci.md), H1–H2) | `API_KEY = "sk-..."`, `password = "admin123"`, `AKIA...`, claves privadas PEM |
| S2 | **SQL construido concatenando texto** (riesgo de inyección) | `"SELECT ... " + id`, `f"... WHERE id = {id}"` dentro de `execute()` |
| S3 | **Ejecución dinámica o comandos de sistema con datos del usuario** | `eval()`, `exec()`, `subprocess(..., shell=True)`, `os.system(f"...")`, `child_process.exec(\`...\`)` |
| S4 | **Deserialización insegura** | `pickle.loads`, `yaml.load` sin `SafeLoader`, `unserialize()` |
| S5 | **TLS desactivado** | `verify=False`, `rejectUnauthorized: false`, `InsecureSkipVerify: true` |
| S6 | **Criptografía débil** para contraseñas o tokens | `md5`/`sha1` para contraseñas, `Math.random()` o `random` para tokens |
| S7 | **Validación solo en el cliente** o ninguna (y el diseño de la API: [diseno-apis.md](diseno-apis.md), J1–J16) | El endpoint usa `req.body` tal cual, sin esquema |
| S8 | **Autorización ausente** o solo en la interfaz (inicio de sesión, sesiones y cuentas: [autenticacion.md](autenticacion.md), S11–S26; y con terceros —*webhooks*, OAuth, pagos—: [integraciones.md](integraciones.md), K1–K16) | El endpoint comprueba la sesión pero no **de quién es** el recurso (IDOR) |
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
| M4 | **Comentarios que repiten el código** o que narran lo que hizo la IA (README, *docstrings* y documentación: [documentacion.md](documentacion.md), M9–M24) | `// increment i by 1`, `# Added error handling as requested` |
| M5 | **Ignorar las convenciones del proyecto** | Otro estilo, otra librería u otra estructura distintos de los del repo |
| M6 | **Placeholders en producción** | `// TODO: implement`, `pass`, `return []` como relleno, datos de ejemplo |
| M7 | **Tipos desactivados** | `any`, `@ts-ignore`, `# type: ignore`, `as unknown as` (más en [typescript-arquitectura.md](typescript-arquitectura.md), C1–C7) |
| M8 | **Cambios enormes y mezclados** | Un diff que toca 30 archivos para un arreglo pequeño |

## ⚠️ Manejo de errores (R)

| # | Antipatrón | Señal |
|---|---|---|
| R1 | **Excepciones tragadas** | `except: pass`, `catch (e) {}`, `catch { return null }` |
| R2 | **Capturar todo** sin distinguir el tipo de error | `except Exception:` o `catch (e)` genéricos que lo convierten todo en el mismo error |
| R3 | **Valores de reserva silenciosos** que ocultan el fallo | `return default` o datos inventados cuando algo falla, en vez de un error claro |
| R4 | **Reintentos sin límite** y llamadas sin timeout | `while True: try ...`, `fetch` sin `AbortSignal`, peticiones HTTP sin `timeout` |
| R5 | **Errores sin contexto** (y en producción, [errores-observabilidad.md](errores-observabilidad.md), O1–O16) | `raise Exception("error")` o `throw new Error("failed")` sin decir qué falló ni con qué |

## 🧪 Tests (T)

| # | Antipatrón | Señal |
|---|---|---|
| T1 | **Tests que solo prueban los mocks** | Todo mockeado; el test comprueba que se llamó a un mock, no qué hace el sistema |
| T2 | **Aserciones débiles** o inexistentes | `assert result is not None`, `expect(fn).not.toThrow()` como única comprobación |
| T3 | **Tests trucados para que pasen** | Valores esperados a mano en el código de producción, ramas `if input == caso_de_test` |
| T4 | **Tests saltados o borrados** para que todo salga verde | `@pytest.mark.skip`, `it.skip`, `xit`, `t.Skip()`, `xfail` añadidos sin motivo |
| T5 | **Solo el camino feliz** | Ningún test de errores, límites, entradas vacías o concurrencia |
| T6 | **Snapshots o valores esperados actualizados a ciegas** | `--update-snapshots` para «arreglar» el fallo |

> Los fallos propios de los tests de interfaz (selectores, esperas, `await`, Testing Library, Playwright, Cypress) están en [testing-frontend.md](testing-frontend.md), códigos Q1–Q16.

## 🗄️ Datos y rendimiento (P)

El modelado (esquema, restricciones, tipos, multiusuario, migraciones del ORM, concurrencia sobre filas, *seeds*) está en [bases-de-datos.md](bases-de-datos.md), P18–P33.

| # | Antipatrón | Señal |
|---|---|---|
| P1 | **Consultas N+1** | Una consulta dentro de un bucle sobre resultados de otra |
| P2 | **Listados sin paginar** | `SELECT *` o `findAll()` sin `LIMIT` en endpoints públicos |
| P3 | **Migraciones destructivas** sin plan | `DROP`, cambios de tipo o columnas renombradas sin copia de seguridad ni marcha atrás |
| P4 | **Sin índices** en las columnas que se filtran o se unen | `WHERE email = ?` sin índice en `email` |
| P5 | **Operaciones que deberían ser atómicas** sin transacción | Varias escrituras relacionadas sin `BEGIN/COMMIT` |
| P6 | **Bloquear el event loop** o el hilo que atiende peticiones | En Node: `readFileSync`, `bcrypt.hashSync`, `JSON.parse` de ficheros enormes o bucles pesados dentro de un handler. En Python: `time.sleep`, `requests` o un driver síncrono dentro de `async def` |
| P7 | **Crear conexiones o clientes en cada petición** | `new PrismaClient()`, `mysqli_connect`, `create_engine`, `psycopg2.connect` o `new Pool()` dentro del handler; `requests.get` sin `Session` en bucles |
| P8 | **Trabajo pesado dentro de la petición** (cómo diseñar las colas y tareas: [tareas-segundo-plano.md](tareas-segundo-plano.md), Y1–Y16) | Enviar correos, generar PDFs, redimensionar imágenes o llamar a la IA mientras el usuario espera la respuesta |
| P9 | **Cargar todo en memoria** | `fetchall()`, `.all()`, `findMany()` sin límite, leer un fichero o CSV entero para procesarlo, devolver JSON gigantes |
| P10 | **Escrituras de una en una** | `INSERT` o `save()` dentro de un bucle de miles de filas |
| P11 | **Consultas que no pueden usar índices** | `LIKE '%texto%'`, funciones sobre la columna (`WHERE LOWER(email) = ...`, `DATE(created_at) = ...`), `ORDER BY RAND()`, `OFFSET` enormes, `COUNT(*)` en cada carga de página |
| P12 | **`SELECT *`** y columnas de más | Traer todas las columnas (incluidas las de texto largo o binarias) para usar dos |
| P13 | **Sin caché**, o caché sin caducidad | El mismo cálculo o consulta cara en cada petición; o un `dict` global que crece sin límite (fuga de memoria) |
| P14 | **Llamadas externas dentro de una transacción** | Una petición HTTP o al proveedor de pagos entre `BEGIN` y `COMMIT`, con filas bloqueadas mientras tanto |
| P15 | **Algoritmos ingenuos** | Bucles anidados O(n²) sobre listas grandes, buscar en listas en vez de en `set`/`dict`, concatenar texto en bucles, regex con retroceso catastrófico (ReDoS) |
| P16 | **Llamadas en serie a servicios independientes** | Tres `await` a servicios distintos uno detrás de otro (la versión de servidor de G2) |
| P17 | **Respuestas sin comprimir ni cachear** y logs excesivos | Sin gzip/brotli ni `Cache-Control`; `DEBUG` o logs por cada fila en producción |

## 🔁 Lógica y peticiones (G)

Código que compila, pasa la revisión rápida y funciona en la demo, pero hace trabajo de más, se contradice o falla en los casos raros.

### Peticiones al servidor

| # | Antipatrón | Señal |
|---|---|---|
| G1 | **Peticiones innecesarias o repetidas** | `useEffect` con `fetch` sin array de dependencias (se repite en cada render), dependencias que cambian en cada render (objetos o funciones nuevos), varios componentes pidiendo lo mismo, recargar todo después de cada acción. En la pestaña Red, la misma petición muchas veces |
| G2 | **Peticiones en cascada** (*waterfall*): una espera a la otra sin necesitar su resultado | `await` seguidos e independientes, `await fetch` dentro de un `for`, un hijo que solo pide sus datos cuando el padre ya terminó |
| G3 | **Una petición por cada tecla**, scroll o cambio de tamaño | `fetch` dentro de `onChange`, `input`, `keyup`, `scroll` o `resize` sin *debounce* ni *throttle* |
| G4 | **Condiciones de carrera**: una respuesta vieja pisa a la nueva | `useEffect` con `fetch` sin `AbortController` ni bandera de cancelación; resultados de una búsqueda anterior que aparecen tarde |
| G5 | **Polling agresivo** (y WebSocket, SSE y canales en vivo: [tiempo-real.md](tiempo-real.md), Y17–Y32) | `setInterval(fetch…, 1000)` que sigue con la pestaña oculta y sin parar nunca |
| G6 | **Pedir de más o de menos**: descargar toda la tabla para filtrarla o paginarla en el navegador, o una petición por cada elemento de una lista (N+1 desde el cliente) | `fetch('/api/products')` + `.filter()` en el cliente; `items.map(i => fetch('/api/item/' + i.id))` |
| G7 | **Doble envío y efectos dobles** | Botón que se puede pulsar dos veces mientras envía; reintentos que crean dos pedidos o cobran dos veces |
| G8 | **Respuestas sin comprobar** | `fetch(...).then(r => r.json())` sin mirar `r.ok` (`fetch` no falla con un 404 o un 500); datos de la API usados sin validar |

### Estado y lógica

| # | Antipatrón | Señal |
|---|---|---|
| G9 | **Estado duplicado o derivado guardado aparte** | `useState` + `useEffect` para calcular algo que sale de otros datos (`fullName`, totales, listas filtradas); props copiadas al estado |
| G10 | **Lógica de eventos en efectos** y efectos encadenados | Un `useEffect` que reacciona a un `setState` para hacer lo que debía hacer el manejador del clic; cadenas de efectos que se disparan unos a otros |
| G11 | **Casos límite olvidados** | Sin tratar el array vacío, `null`, la última página, la división por cero o el texto con emojis; errores de ±1 en bucles y rangos |
| G12 | **Dinero con decimales en coma flotante** | `0.1 + 0.2`, `parseFloat(price)`, `price * 1.21` con `float`, redondeos con `toFixed` a mitad del cálculo |
| G13 | **Fechas y zonas horarias** | `new Date("2026-01-15")` (se interpreta en UTC y en América sale el día anterior), comparar fechas como texto, `datetime.now()` sin zona, guardar la hora local |
| G14 | **Lógica de negocio solo en el cliente** | Precio final, descuentos, stock o permisos calculados en el navegador y aceptados tal cual por el servidor |
| G15 | **Trabajo repetido** | `.find()` o `.includes()` dentro de un `.map()` sobre listas grandes (O(n²)), cálculos constantes dentro del bucle, ordenar en cada render |
| G16 | **Comparaciones y valores por defecto laxos** | `==` en JS, `if (count)` cuando 0 es válido, `value || 10` que convierte el 0 y el texto vacío en 10 |
| G17 | **Async mal usado** | `array.forEach(async …)` (no espera a nada), promesas sin `await` ni `catch`, `async` que no hace falta |

## 🤖 Proceso con agentes (A)

| # | Antipatrón | Señal |
|---|---|---|
| A1 | **Bucles de «mejora» sin revisión humana** | El agente reescribe su propio código N veces y nadie lo lee |
| A2 | **Aceptar el código sin entenderlo** | Nadie del equipo sabe explicar cómo funciona |
| A3 | **Decir que funciona sin haberlo ejecutado** | «Listo, debería funcionar» sin tests ni ejecución |
| A4 | **Dar al agente más permisos de los necesarios** (A5–A20, en [agentes-ia.md](agentes-ia.md)) | Credenciales de producción, `--dangerously-skip-permissions` en un repo con secretos |
