# Despliegue y CI/CD: malas prácticas de la IA y cómo corregirlas

La regla de fondo: **publicar tiene que ser aburrido, repetible y reversible.** La IA te deja la app funcionando en tu máquina y luego genera el Dockerfile, el *workflow* de GitHub Actions y los pasos para desplegar copiando el primer ejemplo que encaja: imagen `:latest` ejecutándose como root, el `.env` dentro de la imagen (o en el repo), acciones de terceros con permisos de escritura, despliegue con `git pull` por SSH y sin forma de volver atrás. Todo funciona el primer día; el problema aparece en el primer incidente.

Lo básico está en S1 (secretos en el código), D1 y D2 (paquetes sospechosos y versiones sin fijar) y P3 (migraciones destructivas) de [codigo-antipatrones.md](codigo-antipatrones.md); los *source maps* públicos, en X7 de [seguridad-frontend.md](seguridad-frontend.md); la monitorización después de publicar, en [errores-observabilidad.md](errores-observabilidad.md). Aquí está lo propio de construir, publicar y operar. Los códigos H (de *hosting* y despliegue) sirven para enlazar con el escáner y con la [checklist](checklist.md).

## Lo que dicen los datos
- **Secretos filtrados** (GitGuardian, *State of Secrets Sprawl 2026*): **28,6 millones** de secretos nuevos en commits públicos de GitHub en 2025, un 34 % más que el año anterior y el mayor salto del informe. Los commits coescritos con un asistente de código de IA filtran secretos **a un ritmo aproximadamente doble** que la media. La edición anterior encontró que **el 70 % de los secretos filtrados en 2022 seguía activo dos años después**: borrar el commit no basta, hay que revocar la clave.
- **Cadena de suministro de CI** (marzo de 2025): la acción `tj-actions/changed-files`, usada en más de 23.000 repositorios, fue comprometida **moviendo sus etiquetas de versión** (`@v35`, `@v44`…) a código malicioso que imprimía los secretos de CI en los logs. Los proyectos que fijaban la acción por **SHA de commit** no se vieron afectados.

---

## 🔑 Secretos y repositorio

| # | Mala práctica | Lo correcto |
|---|---|---|
| H1 | **El `.env` en el repositorio**: sin `.gitignore` o sin `.env` en él, claves reales en `.env.example`, `docker-compose.yml` con contraseñas, el secreto «borrado» en un commit posterior pero aún en el historial. | `.env*` en `.gitignore` (salvo `.env.example` **sin valores reales**), los secretos en el gestor del *hosting* o de la CI, y **escáner de secretos** en *pre-commit* y en CI (gitleaks, GitGuardian, *push protection* de GitHub). Si se filtra uno: **revocar y rotar primero**, limpiar el historial después. |
| H2 | **Secretos en la imagen o en los logs**: `ENV API_KEY=...` o `ARG TOKEN` en el Dockerfile (quedan en las capas), `COPY . .` que mete el `.env` en la imagen, `echo ${{ secrets.X }}` en un paso de CI, claves de nube de larga duración guardadas en la CI. | Secretos **en tiempo de ejecución** (variables del orquestador o del *hosting*), *build secrets* (`RUN --mount=type=secret`) para lo que haga falta al construir, `.dockerignore` con `.env`, `.git` y `node_modules`, y **OIDC** para que la CI obtenga credenciales temporales de la nube en vez de claves fijas. |

## ⚙️ Integración continua

