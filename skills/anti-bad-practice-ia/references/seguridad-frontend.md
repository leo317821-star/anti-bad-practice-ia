# Seguridad en el frontend: malas prácticas de la IA y cómo corregirlas

La regla de fondo: **todo lo que llega al navegador es público y lo puede modificar el usuario**. El código, las variables de entorno incluidas en el bundle, el almacenamiento local y las peticiones se pueden leer y cambiar desde las herramientas de desarrollo. El frontend **muestra**; el servidor (o las reglas de la base de datos) **decide**.

Para la seguridad del servidor, ver S1–S10 en [codigo-antipatrones.md](codigo-antipatrones.md). Los códigos X sirven para enlazar con el escáner y con la [checklist](checklist.md).

## Lo que dicen los datos
- **Escape.tech** analizó unas 5.600 apps hechas con plataformas de *vibe coding* y encontró **más de 2.000 vulnerabilidades graves y unos 400 secretos expuestos** (claves de API y tokens en el código del cliente).
- **Lovable (CVE-2025-48757)**: más de 170 apps generadas dejaban leer y escribir su base de datos Supabase a cualquiera porque faltaban las reglas de acceso por fila (RLS). Otros análisis encuentran que una gran parte de esas apps tenían la RLS desactivada. Moltbook expuso 1,5 millones de tokens por el mismo fallo.
- **XSS**: Snyk mostró que Copilot genera componentes de React con `dangerouslySetInnerHTML` sin sanear, e Infinum encontró `innerHTML` con datos del usuario en código generado. Invicti, tras analizar más de 20.000 apps, ve que los modelos nuevos mejoran pero los mismos fallos siguen siendo muy comunes.
- **polyfill.io (junio de 2024)**: el dominio de un script muy usado cambió de dueño y empezó a inyectar malware en **más de 100.000 webs** que lo cargaban desde su CDN.

---

## 🧨 Inyección (XSS)

| # | Mala práctica | Lo correcto |
|---|---|---|
| X1 | **Meter HTML sin sanear**: `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `dangerouslySetInnerHTML`, `v-html`, `{@html}` o `$(el).html()` con datos del usuario, de la API o de un Markdown. | Texto con `textContent` o dejando que el framework escape (`{valor}` en JSX, `{{ }}` en Vue). Si de verdad hace falta HTML, **sanéalo con DOMPurify** justo antes de insertarlo. Activa **Trusted Types** con la CSP para que el navegador rechace las inserciones sin sanear. |
| X2 | **URLs del usuario en `href` o `src` sin validar**: `javascript:alert(1)` ejecuta código al pulsar. | Analiza con `new URL()` y permite solo `https:`, `http:` y `mailto:`. React avisa de `javascript:`, pero no lo bloquea en todos los casos. |
| X3 | **Ejecutar texto como código**: `eval`, `new Function`, `setTimeout("código")`. | Nunca. `JSON.parse` para datos y funciones normales para la lógica. La CSP sin `'unsafe-eval'` lo bloquea. |

## 🔑 Secretos y datos

| # | Mala práctica | Lo correcto |
|---|---|---|
| X4 | **Secretos en el bundle** (en apps móviles: [apps-moviles.md](apps-moviles.md), Z1–Z16): la clave de OpenAI, Stripe o AWS, o la `service_role` de Supabase, en el código del cliente o en variables `NEXT_PUBLIC_`, `VITE_`, `REACT_APP_`, `PUBLIC_` o `EXPO_PUBLIC_`; el SDK de OpenAI con `dangerouslyAllowBrowser: true`. | **Las variables con esos prefijos se publican.** Las llamadas que necesitan un secreto van por **tu servidor** (route handler, función serverless, *edge function*), que además pone límites de uso. Las claves que sí son públicas (Maps, la `anon` de Supabase) se **restringen por dominio** y por API. Si un secreto llegó al bundle, **rótalo**. Para todo lo demás de las apps con LLM, ver [apps-llm.md](apps-llm.md). |
| X5 | **La base de datos abierta al cliente**: Supabase sin RLS, reglas de Firebase `allow read, write: if true`. | **RLS activada en todas las tablas**, con políticas por usuario (`auth.uid() = user_id`), y **pruébalas con la clave pública**: intenta leer y escribir datos de otro usuario. En Firebase, reglas que comprueban `request.auth`. Revisa también los buckets de almacenamiento. |
| X6 | **Tokens de sesión en `localStorage`** o `sessionStorage`: cualquier script de la página (un XSS, una librería comprometida) los puede robar. | **Cookies `HttpOnly; Secure; SameSite=Lax`** puestas por el servidor. Si usas tokens en JavaScript, en memoria y de vida corta, con el *refresh* en una cookie `HttpOnly`. |
| X7 | **Datos sensibles a la vista**: tokens en la URL, `console.log` de usuarios o tokens, *source maps* públicos en producción, respuestas de API con más campos de los que muestra la pantalla. | Nada sensible en la URL (queda en el historial, en los logs y en el `Referer`). Sin logs de datos personales en el cliente. *Source maps* privados (súbelos a tu herramienta de errores, no los publiques). La API devuelve **solo lo que se muestra**. |

## 🚪 Control de acceso

| # | Mala práctica | Lo correcto |
|---|---|---|
| X8 | **Seguridad solo en la interfaz**: ocultar el botón de «Borrar» o la ruta `/admin` como control de acceso, validar solo en el formulario, calcular el precio en el cliente. | El servidor **comprueba sesión, permiso sobre el recurso y datos** en cada petición (S7, S8, G14). Ocultar cosas en la interfaz es comodidad, no seguridad. |
| X9 | **Redirecciones abiertas**: `location.href = params.get("next")` lleva al usuario a cualquier web (phishing con tu dominio). | Solo **rutas internas relativas** (que empiecen por `/` y no por `//`) o una lista blanca de destinos. |
| X10 | **CSRF** cuando la sesión va en cookie: un formulario en otra web puede hacer acciones en nombre del usuario. | `SameSite=Lax` o `Strict` en la cookie, **token CSRF** en los formularios que cambian datos, o comprobar la cabecera `Origin` en el servidor. Las peticiones que cambian datos, nunca por `GET`. |