| # | Mala práctica | Lo correcto |
|---|---|---|
| H3 | **Sin CI, o una CI que no comprueba nada**: se despliega desde el portátil; el *workflow* solo construye; los tests, el linter o los tipos tienen `continue-on-error: true` o `|| true`; las comprobaciones fallan y se fusiona igual. | **En cada *pull request***: instalar con el lockfile (`npm ci`, `pnpm i --frozen-lockfile`, `uv sync --locked`), tipos, linter, tests y *build*. Todo **obligatorio** para fusionar (*required checks*). Lo que falla de forma intermitente se arregla, no se ignora (Q14). |
| H4 | **Acciones de terceros sin fijar y con permisos de más**: `uses: alguien/accion@v1` o `@main` (la etiqueta se puede mover, como en `tj-actions`), sin bloque `permissions` (el *token* puede escribir en el repo), `permissions: write-all`. | **Fijar las acciones de terceros por SHA de commit** (con la versión en un comentario; `pinact` o Renovate las actualizan), `permissions: contents: read` por defecto y solo lo necesario en cada *job*, y pocas acciones de terceros. |
| H5 | **Inyección en la CI**: `run: echo "${{ github.event.pull_request.title }}"` (un título de PR se ejecuta como comando), `pull_request_target` que hace *checkout* del código del PR y lo ejecuta con los secretos del repo, *runners* propios en repos públicos. | Los datos del evento, **en variables de entorno** (`env: TITULO: ${{ github.event.pull_request.title }}` y luego `"$TITULO"`), nunca interpolados en `run`. `pull_request` para el código de terceros; `pull_request_target` solo sin ejecutar su código. `zizmor` o `actionlint` en CI para detectarlo. |
| H6 | **Rama principal sin proteger**: *push* directo a `main`, *force push*, sin revisión, la IA fusiona sus propios cambios. | **Protección de rama**: PR obligatorio, al menos una revisión humana, comprobaciones obligatorias, sin *force push*, historial lineal si el equipo lo usa. `CODEOWNERS` para las zonas delicadas (infraestructura, pagos, autenticación). |

## 🐳 Imágenes y construcción

| # | Mala práctica | Lo correcto |
|---|---|---|
| H7 | **Dockerfile de ejemplo**: `FROM node:latest` o sin etiqueta, una sola etapa con el compilador y las dependencias de desarrollo, `npm install` en vez de `npm ci`, `curl … \| sh`, imágenes de 1–2 GB. | **Imagen base fijada** (versión concreta, mejor con *digest*) y pequeña (`-slim`, `alpine`, *distroless*), **varias etapas** (construir en una, copiar solo el resultado a la final), instalación con el lockfile y solo las dependencias de producción, y **escaneo de la imagen** (Trivy, Grype, Docker Scout). |
| H8 | **Contenedor como root y con todo abierto**: sin `USER`, sistema de archivos escribible, la base de datos y Redis publicados en todas las interfaces (`ports: "5432:5432"`), sin `HEALTHCHECK` ni límites de memoria. | **`USER` sin privilegios** (`node`, un UID propio), sistema de archivos de solo lectura donde se pueda, la base de datos **solo en la red interna** (sin `ports`, o `127.0.0.1:5432:5432` en local), *health check* (O10) y límites de CPU y memoria. |
| H9 | **El mismo artefacto no llega a producción**: se construye otra vez en el servidor, `git pull && npm install` por SSH, `NODE_ENV` sin `production`, modo depuración activo en producción (S9). | **Construir una vez y promover el mismo artefacto** (imagen con etiqueta inmutable, el SHA del commit) de pruebas a producción. Configuración por variables de entorno, `NODE_ENV=production`, sin herramientas de depuración ni *source maps* públicos (X7). |

## 🚀 Publicar y volver atrás

| # | Mala práctica | Lo correcto |
|---|---|---|
| H10 | **Desplegar a mano y sin vuelta atrás**: pasos en la cabeza de una persona, sin forma de volver a la versión anterior, despliegues el viernes por la tarde con todo a la vez. | **Despliegue automático** desde la rama principal (o con un botón), **vuelta atrás en un paso** (a la imagen anterior), despliegues pequeños y frecuentes, y para lo arriesgado *feature flags* o despliegue progresivo (*canary*, porcentaje de usuarios). |
| H11 | **Migraciones que rompen el despliegue**: la migración borra o renombra una columna que la versión antigua (aún en marcha) sigue usando, se ejecuta en cada arranque de cada instancia a la vez, sin copia de seguridad (P3). | **Migraciones compatibles hacia atrás** en pasos (ampliar, migrar datos, contraer en un despliegue posterior), ejecutadas **una vez** como paso del despliegue, con copia de seguridad previa y probadas antes con una copia de los datos. |
| H12 | **Entornos mezclados**: sin entorno de pruebas, el desarrollo contra la base de datos de producción, *previews* de cada PR públicas y conectadas a datos reales o con las claves de producción. | **Entornos separados** (local, pruebas, producción) con **sus propias claves y bases de datos**; datos de prueba o anonimizados fuera de producción; *previews* con su base de datos o datos falsos, y protegidas con contraseña si muestran algo privado. |

## 🏗️ Infraestructura y mantenimiento

| # | Mala práctica | Lo correcto |
|---|---|---|
| H13 | **Infraestructura hecha a clics**: servidores, DNS, *buckets* y permisos creados en la consola, sin registro; nadie sabe cómo reconstruirlo. | **Infraestructura como código** (Terraform/OpenTofu, Pulumi, la configuración del *hosting* en el repo), revisada en PR como el resto del código, y el estado guardado de forma remota y cifrada. |
| H14 | **Recursos expuestos**: *buckets* públicos (`public-read`), SSH o la base de datos abiertos a `0.0.0.0/0`, paneles de administración (Adminer, phpMyAdmin, el *dashboard* de la cola) accesibles desde internet, IAM con `*`. | **Cerrado por defecto**: *buckets* privados con URLs firmadas para compartir, la base de datos en una red privada, acceso administrativo por VPN, bastión o el acceso gestionado del proveedor, y permisos mínimos (sin `Action: "*"`). |
| H15 | **Dependencias que nadie actualiza**: sin Dependabot ni Renovate, avisos de seguridad sin leer, una actualización enorme cada dos años, *scripts* de instalación (`postinstall`) de cualquier paquete. | **Actualizaciones automáticas** en PR pequeños (Dependabot o Renovate) con la CI como red, **auditoría** en CI (`npm audit --audit-level=high`, `pip-audit`, `osv-scanner`) y, donde se pueda, *scripts* de instalación desactivados o aprobados uno a uno. |
| H16 | **Sin copias probadas ni límites de gasto** (el coste en detalle: [coste-nube.md](coste-nube.md), H17–H32): copias de seguridad que nunca se han restaurado, sin alertas de presupuesto, autoescalado sin máximo, una función o un bucle que dispara la factura en una noche. | **Copias automáticas con restauración probada** (cada cierto tiempo, en otro entorno), objetivos de recuperación definidos, **alertas de presupuesto** y límites de autoescalado y de concurrencia. |

---

## Prompt útil

> Prepara el despliegue sin secretos en el repo ni en la imagen: `.env*` en `.gitignore` y `.dockerignore`, secretos en el *hosting* y OIDC para la nube. Dockerfile con imagen base fijada, varias etapas, `npm ci`, usuario sin privilegios y `HEALTHCHECK`. CI en cada PR con lockfile, tipos, linter, tests y *build*, todo obligatorio; acciones de terceros fijadas por SHA, `permissions: contents: read` y ningún `${{ github.event.* }}` dentro de `run`. Construye una vez y promueve la misma imagen; vuelta atrás en un paso; migraciones compatibles hacia atrás. Entornos separados, nada abierto a `0.0.0.0/0`, Dependabot o Renovate y alertas de presupuesto.

Ejecuta `python scripts/scan.py <ruta>`: los hallazgos H señalan lo que se puede detectar en el código (`.env` sin ignorar, secretos en `ENV`/`ARG` o impresos en la CI, proyectos sin CI, comprobaciones con `continue-on-error` o `|| true`, acciones sin fijar por SHA, *workflows* sin `permissions` o con `write-all`, `${{ github.event.* }}` dentro de `run`, `pull_request_target` con *checkout* del PR, `npm install` en CI o en el Dockerfile, `FROM` sin versión o `:latest`, contenedores como root, `COPY . .` sin `.dockerignore`, `curl | sh`, bases de datos publicadas en `docker-compose`, `public-read` y `0.0.0.0/0` en Terraform, y proyectos sin Dependabot ni Renovate).