## 🌐 Terceros y navegador

| # | Mala práctica | Lo correcto |
|---|---|---|
| X11 | **Scripts de CDN sin control**: `<script src="https://cdn…">` sin `integrity`, dominios de terceros que pueden cambiar de dueño (polyfill.io). | **Instala las dependencias y empaquétalas** con tu build. Si cargas de un CDN, con **SRI** (`integrity="sha384-…" crossorigin="anonymous"`) y versión fija. Pocos scripts de terceros, revisados. |
| X12 | **Sin CSP ni cabeceras de seguridad**, o una CSP con `'unsafe-inline'` y `'unsafe-eval'`. | **CSP estricta con *nonces* o *hashes*** (`script-src 'nonce-…' 'strict-dynamic'`), `object-src 'none'`, `base-uri 'none'`, `frame-ancestors 'none'` (contra el *clickjacking*), y además `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin` y HSTS. Empieza en modo `Report-Only`. |
| X13 | **`postMessage` sin comprobar el origen**, o enviando con `"*"`. | Al recibir, compara `event.origin` con una **lista exacta** y valida `event.data`. Al enviar, indica el origen de destino concreto. |
| X14 | **Enlaces o ventanas externas sin `noopener`** (la página abierta puede cambiar la tuya: *tabnabbing*). | `rel="noopener noreferrer"` en `target="_blank"` y `window.open(url, "_blank", "noopener")`. Los navegadores modernos ya aplican `noopener` a los enlaces, pero no siempre a `window.open`. |
| X15 | **Mezclar objetos con datos del usuario** (*prototype pollution*): `Object.assign` o `merge` profundo con JSON de la URL o de la API. | Valida con un esquema (Zod) y copia solo los campos esperados. Evita `merge` profundo con datos externos; usa `Object.create(null)` o `Map` para diccionarios. |

---

## Lo mínimo antes de publicar
1. Busca en el bundle (`dist/`, `.next/static`) `sk-`, `sk_live_`, `service_role`, `SECRET` y `PRIVATE`: no debe salir nada.
2. Con la clave pública de tu base de datos, intenta leer y escribir datos de otro usuario: debe fallar.
3. Ningún HTML sin sanear (`innerHTML`, `dangerouslySetInnerHTML`, `v-html`).
4. La sesión, en una cookie `HttpOnly`, no en `localStorage`.
5. CSP y cabeceras de seguridad comprobadas (por ejemplo con securityheaders.com u Observatory de Mozilla).
6. Scripts de terceros empaquetados o con SRI.
7. `python scripts/scan.py <ruta>` sin hallazgos X de severidad **alta**.
