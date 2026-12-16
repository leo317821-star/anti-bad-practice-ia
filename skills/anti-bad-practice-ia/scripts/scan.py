#!/usr/bin/env python3
"""Escáner de malas prácticas de código generado por IA (skill anti-bad-practice-ia).

Busca dos tipos de problemas:
  * Frontend: señales de UI "AI slop" y fallos funcionales o de accesibilidad
    (códigos V*, E*, F* de references/antipatrones.md, W* de
    references/accesibilidad.md, B* de references/seo.md, N* de
    references/rendimiento-frontend.md y Q* de references/testing-frontend.md).
  * Apps que usan un LLM: códigos I* de references/apps-llm.md.
  * TypeScript y arquitectura del frontend: códigos C* de
    references/typescript-arquitectura.md.
  * Errores y observabilidad en producción: códigos O* de
    references/errores-observabilidad.md.
  * Despliegue y CI/CD: códigos H* de references/despliegue-ci.md.
  * Integraciones de terceros (pagos, webhooks, OAuth, email, APIs): códigos K*
    de references/integraciones.md.
  * Diseño de APIs: códigos J* de references/diseno-apis.md.
  * Internacionalización: códigos U* de references/internacionalizacion.md.
  * Trabajar con agentes de IA (instrucciones, permisos, MCP, CI): códigos A*
    de references/agentes-ia.md.
  * Bases de datos y modelado: códigos P18–P33 de references/bases-de-datos.md.
  * Autenticación y cuentas: códigos S11–S26 de references/autenticacion.md.
  * Tareas en segundo plano (colas, cron, workers): códigos Y1–Y16 de references/tareas-segundo-plano.md.
  * Tiempo real (WebSocket, SSE, Socket.IO): códigos Y17–Y32 de references/tiempo-real.md.
  * Privacidad técnica (minimización, URLs, analítica, session replay, retención): códigos L16–L31 de
    references/privacidad-tecnica.md.
  * Apps móviles (React Native, Expo, Flutter, nativas): códigos Z* de references/apps-moviles.md.
  * Documentación generada por IA (README, comentarios, docstrings, licencias): códigos M9–M24 de
    references/documentacion.md.
  * Coste en la nube (presupuestos, logs, almacenamiento, escalado, CI): códigos H17–H32 de references/coste-nube.md.
  * Código en general: seguridad, dependencias, errores, tests y mantenibilidad
    (códigos S*, D*, R*, T*, M*, P* de references/codigo-antipatrones.md).

Es heurístico: un hallazgo es una pista para revisar, no un error seguro.
Solo usa la librería estándar. Para ignorar una línea concreta, añade el
comentario `anti-slop: ignore` en esa línea.

Uso:
    python scan.py <ruta> [<ruta> ...] [--json] [--min alta|media|baja]

Código de salida: 1 si hay hallazgos de severidad alta, 0 en otro caso.
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import re
import sys
from dataclasses import dataclass

FRONT_EXTS = {".html", ".htm", ".css", ".scss", ".sass", ".less", ".js", ".jsx",
              ".ts", ".tsx", ".mjs", ".cjs", ".vue", ".svelte", ".astro", ".mdx"}
CODE_EXTS = {".py", ".go", ".java", ".kt", ".rb", ".php", ".cs", ".rs",
             ".swift", ".scala", ".sql", ".sh", ".bash", ".ps1",
             ".yml", ".yaml", ".toml", ".ini", ".env", ".tf", ".prisma", ".dart", ".gradle", ".kts"}
EXTS = FRONT_EXTS | CODE_EXTS
EXTRA_FILES = {"package.json", "Dockerfile", ".env", "firestore.rules", "storage.rules", "database.rules.json",
               ".htaccess", "_headers", "vercel.json", "netlify.toml", "nginx.conf", "web.config", "firebase.json",
               "robots.txt", "sitemap.xml", "_redirects", "tsconfig.json", "jsconfig.json",
               ".gitignore", ".dockerignore", "renovate.json", "renovate.json5", ".renovaterc", ".renovaterc.json",
               "app.json", "eas.json", "AndroidManifest.xml", "network_security_config.xml", "Info.plist",
               "README.md", "readme.md", "README", "LICENSE", "LICENSE.md", "LICENSE.txt", "CONTRIBUTING.md"}
DOC_FILES = {"readme.md", "readme", "license", "license.md", "license.txt", "contributing.md"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", ".nuxt",
             ".svelte-kit", ".astro", "out", "coverage", ".turbo", ".vercel",
             "vendor", ".cache", ".venv", "venv", "env", "__pycache__",
             "target", ".mypy_cache", ".pytest_cache", ".tox", "bin", "obj"}
SEV_ORDER = {"baja": 0, "media": 1, "alta": 2}
IGNORE_MARK = "anti-slop: ignore"

PURPLE_HEX = r"#(?:7c3aed|8b5cf6|a855f7|9333ea|6366f1|4f46e5|6d28d9|a78bfa|c084fc|818cf8)\b"
# Valores de ejemplo que no son secretos reales
PLACEHOLDER = re.compile(r"your|example|changeme|change_me|xxx|placeholder|dummy|"
                         r"<[^>]*>|\$\{|\{\{|process\.env|os\.environ|getenv|"
                         r"\*\*\*|test|fake|sample|redacted", re.IGNORECASE)


@dataclass
class Rule:
    id: str
    sev: str
    msg: str
    fix: str
    pattern: re.Pattern
    exclude: re.Pattern | None = None  # si el texto encontrado lo cumple, no es hallazgo
    context: re.Pattern | None = None  # la línea además debe cumplir esto


def r(p: str, flags: int = re.IGNORECASE) -> re.Pattern:
    return re.compile(p, flags)


# Reglas por línea
LINE_RULES = [
    Rule("V1", "media", "Degradado morado/índigo por defecto",
         "Usa neutros + un acento sacado de la marca (buenas-practicas.md §V1)",
         r(r"\b(?:from|via|to)-(?:purple|violet|indigo|fuchsia)-\d{2,3}\b"
           r"|(?:linear|radial|conic)-gradient\([^)]*(?:purple|violet|indigo|" + PURPLE_HEX[1:] + r")")),
    Rule("V2", "media", "Texto con degradado",
         "Texto sólido; jerarquía con tamaño/peso",
         r(r"\bbg-clip-text\b|background-clip\s*:\s*text")),
    Rule("V3", "baja", "Inter como fuente (revisa que no sea la única)",
         "Máx. 2 familias: una display con carácter + una de lectura",
         r(r"font-family\s*:[^;]*\bInter\b|\bInter\s*\(\s*\{|fonts\.googleapis\.com/css2?\?family=Inter\b")),
    Rule("V6", "baja", "Glassmorphism (backdrop-blur)",
         "Superficies sólidas salvo que haya algo detrás que ver",
         r(r"\bbackdrop-blur(?:-\w+)?\b|backdrop-filter\s*:\s*blur")),
    Rule("V7", "baja", "Radio muy grande",
         "Un único radio coherente (--radius)",
         r(r"\brounded-(?:2xl|3xl)\b")),
    Rule("V10", "media", "Animación decorativa (rebote/escala en hover)",
         "Movimiento con función, 150–250 ms, transform/opacity",
         r(r"\banimate-bounce\b|\bhover:scale-1\d\d\b|\bhover:-translate-y-\d")),
    Rule("V10", "media", "transition: all",
         "Anima propiedades concretas (transform, opacity)",
         r(r"transition\s*:\s*all\b|\btransition-all\b")),
    Rule("V11", "media", "Valor arbitrario fuera de tokens",
         "Usa la escala de espaciado/color de los tokens",
         r(r"\b(?:p|px|py|pt|pb|pl|pr|m|mx|my|mt|mb|ml|mr|gap|w|h|top|left|right|bottom|text|rounded)-\[\d+(?:\.\d+)?px\]")),
    Rule("F1", "alta", "Enlace o acción muerta",
         "<a href> real para navegar, <button> para acciones",
         r(r"""href\s*=\s*["'](?:#|javascript:void\(0\);?)?["']|onClick=\{\s*\(\)\s*=>\s*\{\s*\}\s*\}""")),
    Rule("F1", "alta", "Elemento no interactivo con onClick",
         "Usa <button type=\"button\"> (accesible por teclado)",
         r(r"<(?:div|span|li|img)\b[^>]*\bon[Cc]lick\b")),
    Rule("F4", "alta", "Outline eliminado (revisa que haya :focus-visible)",
         "Añade un anillo de foco visible con :focus-visible",
         r(r"outline\s*:\s*(?:none|0)\b|\boutline-none\b")),
    Rule("F5", "alta", "<img> sin alt",
         "alt descriptivo, o alt=\"\" si es decorativa",
         re.compile(r"<img\b(?![^>]*\balt\s*=)[^>]*>", re.IGNORECASE)),
    Rule("F17", "alta", "Zoom bloqueado en el viewport",
         "width=device-width, initial-scale=1, sin user-scalable=no ni maximum-scale (WCAG 1.4.4)",
         r(r"""<meta\b[^>]*name=["']viewport["'][^>]*(?:user-scalable\s*=\s*(?:no|0)|maximum-scale\s*=\s*1(?:\.0)?\b)""")),
    Rule("V13", "media", "Texto diminuto (< 12 px)",
         "Cuerpo ≥ 16 px y nada por debajo de 12 px; mejor en rem",
         r(r"font-size\s*:\s*(?:[0-9]|1[01])(?:\.\d+)?px\b|\btext-\[(?:[0-9]|1[01])px\]")),
    Rule("V13", "media", "Tamaño raíz reducido (62.5 % / 10px)",
         "Deja el tamaño raíz del navegador y usa rem directamente",
         r(r"^\s*html\s*\{[^}]*font-size\s*:\s*(?:62\.5%|10px)")),
    Rule("F16", "media", "width: 100vw (provoca scroll horizontal)",
         "width: 100% (100vw incluye la barra de scroll)",
         r(r"(?<![-\w])(?:min-)?width\s*:\s*100vw\b|\bw-screen\b")),
    Rule("E9", "baja", "100vh (en móvil corta el contenido)",
         "100dvh o 100svh, con 100vh solo como respaldo",
         r(r"^(?!.*(?:dvh|svh)).*(?:(?<![-\w])(?:min-)?height\s*:\s*100vh\b|\b(?:min-)?h-screen\b)")),
    Rule("F11", "baja", "confirm()/alert() del navegador",
         "Errores en línea y «Deshacer» en vez de «¿Seguro?»; si hace falta, <dialog>",
         r(r"(?<![\w.])(?:window\.)?(?:confirm|alert)\s*\(")),
    # --- Seguridad del frontend (references/seguridad-frontend.md) ---
    Rule("X1", "alta", "HTML insertado sin sanear (riesgo de XSS)",
         "textContent o el escape del framework; si hace falta HTML, DOMPurify.sanitize()",
         r(r"\.(?:innerHTML|outerHTML)\s*\+?=(?!=)\s*(?![\"'`]\s*[\"'`]\s*;?\s*$)|\binsertAdjacentHTML\s*\(|\bdocument\.write(?:ln)?\s*\(|\bdangerouslySetInnerHTML\b|\bv-html\s*=|\{@html\s"),
         context=r(r"^(?!.*(?:DOMPurify|sanitize|purify))")),
    Rule("X3", "alta", "setTimeout/setInterval con texto (se ejecuta como código)",
         "Pasa una función, no un string",
         r(r"\bset(?:Timeout|Interval)\s*\(\s*[\"'`]")),
    Rule("X4", "alta", "SDK de OpenAI en el navegador (expone la clave)",
         "Llama a la API desde tu servidor; nunca dangerouslyAllowBrowser",
         r(r"dangerouslyAllowBrowser\s*:\s*true")),
    Rule("X4", "alta", "service_role de Supabase en código del cliente",
         "La service_role salta la RLS: solo en el servidor",
         r(r"service_?role", re.IGNORECASE)),
    Rule("X6", "media", "Token de sesión en localStorage/sessionStorage",
         "Cookie HttpOnly; Secure; SameSite=Lax puesta por el servidor",
         r(r"""\b(?:local|session)Storage\.setItem\(\s*[\"'`][\w.-]*(?:token|jwt|auth|session|access|refresh|bearer)""")),
    Rule("X9", "media", "Redirección con un destino que viene de la URL (redirección abierta)",
         "Solo rutas internas que empiecen por / (no //) o una lista blanca",
         r(r"""(?:location(?:\.href)?\s*=|location\.(?:assign|replace)\(|router\.(?:push|replace)\(|redirect\()\s*[^;]*(?:searchParams|URLSearchParams|query\.|params\.get|\.get\(\s*[\"'](?:next|redirect\w*|return\w*|url|to|dest\w*|continue)[\"'])""")),
    Rule("X11", "alta", "Script de polyfill.io (dominio comprometido en 2024)",
         "Quítalo; los polyfills, empaquetados en tu build",
         r(r"polyfill\.io")),
    Rule("X11", "media", "Script de CDN sin integrity (SRI)",
         "Empaquétalo con tu build o añade integrity=\"sha384-…\" crossorigin=\"anonymous\"",
         r(r"""<script\b(?![^>]*\bintegrity=)(?![^>]*polyfill\.io)[^>]*\bsrc=["']https?://(?:cdn\.|unpkg\.com|cdnjs\.|code\.jquery\.com|stackpath\.|maxcdn\.|ajax\.googleapis\.com)""")),
    Rule("X12", "media", "CSP con 'unsafe-eval' o 'unsafe-inline' en scripts",
         "CSP estricta con nonces o hashes y 'strict-dynamic'",
         r(r"script-src[^;\"]*'unsafe-(?:eval|inline)'")),
    Rule("X13", "media", "postMessage a cualquier origen (\"*\")",
         "Indica el origen de destino concreto",
         r(r"""\.postMessage\([^;]*,\s*[\"']\*[\"']\s*\)""")),
    Rule("X14", "baja", "target=\"_blank\" sin rel=\"noopener\"",
         "rel=\"noopener noreferrer\"",
         r(r"""<a\b(?![^>]*\brel=["'][^"']*noopener)[^>]*target=["']?_blank""")),
    Rule("F13", "baja", "Texto de enlace o botón genérico",
         "Verbo + objeto, o el destino del enlace («Ver precios», «Reservar cita»)",
         r(r">\s*(?:haz\s+)?(?:clic|click)\s+(?:aqu[ií]|here)\s*<|>\s*(?:leer|saber|ver)\s+m[aá]s\s*<|>\s*(?:read|learn)\s+more\s*<|>\s*here\s*<")),
    # --- Accesibilidad (references/accesibilidad.md) ---
    Rule("W1", "media", "Elemento nativo reinventado con div/span y role",
         "Usa el elemento nativo: <button>, <a href>, <input type=\"checkbox\">…",
         r(r"""<(?:div|span|li|p|section)\b[^>]*\brole\s*=\s*["'{]*(?:button|link|checkbox|radio|switch|tab)\b""")),
    Rule("W2", "alta", "aria-hidden=\"true\" en un elemento enfocable",
         "Nunca ocultes lo enfocable; para ocultarlo a todos, hidden o inert",
         r(r"""<(?:a|button|input|select|textarea|summary)\b[^>]*\baria-hidden\s*=\s*["'{]*true|\baria-hidden\s*=\s*["'{]*true\b[^>]*\btab[iI]ndex\s*=\s*["'{]*0|\btab[iI]ndex\s*=\s*["'{]*0\b[^>]*\baria-hidden\s*=\s*["'{]*true""")),
    Rule("W2", "media", "role=\"presentation\"/\"none\" en un elemento interactivo",
         "Quita el rol: anula la semántica del control",
         r(r"""<(?:a|button|input|select|textarea)\b[^>]*\brole\s*=\s*["']?(?:presentation|none)\b""")),
    Rule("W3", "alta", "Botón o enlace sin nombre accesible (vacío o solo icono)",
         "Texto visible, texto .sr-only o aria-label; el icono con aria-hidden=\"true\"",
         r(r"""<(button|a)\b(?![^>]*\b(?:aria-label|aria-labelledby|title)\s*=)[^>]*>\s*(?:<i\b[^>]*>\s*</i>\s*|<svg\b(?:(?!<title|</svg>).)*</svg>\s*|<[A-Z]\w*\b[^>]*/>\s*|<img\b(?![^>]*\balt\s*=\s*["'][^"']+["'])[^>]*>\s*)?</\1>""")),
    Rule("W7", "media", "tabindex positivo (rompe el orden de tabulación)",
         "Solo tabindex=\"0\" o \"-1\"; ordena el DOM como se lee",
         r(r"""\btab[iI]ndex\s*=\s*(?:["']\s*|\{\s*)?[1-9]""")),
    Rule("W11", "media", "Campo con placeholder y sin etiqueta asociada",
         "<label for> visible (el placeholder no es una etiqueta)",
         r(r"""<input\b(?![^>]*\b(?:id|aria-label|aria-labelledby)\s*=)(?![^>]*type\s*=\s*["']?(?:hidden|submit|button|image|reset))[^>]*\bplaceholder\s*="""),
         context=r(r"^(?!.*<label\b)")),
    Rule("W12", "media", "alt genérico o con el nombre del archivo",
         "Describe lo que aporta la imagen en ese contexto; alt=\"\" si es decorativa",
         r(r"""\balt\s*=\s*["'](?:image|imagen|img|photo|foto|picture|pic|logo|icon|icono|banner|graphic|untitled|placeholder|[\w-]+\.(?:png|jpe?g|webp|gif|svg|avif))["']""")),
    Rule("W12", "baja", "alt que empieza por «imagen de» / «image of»",
         "Ya se anuncia como imagen: describe directamente el contenido",
         r(r"""\balt\s*=\s*["'](?:(?:una\s+)?(?:imagen|foto(?:graf[ií]a)?)\s+de|(?:an?\s+)?(?:image|picture|photo)\s+of)\b""")),
    Rule("W13", "alta", "Audio o vídeo que se reproduce solo con sonido",
         "autoplay solo con muted y controls; mejor sin autoplay",
         r(r"""<(?:video|audio)\b(?![^>]*\bmuted\b)[^>]*\bautoplay\b""")),
    Rule("W13", "baja", "Carrusel con avance automático",
         "Botón de pausa visible (WCAG 2.2.2) o sin autoplay",
         r(r"""\bautoplay\s*[:=]\s*(?:\{\s*\{|\{\s*delay|true|\{\s*true)|data-(?:bs-)?ride\s*=\s*["']carousel"""),
         context=r(r"swiper|carousel|slider|splide|slick|embla|keen", re.IGNORECASE)),
    # --- SEO (references/seo.md) ---
    Rule("B2", "media", "noindex en la página (¿copiado del entorno de pruebas?)",
         "Sin noindex en producción; decídelo por variable de entorno solo para staging",
         r(r"""<meta\b[^>]*name\s*=\s*["'](?:robots|googlebot)["'][^>]*content\s*=\s*["'][^"']*\bnoindex|\brobots\s*:\s*\{[^}]*\bindex\s*:\s*false|\brobots\s*:\s*["'][^"']*noindex""")),
    Rule("B3", "media", "Rutas con almohadilla (#/): el buscador no las indexa como páginas",
         "Router con History API (createBrowserRouter, createWebHistory)",
         r(r"\b(?:HashRouter|createHashRouter|createWebHashHistory|createHashHistory)\b|href\s*=\s*[\"']#/")),
    Rule("B3", "baja", "Navegación con onClick en vez de un enlace",
         "<a href> o <Link> del framework, para que el buscador siga el enlace",
         r(r"""<(?:div|span|li|button|tr|article)\b[^>]*\bon[Cc]lick\s*=\s*\{?\s*\(?\)?\s*=>\s*(?:router\.push|navigate|(?:window\.)?location(?:\.href)?\s*=)""")),
    Rule("B5", "media", "Redirección con <meta http-equiv=\"refresh\">",
         "Redirección 301 en el servidor (vercel.json, _redirects, .htaccess…)",
         r(r"""<meta\b[^>]*http-equiv\s*=\s*["']?refresh""")),
    Rule("B6", "media", "canonical u og:url apuntando a un dominio de preview",
         "URL absoluta del dominio real; el dominio de preview con noindex o redirigido",
         r(r"""(?:rel\s*=\s*["']canonical["'][^>]*|og:url["'][^>]*content\s*=\s*["']|\b(?:canonical|metadataBase|siteUrl|site)\s*[:=]\s*(?:new URL\()?["'`])https?://[\w.-]+\.(?:lovable\.app|vercel\.app|netlify\.app|pages\.dev|bolt\.new|replit\.app|webcontainer\.io|onrender\.com|herokuapp\.com)""")),
    Rule("B6", "baja", "canonical con URL relativa",
         "canonical absoluto: https://dominio/ruta",
         r(r"""<link\b[^>]*rel\s*=\s*["']canonical["'][^>]*href\s*=\s*["'](?!https?:|\{|\$)""")),
    Rule("B7", "media", "Título de la plantilla en los metadatos",
         "Un título único y descriptivo por ruta (metadata / generateMetadata)",
         r(r"""\btitle\s*:\s*["'`](?:Create Next App|Vite \+ \w+|React App|Nuxt App|SvelteKit App|My App|Document)["'`]|description\s*:\s*["'`]Generated by create next app""")),
    Rule("B10", "media", "og:image con URL relativa (las redes no la cargan)",
         "og:image absoluta (https://…), 1200 × 630 px",
         r(r"""(?:property|name)\s*=\s*["'](?:og:image|twitter:image)["'][^>]*content\s*=\s*["'](?!https?:|\{|\$)""")),
    Rule("B14", "baja", "<meta name=\"keywords\"> (Google no la usa)",
         "Quítala; escribe con las palabras que usa la gente al buscar",
         r(r"""<meta\b[^>]*name\s*=\s*["']keywords["']""")),
    Rule("B15", "media", "Código de hreflang inválido",
         "Códigos ISO con guion: es, es-MX, en-GB (no es_ES ni en-UK); añade x-default",
         r(r"""\bhref[lL]ang\s*=\s*["'](?:[a-z]{2}_[A-Za-z]{2}|en-UK)["']""")),
    # --- Rendimiento del frontend (references/rendimiento-frontend.md) ---
    Rule("N1", "media", "moment.js (sin mantenimiento, ~300 KB)",
         "Intl.DateTimeFormat, o date-fns / dayjs",
         r(r"""(?:from\s+|require\(\s*)["']moment(?:-timezone)?["']""")),
    Rule("N1", "media", "lodash entero importado",
         "Importa la función (lodash-es/debounce) o usa lo que trae JavaScript",
         r(r"""import\s+(?:_|\*\s+as\s+_|lodash)\s+from\s+["']lodash(?:-es)?["']|import\s*\{[^}]*\}\s*from\s*["']lodash["']|require\(\s*["']lodash["']\s*\)""")),
    Rule("N1", "baja", "jQuery en un proyecto moderno",
         "querySelector, classList, fetch y addEventListener ya lo cubren",
         r(r"""(?:from\s+|require\(\s*)["']jquery["']|<script\b[^>]*src\s*=\s*["'][^"']*jquery[\w.-]*\.js""")),
    Rule("N2", "media", "import * de una librería de iconos o utilidades (arrastra el paquete entero)",
         "Importa cada icono o función por su nombre",
         r(r"""import\s+\*\s+as\s+\w+\s+from\s+["'](?:lucide-react|lucide-vue-next|react-icons(?:/\w+)?|@mui/icons-material|@heroicons/react/[\w/]+|react-feather|@tabler/icons-react|@phosphor-icons/react|date-fns|lodash-es|ramda|rxjs)["']""")),
    Rule("N6", "media", "@import remoto en el CSS (petición en cascada que bloquea)",
         "<link> en el HTML o el recurso empaquetado y alojado por ti",
         r(r"""@import\s+(?:url\(\s*)?["']?https?://""")),
    Rule("N6", "alta", "Versión de desarrollo de React/Vue en la página",
         "Compilación de producción (react.production.min.js, vue.global.prod.js)",
         r(r"""<script\b[^>]*src\s*=\s*["'][^"']*(?:react(?:-dom)?\.development\.js|vue(?:\.global)?\.js["'])""")),
    Rule("N8", "media", "key aleatoria (recrea el elemento en cada render)",
         "key estable y única: el id del dato",
         r(r"""\bkey\s*=\s*\{\s*(?:Math\.random\(\)|crypto\.randomUUID\(\)|Date\.now\(\)|uuid\w*\(\)|nanoid\(\))""")),
    Rule("N8", "baja", "key con el índice del array",
         "key={item.id}: con el índice se mezclan los estados al reordenar o borrar",
         r(r"""(?:\bkey\s*=\s*\{\s*`?\$?\{?|:key\s*=\s*["'])\s*(?:i|idx|index|ix)\s*\}?`?\s*[}"']""")),
    Rule("N10", "baja", "Transición sobre una propiedad de layout (repinta en cada fotograma)",
         "Anima solo transform y opacity",
         r(r"""transition(?:-property)?\s*:\s*(?:[^;{}]*,\s*)?(?:width|height|top|left|right|bottom|margin[\w-]*|padding[\w-]*|max-height)\b""")),
    Rule("N10", "baja", "Listener de scroll/touch/wheel sin { passive: true }",
         "{ passive: true }, o IntersectionObserver para saber qué está en pantalla",
         r(r"""addEventListener\(\s*["'](?:scroll|touchstart|touchmove|wheel)["']"""),
         context=r(r"^(?!.*passive)")),
    Rule("N12", "baja", "GIF animado (pesa unas 10 veces más que un vídeo)",
         "<video autoplay muted loop playsinline> en MP4/WebM",
         r(r"""(?:src|srcset|url\()\s*=?\s*["']?[^"' )]*\.gif\b""")),
    Rule("N12", "baja", "Imagen grande en base64 dentro del código",
         "Archivo aparte (se cachea y no bloquea el CSS/JS); base64 solo para iconos diminutos",
         r(r"""data:image/(?:png|jpe?g|webp|gif);base64,[A-Za-z0-9+/=]{4000,}""")),
    Rule("N13", "baja", "Font Awesome completo (cientos de iconos para usar unos pocos)",
         "Iconos como SVG sueltos o importados uno a uno",
         r(r"""font-?awesome[^"']*/(?:css/)?all(?:\.min)?\.css|@fortawesome/fontawesome-free/css/all""")),
]

EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿⭐✨]")
EMOJI_CTX = re.compile(r"<(?:button|h[1-6]|li|span|div|a)\b[^>]*>[^<]*" + EMOJI.pattern
                       + r"|icon\s*[:=]\s*[\"'`]?" + EMOJI.pattern)

SQL = r"(?:SELECT|INSERT|UPDATE|DELETE)\b"

# Reglas de código general (backend, scripts, config). Ver codigo-antipatrones.md
CODE_RULES = [
    # --- Seguridad ---
    Rule("S1", "alta", "Posible secreto escrito en el código",
         "Variables de entorno / gestor de secretos; si se subió, rótalo",
         r(r"""\b\w*(?:api[_-]?key|secret|passw(?:or)?d|pwd|token|auth[_-]?key|private[_-]?key|client[_-]?secret)\w*["']?\s*[:=]\s*["'][^"'\s]{8,}["']"""),
         exclude=PLACEHOLDER),
    Rule("S1", "alta", "Clave o token con formato real (AWS, OpenAI, GitHub, Slack, Stripe, Google)",
         "Sácalo del código, rótalo y añade un detector de secretos (gitleaks)",
         re.compile(r"\bAKIA[0-9A-Z]{16}\b|\bsk-(?:proj-|ant-)?[A-Za-z0-9_\-]{20,}|\bgh[pousr]_[A-Za-z0-9]{30,}"
                    r"|\bxox[bpas]-[A-Za-z0-9\-]{10,}|\b[sr]k_live_[A-Za-z0-9]{16,}|\bAIza[0-9A-Za-z_\-]{35}")),
    Rule("S1", "alta", "Clave privada en el repositorio",
         "Nunca subas claves privadas; usa un gestor de secretos",
         re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----")),
    Rule("S2", "alta", "SQL construido con texto (riesgo de inyección)",
         "Consultas parametrizadas u ORM",
         r(r"""\.(?:execute|executemany|query|raw|exec|prepare)\s*\(\s*f["'][^"']*""" + SQL +
           r"""|"\s*""" + SQL + r"""[^"]*"\s*(?:\+|%\s*[\(\w]|\.format\()"""
           r"""|'\s*""" + SQL + r"""[^']*'\s*(?:\+|%\s*[\(\w]|\.format\()"""
           r"""|`\s*""" + SQL + r"""[^`]*\$\{""")),
    Rule("S3", "alta", "Ejecución dinámica de código (eval/exec/new Function)",
         "Elimina eval; usa una lista blanca de operaciones",
         re.compile(r"(?<![\w.])(?:eval|exec)\s*\(|\bnew\s+Function\s*\(")),
    Rule("S3", "alta", "Comando de sistema a través de shell",
         "Pasa argumentos como lista, sin shell (subprocess.run([...]), execFile)",
         re.compile(r"shell\s*=\s*True|\bos\.system\s*\(|\bos\.popen\s*\("
                    r"|child_process['\"]?\)?\.exec(?:Sync)?\s*\(|\bexecSync\s*\(\s*`")),
    Rule("S4", "alta", "Deserialización insegura",
         "JSON o yaml.safe_load; nunca pickle con datos externos",
         re.compile(r"\bpickle\.loads?\s*\(|\byaml\.load\s*\((?![^)]*SafeLoader)|\bunserialize\s*\(")),
    Rule("S5", "alta", "Verificación TLS desactivada",
         "Verifica siempre TLS; configura tu CA en vez de desactivarlo",
         re.compile(r"verify\s*=\s*False\b|rejectUnauthorized\s*:\s*false|InsecureSkipVerify\s*:\s*true"
                    r"|NODE_TLS_REJECT_UNAUTHORIZED\s*=\s*['\"]?0|CURLOPT_SSL_VERIFYPEER\s*,\s*(?:false|0)")),
    Rule("S6", "media", "Hash débil (MD5/SHA-1)",
         "Contraseñas: argon2id/bcrypt/scrypt; integridad: SHA-256+",
         re.compile(r"hashlib\.(?:md5|sha1)\s*\(|createHash\(\s*['\"](?:md5|sha1)['\"]|\bMessageDigest\.getInstance\(\s*\"(?:MD5|SHA-?1)\"",
                    re.IGNORECASE)),
    Rule("S6", "media", "Aleatoriedad no criptográfica para algo sensible",
         "secrets.token_urlsafe / crypto.randomBytes / crypto.randomUUID",
         re.compile(r"Math\.random\s*\(\)|\brandom\.(?:random|randint|choice)\s*\("),
         context=r(r"token|secret|password|passwd|otp|nonce|salt|session|api[_-]?key|reset")),
    Rule("S9", "media", "DEBUG activado",
         "Desactívalo en producción (configúralo por entorno)",
         re.compile(r"\bDEBUG\s*[:=]\s*True\b|app\.run\([^)]*debug\s*=\s*True")),
    Rule("S9", "media", "CORS abierto a cualquier origen",
         "Lista concreta de orígenes permitidos",
         r(r"""Access-Control-Allow-Origin["']?\s*[:,]\s*["']\*|\borigins?\s*[:=]\s*\[?\s*["']\*["']""")),
    Rule("S10", "media", "Posible dato sensible en logs",
         "Redacta tokens/contraseñas/datos personales antes de registrar",
         r(r"(?:console\.(?:log|info|debug|error)|print|logger?\.\w+|logging\.\w+|log\.\w+)\s*\(.*\b(?:password|passwd|token|secret|api[_-]?key|authorization|credit.?card|ssn)\b")),
    # --- Errores ---
    Rule("R1", "alta", "Excepción tragada",
         "Gestiónala o déjala subir; como mínimo, regístrala",
         re.compile(r"except\b[^:\n]*:\s*pass\b|catch\s*(?:\([^)]*\))?\s*\{\s*\}|\.catch\(\s*(?:\(\s*\w*\s*\)|\w+)\s*=>\s*(?:\{\s*\}|null|undefined)\s*\)")),
    Rule("R2", "media", "except sin tipo (captura todo, hasta Ctrl-C)",
         "Captura tipos concretos; la captura genérica, solo en el borde",
         re.compile(r"^\s*except\s*:")),
    Rule("R4", "media", "Petición HTTP sin timeout",
         "Pon timeout a toda llamada externa",
         re.compile(r"\brequests\.(?:get|post|put|patch|delete|head|request)\((?![^)]*timeout)[^)]*\)")),
    # --- Tests ---
    Rule("T4", "media", "Test saltado o marcado como fallo esperado",
         "Solo con incidencia enlazada y motivo; no para dejar CI en verde",
         re.compile(r"@pytest\.mark\.(?:skip|xfail)\b|\b(?:it|test|describe)\.skip\s*\(|\bx(?:it|describe|test)\s*\("
                    r"|\bt\.Skip(?:Now|f)?\s*\(|@Disabled\b|@Ignore\b|@unittest\.skip|\bpytest\.skip\s*\(")),  # anti-slop: ignore
    # --- Mantenibilidad ---
    Rule("M4", "baja", "Comentario que narra la conversación con la IA",
         "Los comentarios explican el porqué, no lo que pediste",
         r(r"(?:#|//|/\*)\s*(?:as requested|as you (?:asked|requested)|here(?:'s| is) the (?:updated|new|modified)|"
           r"updated (?:code|version) (?:below|here)|i(?:'ve| have) (?:added|updated|fixed)|como (?:pediste|solicitaste))")),
    Rule("M6", "baja", "Placeholder o TODO pendiente",
         "Implementa, falla de forma explícita o no lo incluyas",
         r(r"(?:#|//|/\*)\s*(?:TODO|FIXME|XXX)\b|\bpass\s*#\s*TODO|throw new Error\(\s*['\"]not implemented")),
    Rule("M7", "baja", "Tipado desactivado",
         "Tipa correctamente; justifica cada excepción en un comentario",
         re.compile(r"@ts-ignore|@ts-nocheck|\bas\s+any\b|:\s*any\b(?!\w)|#\s*type:\s*ignore(?!\[)")),  # anti-slop: ignore
    # --- Datos ---
    Rule("X4", "alta", "Secreto en una variable que se publica en el bundle del cliente",
         "Los prefijos NEXT_PUBLIC_/VITE_/REACT_APP_/PUBLIC_ son públicos: úsala solo en el servidor",
         r(r"\b(?:NEXT_PUBLIC|VITE|REACT_APP|PUBLIC|EXPO_PUBLIC|NUXT_PUBLIC|GATSBY)_\w*(?:SECRET|PRIVATE|SERVICE_ROLE|SERVICE_KEY|ADMIN|PASSWORD|OPENAI|ANTHROPIC|STRIPE_SECRET|STRIPE_SK|DATABASE_URL|DB_)\w*", 0)),
    Rule("X5", "alta", "Reglas de Firebase abiertas a todo el mundo",
         "Reglas que comprueban request.auth y la propiedad del documento",
         r(r"""allow\s+(?:read|write|create|update|delete)(?:\s*,\s*\w+)*\s*:\s*if\s+true|["']\.(?:read|write)["']\s*:\s*(?:true|["']true["'])""")),
    Rule("X5", "alta", "Row Level Security desactivada",
         "ENABLE ROW LEVEL SECURITY y políticas por usuario; pruébalas con la clave pública",
         r(r"\bDISABLE\s+ROW\s+LEVEL\s+SECURITY\b")),
    Rule("P12", "baja", "SELECT * (columnas de más; revisa también la paginación)",
         "Selecciona solo las columnas necesarias y pagina los listados (P2)",
         r(r"\bSELECT\s+\*\s+FROM\b")),
    # --- Rendimiento del backend ---
    Rule("P11", "media", "LIKE con comodín inicial (no puede usar el índice)",
         "Índice full-text o de trigramas, o un motor de búsqueda",
         r(r"""\bLIKE\s+(?:['"]%|CONCAT\(\s*['"]%|['"]?\s*%\s*['"]?\s*\|\|)""")),
    Rule("P11", "media", "ORDER BY RAND()/RANDOM() (ordena toda la tabla)",  # anti-slop: ignore
         "Elige un ID aleatorio dentro del rango, o TABLESAMPLE",
         r(r"\bORDER\s+BY\s+RAND(?:OM)?\s*\(\s*\)")),
    Rule("P11", "baja", "Función sobre la columna en el WHERE (impide usar el índice)",
         "Índice funcional, o compara con un rango (created_at >= ? AND < ?)",
         r(r"\bWHERE\s+(?:LOWER|UPPER|DATE|YEAR|MONTH|TRIM|CAST)\s*\(")),
    Rule("P6", "media", "Operación síncrona que bloquea (Node)",
         "Versión asíncrona (fs.promises, bcrypt.hash) o worker_threads",
         r(r"\b(?:readFileSync|writeFileSync|appendFileSync|readdirSync|hashSync|compareSync|genSaltSync|pbkdf2Sync|scryptSync|execSync|spawnSync)\s*\("),
         context=r(r"^\s{2,}|\t")),
    Rule("P15", "media", "Regex con cuantificadores anidados (riesgo de ReDoS)",
         "Reescríbela sin (x+)+ ni (.*)*, o limita la longitud de la entrada",
         r(r"\([^()]*[+*]\)[+*{]"),
         context=r(r"\bre\.(?:compile|match|search|fullmatch|findall|sub|split)\(|new\s+RegExp\(|\.(?:test|match|matchAll|replace|split)\(\s*/|=\s*/.+/[gimsuy]*\s*;?\s*$|preg_\w+\(")),
    Rule("P13", "baja", "Caché sin límite (lru_cache(maxsize=None) / @cache)",
         "Pon maxsize o una caducidad; si no, crece sin límite",
         r(r"@(?:functools\.)?lru_cache\(\s*maxsize\s*=\s*None|^\s*@(?:functools\.)?cache\s*$")),
]

# Dependencias con versión abierta en package.json
DEP_OPEN = re.compile(r'"[@\w./-]+"\s*:\s*"(?:\*|latest|x|>=?\s*\d[^"]*)"')

# Reglas legales (references/legal.md). Se aplican a archivos de frontend y PHP.
TRACKERS = (r"googletagmanager\.com|google-analytics\.com|\bgtag\s*\(|connect\.facebook\.net|\bfbq\s*\("
            r"|static\.hotjar\.com|clarity\.ms|analytics\.tiktok\.com|snap\.licdn\.com|cdn\.segment\.com"
            r"|\bmixpanel\b|plausible\.io/js|cdn\.amplitude\.com")
LEGAL_RULES = [
    Rule("L1", "media", "Script de seguimiento o analítica",
         "Cárgalo solo tras el consentimiento (UE) o usa analítica sin cookies alojada por ti",
         r(TRACKERS)),
    Rule("L3", "media", "Recurso de terceros que envía la IP del visitante (Google Fonts)",
         "Aloja las fuentes en tu servidor (sentencia de Múnich, 2022)",
         r(r"fonts\.googleapis\.com|fonts\.gstatic\.com")),
    Rule("L3", "media", "Vídeo o mapa incrustado que se carga sin consentimiento",
         "Vista previa con botón «Cargar…»; para YouTube usa youtube-nocookie.com",
         r(r"""<iframe\b[^>]*src=["'][^"']*(?:youtube\.com/embed|player\.vimeo\.com|google\.[a-z.]+/maps|maps\.google\.)""")),
    Rule("L3", "baja", "reCAPTCHA de Google (envía datos a Google)",
         "Infórmalo en la política de privacidad o usa una alternativa sin rastreo",
         r(r"google\.com/recaptcha|recaptcha/api\.js")),
    Rule("L5", "alta", "Casilla de consentimiento premarcada",
         "Desmarcada por defecto: una casilla premarcada no es consentimiento (TJUE, Planet49)",
         r(r"""(?=.*\b(?:newsletter|marketing|consent\w*|consiento|acepto|accept\w*|terms|t[eé]rminos|privac\w*|promo\w*|ofertas|publicidad|suscrib\w*|subscrib\w*)\b)"""
           r"""(?=.*type=["']?checkbox)(?=.*(?:\bchecked\b|defaultChecked|:checked=["']true))""")),
    Rule("L15", "media", "Overlay de accesibilidad",
         "No garantiza el cumplimiento; arregla el HTML y el CSS (WCAG AA)",
         r(r"accessibe\.com|acsbapp\.com|cdn\.userway\.org|userway\.org/widget|wsmcdn\.audioeye\.com|equalweb\.com|accessiway")),
    Rule("L10", "baja", "Contenido de relleno o testimonio inventado",
         "Contenido real o nada; las reseñas falsas son ilegales (FTC 2024, UE)",
         r(r"\blorem ipsum\b|\b(?:john|jane) (?:doe|smith)\b|\bacme (?:inc|corp)\b")),
]
LEGAL_EXTS = FRONT_EXTS | {".php"}
PRIVACY_LINK = re.compile(r"privacidad|privacy|datenschutz|confidentialit|protecci[oó]n de datos", re.I)
LEGAL_NOTICE = re.compile(r"aviso legal|legal notice|impressum|mentions l[eé]gales|t[eé]rminos|terms", re.I)
CONSENT_HINT = re.compile(r"consent|cookiebot|onetrust|usercentrics|klaro|tarteaucitron|cookieyes|iubenda|"
                          r"complianz|didomi|termly|osano|orestbida|cookie-?consent|cookie-?banner", re.I)
DATA_INPUT = re.compile(r"""type=["']?(?:email|tel)\b|name=["']?(?:e-?mail|correo|phone|telefono|tel[eé]fono|nombre|name|dni|address|direcci[oó]n)\b""", re.I)
ADMIN_PATH = re.compile(r"[\\/](?:admin|dashboard|panel|backoffice|wp-admin)[\\/]", re.I)


def legal_checks(texts: dict[str, str]) -> list[dict]:
    """Comprobaciones legales a nivel de proyecto (L1, L4)."""
    out = []
    public = {k: v for k, v in texts.items()
              if os.path.splitext(k)[1].lower() in LEGAL_EXTS and not ADMIN_PATH.search(k)}
    if not public:
        return out
    joined = "\n".join(public.values())
    trackers = re.search(TRACKERS, joined, re.I)
    collects = [k for k, v in public.items() if re.search(r"<form\b", v, re.I) and DATA_INPUT.search(v)]
    if trackers and not CONSENT_HINT.search(joined):
        out.append(finding("(proyecto)", 0, "L1", "alta",
                           f"Hay seguimiento ({trackers.group(0)}) y ningún gestor de consentimiento",
                           "En la UE: no cargues rastreadores sin consentimiento (Rechazar = Aceptar en la 1.ª capa)"))
    if (trackers or collects) and not PRIVACY_LINK.search(joined):
        why = "analítica" if trackers else f"formularios con datos personales ({os.path.basename(collects[0])})"
        out.append(finding("(proyecto)", 0, "L4", "media",
                           f"Hay {why} pero ninguna política de privacidad enlazada",
                           "Política de privacidad basada en los datos reales, enlazada en el pie y en cada formulario"))
    if (trackers or collects) and not LEGAL_NOTICE.search(joined):
        out.append(finding("(proyecto)", 0, "L8", "baja",
                           "No se encuentra aviso legal ni términos (identificación del titular)",
                           "En la UE, si hay actividad económica: aviso legal con titular, NIF, domicilio y contacto"))
    return out


def is_dockerfile(name: str) -> bool:
    name = os.path.basename(name)
    return name == "Dockerfile" or name.startswith("Dockerfile.") or name.endswith(".Dockerfile") \
        or name == "Containerfile"


AGENT_INSTR = {"CLAUDE.md", "AGENTS.md", "GEMINI.md", ".cursorrules", ".windsurfrules", "copilot-instructions.md",
               "CLAUDE.local.md"}


def is_agent_file(path: str) -> bool:
    """Archivos de configuración e instrucciones de agentes de IA."""
    p = path.replace("\\", "/")
    name = os.path.basename(p)
    return name in AGENT_INSTR or name == "SKILL.md" or name.endswith(".mdc") \
        or name in (".mcp.json", "mcp.json", "claude_desktop_config.json") \
        or bool(re.search(r"(?:^|/)\.(?:claude|vscode|cursor|gemini|codex)/(?:settings(?:\.local)?\.json|config\.toml|"
                          r"(?:commands|agents|rules|skills)/.+\.(?:md|mdc))$", p))


def iter_files(paths: list[str]):
    for p in paths:
        if os.path.isfile(p):
            yield p
            continue
        for root, dirs, files in os.walk(p):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for f in files:
                if os.path.splitext(f)[1].lower() in EXTS or f in EXTRA_FILES or is_dockerfile(f) \
                        or f.startswith(".env.") or is_agent_file(os.path.join(root, f)):
                    yield os.path.join(root, f)


def is_front(path: str) -> bool:
    return os.path.splitext(path)[1].lower() in FRONT_EXTS


def finding(path, n, rule_id, sev, msg, fix, match=""):
    return {"file": path, "line": n, "id": rule_id, "sev": sev,
            "msg": msg, "fix": fix, "match": match[:80]}


def scan_file(path: str) -> tuple[list[dict], str]:
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    except OSError:
        return [], ""
    if is_agent_file(path) and os.path.splitext(path)[1].lower() in {".md", ".mdc", ""}:
        return [], text  # texto para el agente: solo las comprobaciones A*
    if os.path.basename(path).lower() in DOC_FILES:
        return [], text  # documentación: solo las comprobaciones M9–M24
    out = []
    lines = text.splitlines()
    front = is_front(path)
    name = os.path.basename(path)
    for n, line in enumerate(lines, 1):
        if IGNORE_MARK in line:
            continue
        rules = (LINE_RULES if front else []) + CODE_RULES \
            + (LEGAL_RULES if os.path.splitext(path)[1].lower() in LEGAL_EXTS else [])
        for rule in rules:
            m = rule.pattern.search(line)
            if not m:
                continue
            if rule.exclude is not None and rule.exclude.search(m.group(0)):
                continue
            if rule.context is not None and not rule.context.search(line):
                continue
            # F4: si hay focus-visible en la misma línea, no es problema
            if rule.id == "F4" and "focus-visible" in line:
                continue
            out.append(finding(path, n, rule.id, rule.sev, rule.msg, rule.fix, m.group(0)))
        if front and EMOJI_CTX.search(line):
            out.append(finding(path, n, "V8", "media", "Emoji usado como icono",
                               "Un set de iconos (Lucide/Phosphor) + texto", line.strip()))
        # R1 en varias líneas: `except ...:` / `catch (e) {` seguido de pass / }
        nxt = lines[n].strip() if n < len(lines) else ""
        if re.match(r"\s*except\b[^:]*:\s*(?:#.*)?$", line) and nxt in ("pass", "...", "continue"):
            out.append(finding(path, n, "R1", "alta", "Excepción tragada",
                               "Gestiónala o déjala subir; como mínimo, regístrala",
                               f"{line.strip()} {nxt}"))
        elif re.search(r"catch\s*(?:\([^)]*\))?\s*\{\s*$", line) and nxt.startswith("}"):
            out.append(finding(path, n, "R1", "alta", "Excepción tragada (catch vacío)",
                               "Gestiónala o déjala subir; como mínimo, regístrala",
                               f"{line.strip()} {nxt}"))
        if name == "package.json" and DEP_OPEN.search(line):
            out.append(finding(path, n, "D2", "media", "Dependencia con versión abierta",
                               "Fija versiones (^ o exacta) y sube el lockfile",
                               DEP_OPEN.search(line).group(0)))
    return out, text


def project_checks(texts: dict[str, str]) -> list[dict]:
    """Comprobaciones a nivel de proyecto (sobre todos los archivos)."""
    out = []
    joined = "\n".join(texts.values())
    if not joined:
        return out
    has_anim = re.search(r"@keyframes|\banimate-\w+|transition\s*:|\btransition\b", joined)
    if has_anim and "prefers-reduced-motion" not in joined and "motion-reduce:" not in joined \
            and "motion-safe:" not in joined:
        out.append({"file": "(proyecto)", "line": 0, "id": "F10", "sev": "media",
                    "msg": "Hay animaciones pero no se respeta prefers-reduced-motion",
                    "fix": "@media (prefers-reduced-motion: reduce) o motion-safe:/motion-reduce:",
                    "match": ""})
    removes_outline = re.search(r"outline\s*:\s*(?:none|0)\b|\boutline-none\b", joined)
    if removes_outline and "focus-visible" not in joined:
        out.append({"file": "(proyecto)", "line": 0, "id": "F4", "sev": "alta",
                    "msg": "Se elimina el outline y no hay ningún estilo :focus-visible",
                    "fix": "Define un anillo de foco global con :focus-visible",
                    "match": ""})
    fonts = set(re.findall(r"font-family\s*:\s*[\"']?([A-Za-z][\w \-]+)", joined))
    fonts = {f.strip() for f in fonts if f.strip().lower() not in
             {"inherit", "system-ui", "sans-serif", "serif", "monospace", "var"}}
    if len(fonts) > 3:
        out.append({"file": "(proyecto)", "line": 0, "id": "F8", "sev": "baja",
                    "msg": f"Demasiadas familias tipográficas: {', '.join(sorted(fonts))}",
                    "fix": "Máx. 2 familias (display + lectura), vía tokens",
                    "match": ""})
    for m in re.finditer(r"@font-face\s*\{[^}]*\}", joined):
        if "font-display" not in m.group(0):
            out.append({"file": "(proyecto)", "line": 0, "id": "F14", "sev": "baja",
                        "msg": "@font-face sin font-display (texto invisible mientras carga)",
                        "fix": "font-display: swap y WOFF2 alojado por ti", "match": ""})
            break
    if len(re.findall(r"<img\b", joined, re.I)) >= 3 and not re.search(r"\bsrcset\s*=|<picture\b|next/image|<Image\b", joined):
        out.append({"file": "(proyecto)", "line": 0, "id": "F14", "sev": "baja",
                    "msg": "Ninguna imagen usa srcset ni <picture>",
                    "fix": "srcset + sizes y AVIF/WebP con respaldo; la imagen principal con fetchpriority=\"high\"",
                    "match": ""})
    for path, text in texts.items():
        if os.path.splitext(path)[1].lower() not in {".html", ".htm", ".php"}:
            continue
        first = re.search(r"<img\b[^>]*>", text, re.I)
        if first and re.search(r"""loading\s*=\s*["']?lazy""", first.group(0), re.I):
            out.append({"file": path, "line": line_of(text, first.start()), "id": "F14", "sev": "media",
                        "msg": "La primera imagen de la página tiene loading=\"lazy\" (retrasa el LCP)",
                        "fix": "Quita lazy de la imagen principal y añade fetchpriority=\"high\"",
                        "match": first.group(0)})
    cards3 = len(re.findall(r"\bgrid-cols-3\b", joined))
    if cards3 >= 3:
        out.append({"file": "(proyecto)", "line": 0, "id": "E1", "sev": "baja",
                    "msg": f"grid-cols-3 aparece {cards3} veces (¿hero + 3 tarjetas por inercia?)",
                    "fix": "Elige layout según contenido: bento, filas editoriales, alternado",
                    "match": ""})
    return out


LOCKFILES = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "bun.lockb", "bun.lock",
             "npm-shrinkwrap.json"}
PY_LOCKS = {"poetry.lock", "uv.lock", "Pipfile.lock", "pdm.lock"}


def lockfile_checks(paths: list[str]) -> list[dict]:
    """D2: manifiestos de dependencias sin lockfile al lado."""
    out = []
    for f in paths:
        d, name = os.path.split(f)
        siblings = set(os.listdir(d or "."))
        if name == "package.json" and not (siblings & LOCKFILES):
            out.append(finding(f, 0, "D2", "media", "package.json sin lockfile",
                               "Genera y sube el lockfile; en CI usa npm ci / pnpm i --frozen-lockfile"))
        if name == "pyproject.toml" and not (siblings & PY_LOCKS) \
                and "requirements.txt" not in siblings:
            out.append(finding(f, 0, "D2", "baja", "pyproject.toml sin lockfile",
                               "Usa uv/poetry/pdm lock y súbelo al repositorio"))
    return out


# ---------- Comprobaciones de CSS: contraste y movimiento ----------
# Solo usan colores que se pueden resolver (hex, rgb() opaco, white/black y
# var(--x) con esos valores). Lo semitransparente o calculado se ignora.

CSS_EXTS = {".css", ".scss", ".sass", ".less"}
RULE_RE = re.compile(r"([^{}@;]+)\{([^{}]*)\}")
VAR_DEF = re.compile(r"(--[\w-]+)\s*:\s*([^;}{]+)")
NAMED = {"white": "#ffffff", "black": "#000000"}


def css_blocks(path: str, text: str):
    """Devuelve (css, desplazamiento) de un archivo CSS o de los <style> de un HTML."""
    ext = os.path.splitext(path)[1].lower()
    if ext in CSS_EXTS:
        yield text, 0
    elif ext in {".html", ".htm", ".vue", ".svelte", ".astro"}:
        for m in re.finditer(r"<style[^>]*>(.*?)</style>", text, re.S | re.I):
            yield m.group(1), m.start(1)


def strip_comments(css: str) -> str:
    # Mantiene las posiciones (y por tanto los números de línea)
    return re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m.group(0)), css, flags=re.S)


def collect_vars(texts: dict[str, str]) -> dict[str, str]:
    out: dict[str, str] = {}
    for path, text in texts.items():
        for css, _ in css_blocks(path, text):
            for name, value in VAR_DEF.findall(strip_comments(css)):
                out.setdefault(name, value.strip())
    return out


def parse_color(value: str, cssvars: dict[str, str], depth: int = 0):
    """Devuelve (r, g, b) 0-255 si el color es opaco y resoluble; si no, None."""
    if value is None or depth > 5:
        return None
    v = value.strip().lower().replace("!important", "").strip()
    m = re.fullmatch(r"var\(\s*(--[\w-]+)\s*(?:,\s*(.+))?\)", v)
    if m:
        target = cssvars.get(m.group(1), m.group(2))
        return parse_color(target, cssvars, depth + 1) if target else None
    v = NAMED.get(v, v)
    m = re.fullmatch(r"#([0-9a-f]{3}|[0-9a-f]{6})", v)
    if m:
        h = m.group(1)
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    m = re.fullmatch(r"rgba?\(\s*(\d+)[\s,]+(\d+)[\s,]+(\d+)\s*(?:[,/]\s*([\d.]+%?))?\s*\)", v)
    if m:
        alpha = m.group(4)
        if alpha is not None:
            a = float(alpha[:-1]) / 100 if alpha.endswith("%") else float(alpha)
            if a < 1:
                return None
        return tuple(int(m.group(i)) for i in (1, 2, 3))
    return None


def contrast(c1, c2) -> float:
    def lum(c):
        ch = [x / 255 for x in c]
        ch = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in ch]
        return 0.2126 * ch[0] + 0.7152 * ch[1] + 0.0722 * ch[2]
    a, b = sorted((lum(c1), lum(c2)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def decls(body: str) -> dict[str, str]:
    out = {}
    for part in body.split(";"):
        if ":" in part:
            k, v = part.split(":", 1)
            out[k.strip().lower()] = v.strip()
    return out


def bg_of(d: dict[str, str], cssvars):
    for key in ("background-color", "background"):
        if key in d:
            # "background" puede llevar más cosas: solo vale si es un color simple
            return parse_color(d[key], cssvars)
    return None


def outline_color(d: dict[str, str], cssvars):
    if "outline-color" in d:
        return parse_color(d["outline-color"], cssvars)
    if "outline" in d:
        for token in re.findall(r"var\([^)]*\)|rgba?\([^)]*\)|#[0-9a-fA-F]{3,6}\b|\b(?:white|black)\b", d["outline"]):
            c = parse_color(token, cssvars)
            if c:
                return c
    return None


def css_checks(texts: dict[str, str]) -> list[dict]:
    cssvars = collect_vars(texts)
    out = []
    for path, text in texts.items():
        for raw, base in css_blocks(path, text):
            css = strip_comments(raw)
            rules = []  # (selector, declaraciones, línea)
            for m in RULE_RE.finditer(css):
                sel = " ".join(m.group(1).split())
                line = text.count("\n", 0, base + m.start(2)) + 1
                rules.append((sel, decls(m.group(2)), line))
            bg_by_sel = {}
            bg_declared = set()  # selectores con fondo, aunque no se pueda calcular
            for sel, d, _ in rules:
                if "background" in d or "background-color" in d:
                    bg_declared.update(s.strip() for s in sel.split(","))
                c = bg_of(d, cssvars)
                if c:
                    for s in sel.split(","):
                        bg_by_sel.setdefault(s.strip(), c)
            page_bg = bg_by_sel.get("body") or bg_by_sel.get("html") or (255, 255, 255)

            all_lines = text.splitlines()
            for sel, d, line in rules:
                if line <= len(all_lines) and IGNORE_MARK in all_lines[line - 1]:
                    continue
                # Contraste de texto: color y fondo declarados en la misma regla
                fg, bg = parse_color(d.get("color"), cssvars), bg_of(d, cssvars)
                if fg and bg:
                    ratio = contrast(fg, bg)
                    if ratio < 4.5:
                        out.append(finding(path, line, "F5", "media",
                                           f"Contraste de texto {ratio:.2f}:1 (< 4.5:1) en «{sel[:50]}»",
                                           "Oscurece el texto o aclara el fondo hasta 4.5:1 (3:1 en texto grande)"))
                # Anillo de foco frente al fondo sobre el que aparece
                if "focus" in sel:
                    oc = outline_color(d, cssvars)
                    if oc:
                        for s in sel.split(","):
                            s = s.strip()
                            if "focus" not in s:
                                continue
                            ancestor = s.rsplit(" ", 1)[0] if " " in s else ""
                            if ancestor in bg_declared and ancestor not in bg_by_sel:
                                continue  # fondo desconocido (semitransparente, degradado…)
                            bg_here = bg_of(d, cssvars) or bg_by_sel.get(ancestor) or page_bg
                            ratio = contrast(oc, bg_here)
                            if ratio < 3:
                                out.append(finding(path, line, "F4", "alta",
                                                   f"Anillo de foco con contraste {ratio:.2f}:1 (< 3:1) en «{s[:50]}»",
                                                   "Usa un color de foco con ≥ 3:1 contra ese fondo (WCAG 1.4.11)"))
                                break
                # Movimiento decorativo en hover escrito en CSS
                if ":hover" in sel and re.search(r"(?:scale\s*\(\s*1\.\d|translateY\s*\(\s*-)",
                                                 d.get("transform", "")):
                    out.append(finding(path, line, "V10", "media",
                                       f"Animación decorativa en hover: {d['transform'][:40]} en «{sel[:40]}»",
                                       "Movimiento con función; el hover puede cambiar color o borde"))
    return out


# ---------- Código muerto (M3) ----------
# Heurístico y conservador: un nombre cuenta como usado si aparece en cualquier
# otro sitio de los archivos escaneados (incluidos comentarios y HTML). Escanea
# el proyecto entero para que las referencias entre archivos cuenten.

JS_EXTS = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".vue", ".svelte", ".astro"}
DEAD_FIX_FN = "Bórrala si no se usa; si es API pública o la llama un framework, márcala con anti-slop: ignore"
DEAD_FIX_IMPORT = "Borra el import"
JS_FN_DEF = re.compile(
    r"^[ \t]*(?:async[ \t]+)?function\*?[ \t]+([A-Za-z_$][\w$]*)[ \t]*\("
    r"|^[ \t]*(?:const|let|var)[ \t]+([A-Za-z_$][\w$]*)[ \t]*=[ \t]*(?:async[ \t]*)?"
    r"(?:function\b|\([^()]*\)[ \t]*=>|[A-Za-z_$][\w$]*[ \t]*=>)", re.M)
JS_IMPORT = re.compile(r"^[ \t]*import[ \t]+(?!type\b)(.+?)[ \t]+from[ \t]+['\"][^'\"]+['\"]", re.M)
PHP_FN_DEF = re.compile(r"^[ \t]*(?:(?:public|private|protected|static|final|abstract)[ \t]+)*"
                        r"function[ \t]+&?([A-Za-z_]\w*)[ \t]*\(", re.M)
PHP_MAGIC = {"__construct", "__destruct", "__get", "__set", "__call", "__callStatic", "__toString",
             "__invoke", "__isset", "__unset", "__sleep", "__wakeup", "__serialize",
             "__unserialize", "__clone", "__debugInfo", "__set_state"}
PY_SKIP_FN = re.compile(r"^(?:__\w+__|test_\w*|setUp\w*|tearDown\w*|main)$")


def line_of(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def word_counter(texts: dict[str, str]):
    """Cuenta apariciones de un nombre como palabra en todos los archivos (con caché)."""
    joined = "\n".join(texts.values())
    cache: dict[str, int] = {}

    def count(name: str) -> int:
        if name not in cache:
            cache[name] = len(re.findall(r"(?<![\w$])" + re.escape(name) + r"(?![\w$])", joined))
        return cache[name]
    return count


def ignored(text: str, line: int) -> bool:
    lines = text.splitlines()
    return 0 < line <= len(lines) and IGNORE_MARK in lines[line - 1]


def python_dead_code(path: str, text: str, count) -> list[dict]:
    import ast
    out = []
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError):
        return out
    used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    used |= {n.value.id for n in ast.walk(tree)
             if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name)}
    in_all = set(re.findall(r"['\"](\w+)['\"]", text)) if "__all__" in text else set()
    is_init = os.path.basename(path) == "__init__.py"

    # Imports sin usar (en __init__.py suelen ser reexportaciones)
    if not is_init:
        for node in tree.body:
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                if isinstance(node, ast.ImportFrom) and node.module == "__future__":
                    continue
                for alias in node.names:
                    if alias.name == "*":
                        continue
                    name = alias.asname or alias.name.split(".")[0]
                    if name not in used and name not in in_all and not ignored(text, node.lineno):
                        out.append(finding(path, node.lineno, "M3", "baja",
                                           f"Import sin usar: {name}", DEAD_FIX_IMPORT))

    # Funciones y clases de nivel superior que nadie referencia
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if node.decorator_list or PY_SKIP_FN.match(node.name) or node.name in in_all:
                continue  # los decoradores (rutas, tareas, fixtures) las usan
            if count(node.name) <= 1 and not ignored(text, node.lineno):
                kind = "Clase" if isinstance(node, ast.ClassDef) else "Función"
                out.append(finding(path, node.lineno, "M3", "baja",
                                   f"{kind} que nadie usa: {node.name}", DEAD_FIX_FN))

    # Código inalcanzable: sentencias tras return/raise/continue/break en el mismo bloque
    terminators = (ast.Return, ast.Raise, ast.Continue, ast.Break)
    for node in ast.walk(tree):
        for field in ("body", "orelse", "finalbody"):
            block = getattr(node, field, None)
            if not isinstance(block, list):
                continue
            for i, stmt in enumerate(block[:-1]):
                if isinstance(stmt, terminators):
                    nxt = block[i + 1]
                    if not ignored(text, nxt.lineno):
                        out.append(finding(path, nxt.lineno, "M3", "media",
                                           "Código inalcanzable (después de return/raise/break/continue)",
                                           "Bórralo o corrige el flujo"))
                    break
    return out


def js_dead_code(path: str, text: str, count) -> list[dict]:
    out = []
    # Imports sin usar en este archivo
    for m in JS_IMPORT.finditer(text):
        clause = m.group(1)
        names = []
        default = re.match(r"\s*([A-Za-z_$][\w$]*)\s*(?:,|$)", clause)
        if default:
            names.append(default.group(1))
        ns = re.search(r"\*\s+as\s+([A-Za-z_$][\w$]*)", clause)
        if ns:
            names.append(ns.group(1))
        braces = re.search(r"\{([^}]*)\}", clause)
        if braces:
            for part in braces.group(1).split(","):
                part = part.strip()
                if not part or part.startswith("type "):
                    continue
                names.append(re.split(r"\s+as\s+", part)[-1].strip())
        rest = text[:m.start()] + text[m.end():]
        line = line_of(text, m.start())
        for name in names:
            if name in ("React", "h") and re.search(r"<[A-Za-z]", rest):
                continue  # JSX con runtime clásico necesita React/h en el ámbito
            if name and not re.search(r"(?<![\w$])" + re.escape(name) + r"(?![\w$])", rest) \
                    and not ignored(text, line):
                out.append(finding(path, line, "M3", "baja", f"Import sin usar: {name}", DEAD_FIX_IMPORT))
    # Funciones no exportadas que nadie referencia
    for m in JS_FN_DEF.finditer(text):
        name = m.group(1) or m.group(2)
        line = line_of(text, m.start())
        line_text = text.splitlines()[line - 1]
        if re.match(r"\s*export\b", line_text):
            continue  # API del módulo o la usa el framework
        if count(name) <= 1 and not ignored(text, line):
            out.append(finding(path, line, "M3", "baja", f"Función que nadie usa: {name}", DEAD_FIX_FN))
    return out


def php_dead_code(path: str, text: str, count) -> list[dict]:
    out = []
    for m in PHP_FN_DEF.finditer(text):
        name = m.group(1)
        if name in PHP_MAGIC:
            continue
        line = line_of(text, m.start())
        if count(name) <= 1 and not ignored(text, line):
            out.append(finding(path, line, "M3", "baja", f"Función que nadie usa: {name}()", DEAD_FIX_FN))
    return out


# Lógica y peticiones (G). Ver codigo-antipatrones.md §G
LOGIC_EXTS = JS_EXTS | {".html", ".htm", ".php"}
REQ = r"\bfetch\s*\(|\baxios(?:\.\w+)?\s*\(|\$\.(?:ajax|get|post|getJSON)\s*\(|\bky(?:\.\w+)?\s*\("
MONEY = r"(?:price|precio|amount|importe|total|subtotal|saldo|balance|coste|cost|tarifa|iva|tax)"


def call_span(text: str, open_paren: int) -> int:
    """Posición del paréntesis que cierra el que abre en open_paren (ignora strings simples)."""
    depth, i, quote = 0, open_paren, None
    while i < len(text):
        c = text[i]
        if quote:
            if c == "\\":
                i += 2
                continue
            if c == quote:
                quote = None
        elif c in "'\"`":
            quote = c
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return i
        i += 1
    return len(text) - 1


def G(path, text, pos, gid, sev, msg, fix):
    n = line_of(text, pos)
    if ignored(text, n):
        return None
    line = text.splitlines()[n - 1] if n - 1 < len(text.splitlines()) else ""
    return finding(path, n, gid, sev, msg, fix, line.strip())


def logic_checks(texts: dict[str, str]) -> list[dict]:
    out = []
    for path, text in texts.items():
        ext = os.path.splitext(path)[1].lower()
        if ext in LOGIC_EXTS:
            out.extend(js_logic(path, text))
        if ext == ".py":
            out.extend(py_logic(path, text))
    return [f for f in out if f]


def js_logic(path: str, text: str) -> list:
    out = []
    # G1 / G4 / G9: bloques useEffect
    for m in re.finditer(r"\buseEffect\s*\(", text):
        end = call_span(text, m.end() - 1)
        block = text[m.end():end]
        has_deps = re.search(r",\s*\[[^\]]*\]\s*$", block.strip())
        has_req = re.search(REQ, block)
        if has_req and not has_deps:
            out.append(G(path, text, m.start(), "G1", "alta",
                         "useEffect con petición y sin array de dependencias (se repite en cada render)",
                         "Añade las dependencias, o usa una capa de datos con caché (TanStack Query, SWR)"))
        elif has_req and "setInterval" not in block and not re.search(r"AbortController|\bignore\b|\bcancel|\bactive\s*=|\bisMounted|\bsignal\b|\bstale\b", block):
            out.append(G(path, text, m.start(), "G4", "media",
                         "useEffect con petición y sin cancelación (una respuesta vieja puede pisar a la nueva)",
                         "AbortController en la limpieza (return () => controller.abort()) o bandera ignore"))
        body = re.sub(r",\s*\[[^\]]*\]\s*$", "", block.strip())
        inner = re.sub(r"^\(\)\s*=>\s*\{?|\}\s*$", "", body).strip().rstrip(";")
        if not has_req and re.fullmatch(r"set[A-Z]\w*\((?:(?!\b(?:fetch|subscribe|addEventListener|setTimeout|setInterval)\b)[^;])*\)", inner, re.S):
            out.append(G(path, text, m.start(), "G9", "baja",
                         "useEffect que solo hace un setState (¿estado derivado?)",
                         "Calcúlalo al renderizar (o con useMemo si es caro); una sola fuente de verdad"))
    # G5: polling frecuente
    for m in re.finditer(r"\bsetInterval\s*\(", text):
        end = call_span(text, m.end() - 1)
        block = text[m.end():end]
        ms = re.search(r",\s*(\d+)\s*$", block.strip())
        if re.search(REQ, block) and ms and int(ms.group(1)) < 10000:
            out.append(G(path, text, m.start(), "G5", "media",
                         f"Polling cada {ms.group(1)} ms",
                         "Intervalo ≥ 30 s, pausa con la pestaña oculta, o SSE/WebSocket si es tiempo real"))
    lines = text.splitlines()
    has_debounce = re.search(r"debounce|throttle|useDeferredValue|setTimeout", text, re.I)
    for i, line in enumerate(lines):
        if IGNORE_MARK in line:
            continue
        n = i + 1
        prev = "\n".join(lines[max(0, i - 3):i])
        # G2: await de red dentro de un bucle
        if re.search(r"\bawait\s+(?:" + REQ + r")", line) and re.search(r"\bfor\s*\(|\bwhile\s*\(|\bfor\s+await\b", prev):
            out.append(finding(path, n, "G2", "media", "await de una petición dentro de un bucle (en cascada)",
                               "Promise.all con límite de concurrencia, o un endpoint que acepte varios IDs", line.strip()))
        # G2: dos awaits de red seguidos e independientes
        m1 = re.search(r"\b(?:const|let|var)\s+(\w+)\s*=\s*await\s+(?:" + REQ + r")", line)
        if m1 and i + 1 < len(lines):
            nxt = lines[i + 1]
            if re.search(r"=\s*await\s+(?:" + REQ + r")", nxt) and not re.search(r"\b" + re.escape(m1.group(1)) + r"\b", nxt):
                out.append(finding(path, n, "G2", "baja", "Dos peticiones seguidas que no dependen una de otra",
                                   "await Promise.all([a, b]) para hacerlas en paralelo", line.strip()))
        # G3: petición en cada tecla/scroll sin debounce
        if not has_debounce and re.search(r"onChange|onInput|onKey(?:Up|Down)|['\"](?:input|keyup|keydown|scroll|resize)['\"]|@input|v-on:input|oninput", line):
            near = "\n".join(lines[i:i + 6])
            if re.search(REQ, near):
                out.append(finding(path, n, "G3", "media", "Petición en cada tecla, scroll o resize sin debounce",
                                   "Debounce de 250–400 ms (throttle en scroll) y cancela la petición anterior", line.strip()))
        # G6: una petición por elemento
        if re.search(r"\.(?:map|forEach)\(\s*(?:async\s*)?\(?\w*\)?\s*=>\s*(?:\{[^}]*)?(?:" + REQ + r")", line):
            out.append(finding(path, n, "G6", "media", "Una petición por cada elemento de la lista (N+1 desde el cliente)",
                               "Un endpoint que acepte varios IDs, o que devuelva los datos ya incluidos", line.strip()))
        # G17: forEach(async)
        if re.search(r"\.forEach\(\s*async\b", line):
            out.append(finding(path, n, "G17", "alta", "forEach(async …) no espera a las promesas",
                               "for…of con await, o await Promise.all(items.map(async …))", line.strip()))
        # G16: == en vez de ===
        if path.endswith((".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".vue", ".svelte")) \
                and re.search(r"[^=!<>]==[^=]|!=[^=]", re.sub(r"(['\"`]).*?\1", "", line)) \
                and not re.search(r"[=!]=\s*null\b", line):
            out.append(finding(path, n, "G16", "baja", "Comparación laxa (== / !=)",
                               "Usa === y !==", line.strip()))
        # G12: dinero en coma flotante
        if re.search(r"(?i)\bparseFloat\s*\([^)]*" + MONEY + r"|" + MONEY + r"\w*\s*[*/+\-]=?\s*(?:0\.\d+|1\.\d+)\b", line):
            out.append(finding(path, n, "G12", "media", "Dinero con decimales en coma flotante",
                               "Enteros en céntimos o un tipo decimal; redondeo explícito en un solo punto", line.strip()))
        # G13: fecha sin hora interpretada en UTC
        if re.search(r"new\s+Date\(\s*['\"`]\d{4}-\d{2}-\d{2}['\"`]\s*\)", line):
            out.append(finding(path, n, "G13", "baja", "new Date(\"AAAA-MM-DD\") se interpreta en UTC (puede salir el día anterior)",
                               "Trata la fecha como texto o constrúyela con la zona explícita (Temporal.PlainDate, date-fns-tz)", line.strip()))
    # G8: respuestas sin comprobar
    if re.search(r"\bfetch\s*\(", text) and re.search(r"\.json\(\)", text) and not re.search(r"\.ok\b|\.status\b|throwOnError|ky\b", text):
        m = re.search(r"\.json\(\)", text)
        out.append(G(path, text, m.start(), "G8", "media",
                     "fetch sin comprobar res.ok (un 404 o un 500 no lanza error)",
                     "if (!res.ok) throw new Error(`HTTP ${res.status}`) antes de leer el cuerpo"))
    return out


def py_logic(path: str, text: str) -> list:
    out = []
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if IGNORE_MARK in line:
            continue
        n = i + 1
        if re.search(r"\bdatetime\.(?:now\(\s*\)|utcnow\(\s*\))", line):
            out.append(finding(path, n, "G13", "baja", "Fecha sin zona horaria (datetime.now()/utcnow())",  # anti-slop: ignore
                               "datetime.now(timezone.utc) y convertir a la zona del usuario solo al mostrar", line.strip()))
        if re.search(r"(?i)\bfloat\s*\([^)]*" + MONEY, line):
            out.append(finding(path, n, "G12", "media", "Dinero con float",
                               "decimal.Decimal o enteros en céntimos", line.strip()))
        if re.search(r"\b(?:requests|httpx)\.(?:get|post|put|delete)\s*\(", line) \
                and re.search(r"^\s*for\s.+:\s*$|^\s*while\s.+:\s*$", "\n".join(lines[max(0, i - 3):i]), re.M):
            out.append(finding(path, n, "G2", "media", "Petición HTTP dentro de un bucle",
                               "Petición por lotes o en paralelo (asyncio.gather / httpx.AsyncClient)", line.strip()))
    return out



# Rendimiento del backend con contexto (P6, P7, P9, P10). Ver codigo-antipatrones.md §P
BLOCKING_IN_ASYNC = {("time", "sleep"), ("requests", "get"), ("requests", "post"), ("requests", "put"),
                     ("requests", "patch"), ("requests", "delete"), ("requests", "request"),
                     ("urllib.request", "urlopen"), ("subprocess", "run"), ("psycopg2", "connect"),
                     ("sqlite3", "connect")}
CONN_FACTORIES = {"create_engine", "connect", "MongoClient", "Redis", "StrictRedis", "create_async_engine"}


def dotted(node) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        base = dotted(node.value)
        return f"{base}.{node.attr}" if base else node.attr
    return ""


def perf_checks(texts: dict[str, str]) -> list[dict]:
    out = []
    for path, text in texts.items():
        ext = os.path.splitext(path)[1].lower()
        if ext == ".py":
            out.extend(py_perf(path, text))
        elif ext in JS_EXTS:
            out.extend(js_perf(path, text))
        if ext in CODE_EXTS or ext in JS_EXTS:
            out.extend(loop_writes(path, text))
    return out


def py_perf(path: str, text: str) -> list[dict]:
    out = []
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return out
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for node in ast.walk(fn):
            if not isinstance(node, ast.Call):
                continue
            name = dotted(node.func)
            mod, _, attr = name.rpartition(".")
            if isinstance(fn, ast.AsyncFunctionDef) and (mod, attr) in BLOCKING_IN_ASYNC \
                    and not ignored(text, node.lineno):
                out.append(finding(path, node.lineno, "P6", "alta",
                                   f"{name}() bloquea el event loop dentro de async def {fn.name}",
                                   "asyncio.sleep / httpx.AsyncClient / driver asíncrono, o asyncio.to_thread",
                                   name))
            if attr in CONN_FACTORIES and (attr != "connect" or mod in {"psycopg2", "psycopg", "pymysql", "mysql.connector", "sqlite3"}) \
                    and not fn.name.startswith(("init", "setup", "create_app", "get_engine", "make_", "_init", "connect", "main")) \
                    and not ignored(text, node.lineno):
                out.append(finding(path, node.lineno, "P7", "media",
                                   f"Conexión creada dentro de {fn.name}() (¿en cada petición?)",
                                   "Crea el engine/pool una vez al arrancar y reutilízalo", name))
            if attr == "fetchall" and not ignored(text, node.lineno):
                out.append(finding(path, node.lineno, "P9", "baja", "fetchall() carga todo el resultado en memoria",
                                   "Itera el cursor o usa LIMIT/paginación", name))
    return out


def js_perf(path: str, text: str) -> list[dict]:
    out = []
    for i, line in enumerate(text.splitlines(), 1):
        if IGNORE_MARK in line:
            continue
        if re.search(r"^\s{2,}.*\bnew\s+(?:PrismaClient|Pool|Client|MongoClient|Sequelize|Redis)\s*\(|^\s{2,}.*\b(?:mysql\d?\.)?create(?:Pool|Connection)\s*\(", line) \
                and not re.search(r"globalThis|global\.\w+\s*\?\?|if\s*\(\s*!", line):
            out.append(finding(path, i, "P7", "media", "Conexión o cliente creado dentro de una función (¿en cada petición?)",
                               "Un único cliente o pool creado al arrancar y reutilizado", line.strip()))
    return out


def loop_writes(path: str, text: str) -> list[dict]:
    out = []
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if IGNORE_MARK in line:
            continue
        if not re.search(r"\.save\(\s*\)|\.create\(|\binsertOne\(|\bINSERT\s+INTO\b|\.insert\(\s*\{|\.add\(\s*\w+\s*\)\s*;?\s*$", line):
            continue
        prev = "\n".join(lines[max(0, i - 3):i])
        if re.search(r"^\s*for\s.+:\s*$|\bfor\s*\(|\bforeach\s*\(|\.forEach\(|\bwhile\s*\(", prev, re.M):
            out.append(finding(path, i + 1, "P10", "media", "Escritura en la base de datos dentro de un bucle (una a una)",
                               "Inserción por lotes (bulk_create, insertMany, executemany) en una transacción",
                               line.strip()))
    return out



def frontsec_checks(texts: dict[str, str]) -> list[dict]:
    """Seguridad del frontend a nivel de archivo o proyecto (X5, X12, X13)."""
    out = []
    # X5: tablas creadas sin activar RLS (migraciones de Supabase)
    sql = {k: v for k, v in texts.items() if k.lower().endswith(".sql")}
    if sql and any("supabase" in k.lower() for k in sql):
        joined = "\n".join(sql.values())
        tables = set(re.findall(r"\bCREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?(?:public\.)?\"?(\w+)", joined, re.I))
        rls = set(re.findall(r"\bALTER\s+TABLE\s+(?:public\.)?\"?(\w+)\"?\s+ENABLE\s+ROW\s+LEVEL\s+SECURITY", joined, re.I))
        missing = sorted(tables - rls)
        if missing:
            out.append(finding("(proyecto)", 0, "X5", "alta",
                               f"Tablas sin Row Level Security: {', '.join(missing[:8])}",
                               "ALTER TABLE … ENABLE ROW LEVEL SECURITY y políticas por usuario"))
    for path, text in texts.items():
        if os.path.splitext(path)[1].lower() not in FRONT_EXTS:
            continue
        # X13: escucha mensajes sin comprobar el origen
        m = re.search(r"""addEventListener\(\s*["']message["']|\bonmessage\s*=""", text)
        if m and ".origin" not in text and "Worker" not in text:
            n = line_of(text, m.start())
            if not ignored(text, n):
                out.append(finding(path, n, "X13", "media", "Recibe postMessage sin comprobar event.origin",
                                   "Compara event.origin con una lista exacta y valida event.data"))
    # X12: hay páginas pero ninguna CSP en el proyecto
    pages = [k for k in texts if k.lower().endswith((".html", ".htm", ".php"))]
    joined = "\n".join(texts.values())
    if pages and not re.search(r"Content-Security-Policy|contentSecurityPolicy|helmet\(|\bcsp\b", joined, re.I):
        out.append(finding("(proyecto)", 0, "X12", "baja", "No se encuentra ninguna Content-Security-Policy",
                           "CSP estricta (nonces o hashes), frame-ancestors 'none' y cabeceras de seguridad"))
    return out


PAGE_EXTS = {".html", ".htm", ".php"}
MARKUP_EXTS = {".html", ".htm", ".php", ".jsx", ".tsx", ".vue", ".svelte", ".astro", ".mdx"}
TEMPLATE_TITLES = re.compile(r"^\s*(?:vite\s*\+\s*\w+(?:\s*\+\s*\w+)?|react\s+app|document|untitled|"
                             r"create\s+next\s+app|my\s+app|home|index|title|page\s+title|"
                             r"svelte\s*kit\s+app|astro|nuxt\s+app|vue\s+app|angular\w*)\s*$", re.I)
SPANISH_WORDS = re.compile(r"\b(?:el|los|las|del|para|con|nuestro|nuestra|nosotros|"
                           r"contacto|inicio|servicios|también|más|está|qué|cómo)\b", re.I)


def a11y_checks(texts: dict[str, str]) -> list[dict]:
    """Accesibilidad a nivel de archivo o proyecto (W2, W4, W5, W6, W8, W15)."""
    out = []

    def add(path, text, pos, wid, sev, msg, fix, match=""):
        n = line_of(text, pos) if pos is not None else 0
        if not (n and ignored(text, n)):
            out.append(finding(path, n, wid, sev, msg, fix, match))

    markup = {p: t for p, t in texts.items() if os.path.splitext(p)[1].lower() in MARKUP_EXTS}
    for path, text in markup.items():
        ext = os.path.splitext(path)[1].lower()
        if ext in PAGE_EXTS:
            # W6: idioma y título de la página
            html = re.search(r"<html\b[^>]*>", text, re.I)
            if html:
                lang = re.search(r"""\blang\s*=\s*["']?([\w-]*)""", html.group(0), re.I)
                if not lang or not lang.group(1):
                    add(path, text, html.start(), "W6", "alta", "<html> sin atributo lang",
                        "<html lang=\"es\"> (o el idioma real de la página)", html.group(0))
                elif lang.group(1).lower().startswith("en"):
                    visible = re.sub(r"<script\b.*?</script>|<style\b.*?</style>|<[^>]+>", " ", text, flags=re.I | re.S)
                    if len(SPANISH_WORDS.findall(visible)) >= 8:
                        add(path, text, html.start(), "W6", "media",
                            "lang=\"en\" pero el texto parece en español",
                            "<html lang=\"es\"> para que el lector de pantalla pronuncie bien", html.group(0))
            if re.search(r"<head\b", text, re.I):
                title = re.search(r"<title\b[^>]*>(.*?)</title>", text, re.I | re.S)
                if not title or not title.group(1).strip():
                    add(path, text, None, "W6", "media", "La página no tiene <title>",
                        "Un <title> único y descriptivo por página")
                elif TEMPLATE_TITLES.match(title.group(1)):
                    add(path, text, title.start(), "W6", "media",
                        f"<title> de plantilla: «{title.group(1).strip()}»",
                        "Un <title> único y descriptivo («Precios – Marca»)", title.group(0))
            # W4: más de un h1 en la misma página
            h1s = list(re.finditer(r"<h1\b", text, re.I))
            if len(h1s) > 1:
                add(path, text, h1s[1].start(), "W4", "baja", f"{len(h1s)} elementos <h1> en la misma página",
                    "Un solo <h1> por página; el resto, h2–h6 en orden")
            # W15: tablas de datos sin encabezados
            for t in re.finditer(r"<table\b([^>]*)>(.*?)</table>", text, re.I | re.S):
                if not re.search(r"<th\b", t.group(2), re.I) and "presentation" not in t.group(1):
                    add(path, text, t.start(), "W15", "baja", "<table> sin celdas <th>",
                        "<caption> y <th scope=\"col\"> / scope=\"row\"; nunca tablas para maquetar")
                    break
        # W4: saltos de nivel en los encabezados (h1 → h3)
        prev = None
        for m in re.finditer(r"<h([1-6])\b", text, re.I):
            lvl = int(m.group(1))
            if prev is not None and lvl > prev + 1:
                add(path, text, m.start(), "W4", "baja", f"Salto de encabezado: h{prev} → h{lvl}",
                    "Niveles en orden sin saltos; el tamaño se ajusta con CSS", m.group(0))
                break
            prev = lvl
        # W2: aria-labelledby / aria-describedby que apuntan a ids que no existen
        if ext in {".html", ".htm", ".vue", ".svelte", ".astro"}:
            ids = set(re.findall(r"""\bid\s*=\s*["']([^"'{}$]+)["']""", text))
            for m in re.finditer(r"""\baria-(?:labelledby|describedby|controls)\s*=\s*["']([^"'{}$]+)["']""", text):
                missing = [i for i in m.group(1).split() if i not in ids]
                if missing:
                    add(path, text, m.start(), "W2", "media",
                        f"ARIA apunta a un id que no existe: {', '.join(missing)}",
                        "Cada id referenciado debe existir y ser único", m.group(0))
        # W8: diálogo a medida sin cierre con Escape ni gestión del foco
        dlg = re.search(r"""\brole\s*=\s*["'{]*(?:alert)?dialog\b""", text)
        if dlg and not re.search(r"Escape|\bEsc\b|keyCode\s*===?\s*27|showModal|focus-?trap|FocusTrap|"
                                 r"@radix-ui|headlessui|react-aria|@ark-ui|\binert\b|bits-ui|melt", text, re.I):
            add(path, text, dlg.start(), "W8", "media", "Diálogo a medida sin cierre con Escape ni gestión del foco",
                "<dialog> con showModal(), o una librería accesible; devuelve el foco al cerrar", dlg.group(0))
    # W5: regiones y enlace de salto (a nivel de proyecto)
    joined = "\n".join(markup.values())
    if re.search(r"<(?:nav|header)\b", joined, re.I):
        if not re.search(r"""<main\b|role\s*=\s*["']main""", joined, re.I):
            out.append(finding("(proyecto)", 0, "W5", "media", "Hay <nav>/<header> pero ningún <main>",
                               "Un <main id=\"contenido\"> por página, con <header>, <nav> y <footer>"))
        if not re.search(r"""href\s*=\s*["']#(?:main|content|contenido|principal)|skip|saltar""", joined, re.I):
            out.append(finding("(proyecto)", 0, "W5", "baja", "No hay enlace «Saltar al contenido»",
                               "Primer elemento enfocable: <a href=\"#contenido\"> visible al recibir el foco"))
    return out


def seo_checks(texts: dict[str, str]) -> list[dict]:
    """SEO a nivel de archivo o proyecto (B1, B2, B4, B6, B7, B10, B11)."""
    out = []
    names = {os.path.basename(p).lower(): p for p in texts}
    pages = {p: t for p, t in texts.items() if os.path.splitext(p)[1].lower() in PAGE_EXTS
             and re.search(r"<head\b", t, re.I)}
    titles, canonicals = {}, {}
    for path, text in pages.items():
        head = re.search(r"<head\b.*?</head>", text, re.I | re.S)
        head = head.group(0) if head else text
        body = re.search(r"<body\b[^>]*>(.*)</body>", text, re.I | re.S)
        body = body.group(1) if body else ""
        visible = re.sub(r"<script\b.*?</script>|<style\b.*?</style>|<noscript\b.*?</noscript>|<[^>]+>",
                         " ", body, flags=re.I | re.S)
        # B1: SPA cuyo HTML llega vacío
        root = re.search(r"""<div\b[^>]*\bid\s*=\s*["'](?:root|app|__next|svelte)["'][^>]*>\s*</div>""", body, re.I)
        if root and len(visible.split()) < 20 and re.search(r"<script\b[^>]*type\s*=\s*[\"']module", text, re.I):
            out.append(finding(path, line_of(text, root.start()), "B1", "media",
                               "El HTML llega vacío: el contenido solo aparece tras ejecutar JavaScript",
                               "SSR, generación estática o prerendering para las páginas públicas", root.group(0)))
        t = re.search(r"<title\b[^>]*>(.*?)</title>", head, re.I | re.S)
        if t and t.group(1).strip():
            title = " ".join(t.group(1).split())
            titles.setdefault(title, []).append(path)
            if len(title) > 65:
                out.append(finding(path, line_of(text, text.find(t.group(0))), "B7", "baja",
                                   f"<title> de {len(title)} caracteres (se corta en los resultados)",
                                   "Unos 50–60 caracteres: lo que es la página primero, la marca al final"))
        d = re.search(r"""<meta\b[^>]*name\s*=\s*["']description["'][^>]*>""", head, re.I)
        if not d:
            out.append(finding(path, 0, "B7", "baja", "La página no tiene <meta name=\"description\">",
                               "Descripción única de ~120–160 caracteres"))
        else:
            c = re.search(r"""content\s*=\s*["']([^"']*)""", d.group(0), re.I)
            if c and len(c.group(1).strip()) > 170:
                out.append(finding(path, line_of(text, text.find(d.group(0))), "B7", "baja",
                                   f"meta description de {len(c.group(1).strip())} caracteres",
                                   "Unos 120–160 caracteres"))
        if not re.search(r"""property\s*=\s*["']og:(?:title|image)""", head, re.I):
            out.append(finding(path, 0, "B10", "baja", "Sin etiquetas Open Graph (og:title, og:image…)",
                               "og:title, og:description, og:url, og:image absoluta y twitter:card"))
        can = re.search(r"""<link\b[^>]*rel\s*=\s*["']canonical["'][^>]*href\s*=\s*["']([^"']+)""", head, re.I)
        if can:
            canonicals.setdefault(can.group(1).strip(), []).append(path)
        # B11: JSON-LD inválido o con reseñas
        for m in re.finditer(r"""<script\b[^>]*type\s*=\s*["']application/ld\+json["'][^>]*>(.*?)</script>""",
                             text, re.I | re.S):
            n = line_of(text, m.start())
            if ignored(text, n):
                continue
            try:
                json.loads(m.group(1))
            except ValueError:
                out.append(finding(path, n, "B11", "media", "JSON-LD con errores de sintaxis",
                                   "Valídalo con la Prueba de resultados enriquecidos"))
                continue
            if re.search(r"AggregateRating|\"Review\"", m.group(1)):
                out.append(finding(path, n, "B11", "baja", "JSON-LD con valoraciones o reseñas",
                                   "Solo reseñas reales y visibles en la página (L10)"))
    for title, paths in titles.items():
        if len(paths) > 1:
            out.append(finding("(proyecto)", 0, "B7", "media",
                               f"El mismo <title> en {len(paths)} páginas: «{title[:60]}»",
                               "Un título único por página"))
    for url, paths in canonicals.items():
        if len(paths) > 1:
            out.append(finding("(proyecto)", 0, "B6", "media",
                               f"El mismo canonical en {len(paths)} páginas: {url}",
                               "Cada página con su propio canonical absoluto"))
    # B2: robots.txt que bloquea todo; cabecera X-Robots-Tag noindex
    robots = names.get("robots.txt")
    if robots:
        txt = texts[robots]
        for block in re.split(r"(?im)^(?=user-agent\s*:)", txt):
            if re.match(r"(?i)user-agent\s*:\s*\*", block) and re.search(r"(?im)^disallow\s*:\s*/\s*$", block):
                out.append(finding(robots, line_of(txt, txt.find(block)), "B2", "alta",
                                   "robots.txt bloquea toda la web (User-agent: * / Disallow: /)",
                                   "Bloquea solo lo privado (/admin, /api); para desindexar, noindex"))
        if "sitemap:" not in txt.lower():
            out.append(finding(robots, 0, "B4", "baja", "robots.txt sin la línea Sitemap:",
                               "Sitemap: https://dominio/sitemap.xml"))
    for path, text in texts.items():
        if os.path.basename(path).lower() in {"vercel.json", "netlify.toml", "_headers", ".htaccess",
                                              "nginx.conf", "next.config.js", "next.config.mjs", "next.config.ts"}:
            m = re.search(r"X-Robots-Tag[\"']?\s*[:,]?\s*(?:[\"']?value[\"']?\s*[:=]\s*)?[\"']?\s*noindex", text, re.I)
            if m:
                out.append(finding(path, line_of(text, m.start()), "B2", "media",
                                   "Cabecera X-Robots-Tag: noindex en la configuración",
                                   "Solo en staging; en producción la web debe poder indexarse"))
    # B4: hay páginas públicas pero ni robots.txt ni sitemap
    front = [p for p in texts if os.path.splitext(p)[1].lower() in MARKUP_EXTS]
    joined = "\n".join(texts.values())
    if front and pages:
        if not robots:
            out.append(finding("(proyecto)", 0, "B4", "baja", "No hay robots.txt",
                               "robots.txt con las rutas privadas y la línea Sitemap:"))
        if "sitemap.xml" not in names and not re.search(r"sitemap", joined, re.I) \
                and not any(re.search(r"sitemap\.(?:ts|js|mjs|xml)$", p, re.I) for p in texts):
            out.append(finding("(proyecto)", 0, "B4", "baja", "No hay sitemap.xml",
                               "Genera el sitemap desde las rutas reales (next-sitemap, @astrojs/sitemap…)"))
    return out


def frontperf_checks(texts: dict[str, str]) -> list[dict]:
    """Rendimiento del frontend a nivel de archivo o proyecto (N4, N5, N6, N11, N13)."""
    out = []
    third = set()
    for path, text in texts.items():
        ext = os.path.splitext(path)[1].lower()
        norm = path.replace("\\", "/")
        # N4: "use client" en una página o layout del App Router
        if ext in {".tsx", ".jsx", ".js", ".ts"} and re.search(r"/app/(?:.*/)?(?:page|layout)\.[jt]sx?$", norm) \
                and re.match(r"""\s*(?://[^\n]*\n\s*|/\*.*?\*/\s*)*["']use client["']""", text, re.S):
            if not ignored(text, 1):
                out.append(finding(path, 1, "N4", "media", "\"use client\" en una página o layout entero",
                                   "Componente de servidor; \"use client\" solo en las hojas interactivas"))
        if ext in {".html", ".htm", ".php", ".astro"}:
            head = re.search(r"<head\b.*?</head>", text, re.I | re.S)
            if head:
                for m in re.finditer(r"<script\b[^>]*\bsrc\s*=[^>]*>", head.group(0), re.I):
                    tag = m.group(0)
                    if not re.search(r"\b(?:defer|async)\b|type\s*=\s*[\"']?module", tag, re.I):
                        pos = head.start() + m.start()
                        n = line_of(text, pos)
                        if not ignored(text, n):
                            out.append(finding(path, n, "N6", "media", "Script síncrono en el <head> (bloquea el renderizado)",
                                               "defer, async o type=\"module\"", tag[:90]))
            for m in re.finditer(r"""<script\b[^>]*\bsrc\s*=\s*["'](?:https?:)?//([^/"']+)""", text, re.I):
                third.add(m.group(1).lower())
            # N13: Google Fonts con demasiados pesos o estilos
            for m in re.finditer(r"""fonts\.googleapis\.com/css2?\?[^"'>]+""", text, re.I):
                url = m.group(0)
                weights = sum(len(re.findall(r"\d{3}", w)) for w in re.findall(r"wght@([\d;,.]+)", url))
                fams = url.count("family=")
                if weights > 6 or fams > 2:
                    out.append(finding(path, line_of(text, m.start()), "N13", "baja",
                                       f"Google Fonts con {fams} familia(s) y {weights} pesos",
                                       "Una fuente variable o 2–3 pesos, con subset y alojada por ti (L3)", url[:90]))
        # N11: listeners o intervalos creados en efectos y nunca eliminados
        if ext in {".jsx", ".tsx", ".js", ".ts", ".vue", ".svelte"} and \
                re.search(r"\buseEffect\b|\bonMounted\b|\bonMount\b|\bmounted\s*\(", text):
            for create, clean, what in (("addEventListener", "removeEventListener", "addEventListener sin removeEventListener"),
                                        ("setInterval", "clearInterval", "setInterval sin clearInterval")):
                m = re.search(r"\b" + create + r"\s*\(", text)
                if m and clean not in text and "AbortController" not in text and "signal" not in text:
                    n = line_of(text, m.start())
                    if not ignored(text, n):
                        out.append(finding(path, n, "N11", "media", f"Posible fuga de memoria: {what}",
                                           "Límpialo en el return del efecto (o en onUnmounted / onDestroy)"))
    if len(third) > 5:
        out.append(finding("(proyecto)", 0, "N5", "baja",
                           f"Scripts de {len(third)} dominios de terceros: {', '.join(sorted(third)[:8])}",
                           "Inventario y presupuesto; carga diferida o tras la interacción; una sola analítica"))
    return out


TEST_FILE = re.compile(r"(?:[._-](?:test|spec|cy|e2e)\.[cm]?[jt]sx?$)|(?:^|/)(?:__tests__|cypress|e2e|playwright)/.*\.[cm]?[jt]sx?$")
WEB_MATCHERS = (r"toBe(?:Visible|Hidden|Enabled|Disabled|Checked|Focused|Editable|Empty|Attached|InViewport)|"
                r"toHave(?:Text|URL|Title|Count|Value|Values|Attribute|Class|CSS|Id|Screenshot|AccessibleName|"
                r"AccessibleDescription|Role|JSProperty)|toContainText")
# (id, severidad, mensaje, arreglo, patrón) — solo para archivos de test del frontend
TEST_RULES = [
    ("Q15", "alta", "Test con .only/fit: solo se ejecuta ese y el resto pasa en verde",
     "Quítalo; forbidOnly en Playwright y no-focused-tests en ESLint",
     re.compile(r"\b(?:it|test|describe|context|suite)\.only\s*\(|\bf(?:it|describe)\s*\(")),
    ("Q4", "media", "Espera fija en un test",
     "Espera a una condición: await expect(...).toBeVisible(), findBy…, waitForResponse, cy.wait(\"@alias\")",
     re.compile(r"\bwaitForTimeout\s*\(|\bcy\.wait\(\s*\d|new\s+Promise\(\s*\(?\s*\w+\s*\)?\s*=>\s*setTimeout\(|\bsleep\(\s*\d")),
    ("Q3", "baja", "fireEvent en vez de userEvent",
     "const user = userEvent.setup(); await user.click(...)",
     re.compile(r"\bfireEvent\.(?:click|change|input|keyDown|keyUp|keyPress|submit|focus|blur|mouseOver|pointerDown)\s*\(")),
    ("Q3", "media", "userEvent sin await (la acción no ha terminado cuando se comprueba)",
     "await user.click(...) / await user.type(...)",
     re.compile(r"^(?!.*\bawait\b)(?!.*\breturn\b).*\b(?:user|userEvent)\.(?:click|dblClick|type|keyboard|hover|unhover|selectOptions|clear|upload|tab|paste|pointer)\s*\(")),
    ("Q5", "media", "waitFor vacío",
     "Espera a algo concreto: await screen.findByRole(...)",
     re.compile(r"\bwaitFor\(\s*\(\)\s*=>\s*\{\s*\}\s*\)")),
    ("Q5", "baja", "waitFor con getBy dentro",
     "await screen.findBy…(...) hace lo mismo y es más claro",
     re.compile(r"\bwaitFor\(\s*\(\)\s*=>\s*(?:screen\.)?getBy\w+\(")),
    ("Q1", "media", "Selector frágil (estructura, XPath o clase generada)",
     "getByRole / getByLabel / getByText; data-testid como último recurso",
     re.compile(r":nth-(?:child|of-type)\(|\bxpath=|locator\(\s*[\"'`]//|\.(?:css|sc|jsx|emotion)-[a-zA-Z0-9]{4,}\b")),
    ("Q1", "baja", "Búsqueda por selector CSS en vez de por rol o etiqueta",
     "screen.getByRole(...) / page.getByRole(...) / cy.findByRole(...)",
     re.compile(r"\b(?:container|document|baseElement)\.querySelector(?:All)?\(|\bcy\.get\(\s*[\"'`](?:[.#]|div|span|button|input|a\b)|\bpage\.(?:locator|\$\$?)\(\s*[\"'`](?:[.#]|div|span|button)")),
    ("Q2", "media", "Test de la implementación (Enzyme, estado interno)",
     "Testing Library: comprueba lo que se ve y lo que pasa",
     re.compile(r"""from\s+["']enzyme["']|\bshallow\(\s*<|\.(?:state|instance|setState)\(\s*\)|\.setState\(""")),
    ("Q9", "baja", "fetch mockeado a mano",
     "MSW con respuestas basadas en la API real (incluye errores y lentitud)",
     re.compile(r"\b(?:global|globalThis|window)\.fetch\s*=|\b(?:vi|jest)\.spyOn\(\s*(?:global|globalThis|window)\s*,\s*[\"']fetch|vi\.stubGlobal\(\s*[\"']fetch")),
    ("Q10", "media", "Aserción que no puede fallar",
     "Comprueba un comportamiento concreto: texto, estado, petición",
     re.compile(r"expect\(\s*true\s*\)\.toBe(?:Truthy)?\(\s*(?:true)?\s*\)|expect\(\s*(?:container|wrapper|component|baseElement|view|rendered|screen)\s*\)\.(?:toBeTruthy|toBeDefined|toBeInTheDocument)\(\)|expect\(\s*(?:render|mount)\(")),
    ("Q11", "baja", "Snapshot de una página o componente entero",
     "Aserciones explícitas; para el aspecto, toHaveScreenshot en un entorno fijo",
     re.compile(r"expect\(\s*(?:container|baseElement|asFragment\(\)|tree|wrapper|document\.body|component|view|html)\s*(?:\.\w+)?\s*\)\.toMatch(?:Inline)?Snapshot\(")),
    ("Q14", "media", "Contraseña escrita en el test",
     "Usuarios de prueba creados en el test y credenciales desde variables de entorno",
     re.compile(r"""(?:fill|type)\(\s*[^,]*(?:password|contrase|pass)\w*[^,]*,\s*["'][^"'${}]{6,}["']""", re.I)),
]


def frontest_checks(texts: dict[str, str]) -> list[dict]:
    """Testing del frontend (Q*): solo archivos de test JS/TS y la configuración de Playwright/Cypress."""
    out = []
    tests = {}
    for path, text in texts.items():
        norm = path.replace("\\", "/")
        name = os.path.basename(norm)
        if re.match(r"playwright\.config\.[cm]?[jt]s$", name):
            m = re.search(r"\bretries\s*:\s*(?:process\.env\.CI\s*\?\s*)?([3-9]|\d{2,})", text)
            if m:
                out.append(finding(path, line_of(text, m.start()), "Q7", "media",
                                   f"retries: {m.group(1)} (esconde tests inestables)",
                                   "Como mucho 1–2 en CI y --fail-on-flaky-tests", m.group(0)))
            if "forbidOnly" not in text:
                out.append(finding(path, 0, "Q15", "baja", "playwright.config sin forbidOnly",
                                   "forbidOnly: !!process.env.CI"))
            continue
        if re.match(r"cypress\.config\.[cm]?[jt]s$", name):
            m = re.search(r"\brunMode\s*:\s*([3-9]|\d{2,})|\bretries\s*:\s*([3-9]|\d{2,})", text)
            if m:
                out.append(finding(path, line_of(text, m.start()), "Q7", "media", "Demasiados reintentos en Cypress",
                                   "Como mucho 1–2 y arregla la causa de la inestabilidad", m.group(0)))
            continue
        if not TEST_FILE.search(norm):
            continue
        tests[path] = text
        playwright = "@playwright/test" in text
        for n, line in enumerate(text.splitlines(), 1):
            if IGNORE_MARK in line:
                continue
            for rid, sev, msg, fix, pat in TEST_RULES:
                m = pat.search(line)
                if m:
                    out.append(finding(path, n, rid, sev, msg, fix, m.group(0)))
            # Q5: aserción web de Playwright sin await (pasa sin comprobar nada)
            if playwright and re.search(r"\bexpect\((?!.*\bawait\b).*\)\s*(?:\.not)?\.(?:" + WEB_MATCHERS + r")\s*\(", line) \
                    and not re.search(r"\b(?:await|return)\b", line.split("expect(")[0]):
                out.append(finding(path, n, "Q5", "alta", "Aserción de Playwright sin await: el test no comprueba nada",
                                   "await expect(...).toBeVisible(); activa no-floating-promises", line.strip()[:90]))
        # Q10: archivo con tests y ninguna aserción
        if re.search(r"\b(?:it|test)\s*\(", text) and not re.search(
                r"\bexpect\b|\bassert\b|\.should\(|\bcy\.(?:contains|findBy)|toMatch|toHave", text):
            out.append(finding(path, 0, "Q10", "media", "Archivo de tests sin ninguna aserción",
                               "Cada test comprueba un resultado concreto"))
    # Q13: hay tests de interfaz pero ninguna comprobación de accesibilidad
    joined = "\n".join(tests.values())
    if tests and re.search(r"@testing-library|@playwright/test|cypress", joined) \
            and not re.search(r"axe|toHaveNoViolations|checkA11y|AxeBuilder", joined):
        out.append(finding("(proyecto)", 0, "Q13", "baja", "Los tests de interfaz no comprueban la accesibilidad",
                           "jest-axe / vitest-axe o @axe-core/playwright en las pantallas principales"))
    return out


LLM_SDK = re.compile(r"""(?:from\s+["']?(?:openai|anthropic|@anthropic-ai/sdk|@ai-sdk/[\w-]+|ai|@google/gen(?:erative-)?ai|google\.genai|google\.generativeai|langchain[\w.-]*|@langchain/[\w-]+|llama_index[\w.]*|mistralai|@mistralai/[\w-]+|groq|groq-sdk|cohere|cohere-ai|ollama|litellm)["']?(?:\s|;|$))"""
                     r"""|^\s*import\s+(?:openai|anthropic|ollama|litellm|cohere|mistralai)\b"""
                     r"""|require\(\s*["'](?:openai|@anthropic-ai/sdk|groq-sdk|@google/generative-ai|ai)["']\s*\)""", re.M)
LLM_CALL = re.compile(r"\b(?:chat\.completions\.create|completions\.create|responses\.create|messages\.create|messages\.stream|"
                      r"generate_?[Cc]ontent(?:Stream)?|generateText|streamText|generateObject|streamObject|"
                      r"\.invoke\(|\.ainvoke\(|ollama\.chat|litellm\.(?:a?completion)|ChatCompletion\.create)")
LLM_OUT = r"(?:completion|response|resp|res|result|output|answer|reply|msg|message|choices\[0\]|content\[0\]|output_text|\.text\b|llm)"
RETIRED_MODEL = re.compile(r"""["'`](?:gpt-3\.5-turbo[\w.-]*|text-davinci-\d+|code-davinci-\d+|davinci-\d+|gpt-4-(?:0314|0613|32k)[\w-]*|"""
                           r"""claude-(?:instant[\w.-]*|1(?:\.\d)?|2(?:\.\d)?|v\d)|text-bison[\w@-]*|chat-bison[\w@-]*|gemini-pro|gemini-1\.0[\w.-]*)["'`]""")


def llm_checks(texts: dict[str, str]) -> list[dict]:
    """Apps con LLM (I*): solo archivos que importan un SDK de LLM."""
    out = []
    llm_files = {p: t for p, t in texts.items() if LLM_SDK.search(t)}
    if not llm_files:
        return out

    def add(path, text, pos, iid, sev, msg, fix, match=""):
        n = line_of(text, pos) if pos is not None else 0
        if not (n and ignored(text, n)):
            out.append(finding(path, n, iid, sev, msg, fix, match))

    joined = "\n".join(texts.values())
    for path, text in llm_files.items():
        norm = path.replace("\\", "/").lower()
        ext = os.path.splitext(norm)[1]
        calls = list(LLM_CALL.finditer(text))
        # I4: SDK de LLM en código que se ejecuta en el navegador
        server_path = re.search(r"/(?:api|server|functions|lambda|routes?|actions|backend|workers?)/|route\.[jt]s$|"
                                r"\+server\.[jt]s$|\+page\.server|\.server\.[jt]sx?$|server\.[jt]s$", norm)
        client = ext in {".jsx", ".tsx", ".vue", ".svelte"} or re.match(r"""\s*["']use client["']""", text)
        if client and not server_path and ext in JS_EXTS:
            m = LLM_SDK.search(text)
            add(path, text, m.start(), "I4", "alta", "SDK de LLM importado en código del cliente (expone la clave)",
                "Llama al modelo desde tu servidor, con la sesión comprobada y límites por usuario", m.group(0).strip())
        for m in RETIRED_MODEL.finditer(text):
            add(path, text, m.start(), "I13", "media", f"Modelo retirado o muy antiguo: {m.group(0)}",
                "Comprueba el nombre del modelo en la documentación actual del proveedor", m.group(0))
        m = re.search(r"\bopenai\.(?:ChatCompletion|Completion)\.create\b", text)
        if m:
            add(path, text, m.start(), "I13", "media", "API antigua del SDK de OpenAI (anterior a la 1.0)",
                "client.chat.completions.create / client.responses.create del SDK actual", m.group(0))
        lines = text.splitlines()
        for n, line in enumerate(lines, 1):
            if IGNORE_MARK in line:
                continue
            # I1: texto del usuario interpolado en el mensaje de sistema
            if re.search(r"\bsystem\b", line, re.I) and re.search(
                    r"(?:\$\{|\bf[\"']|\{\w+\}|\+\s*\w|\.format\()", line) and re.search(
                    r"\b(?:req(?:uest)?\.(?:body|query|params)|body\.|input|query|user_?(?:input|message|text)|question|"
                    r"prompt|message|params|searchParams|formData|document|page_?content|email)\b", line, re.I):
                add(path, text, None, "I1", "media", "Texto externo dentro del mensaje de sistema (inyección de prompts)",
                    "Instrucciones fijas en system; lo del usuario o lo externo, en su propio mensaje y marcado como datos")
                out[-1]["line"] = n
                out[-1]["match"] = line.strip()[:90]
            # I2: salida del modelo ejecutada
            m = re.search(r"\b(?:eval|exec|execSync|spawnSync|new\s+Function|os\.system|subprocess\.\w+|cursor\.execute|"
                          r"\.raw|\$queryRawUnsafe|\.query)\s*\([^)]*" + LLM_OUT, line)
            if m:
                out.append(finding(path, n, "I2", "alta", "Salida del modelo ejecutada como código, comando o SQL",
                                   "Acciones o consultas predefinidas con parámetros validados; código solo en sandbox",
                                   m.group(0)[:90]))
            # I2: salida del modelo insertada como HTML
            m = re.search(r"(?:\.innerHTML\s*=|dangerouslySetInnerHTML|v-html\s*=|\{@html)[^;]*" + LLM_OUT, line)
            if m and not re.search(r"DOMPurify|sanitize", line):
                out.append(finding(path, n, "I2", "alta", "Salida del modelo insertada como HTML sin sanear",
                                   "Renderiza Markdown escapando el HTML (o DOMPurify) y limita enlaces e imágenes",
                                   m.group(0)[:90]))
            # I8: JSON.parse / json.loads de la respuesta
            m = re.search(r"\b(?:JSON\.parse|json\.loads)\(\s*[^)]*" + LLM_OUT, line)
            if m and not re.search(r"response_format|json_schema|output_config|zodResponseFormat|generateObject|"
                                   r"with_structured_output|(?<!JSON)\.parse\(|structured", text):
                out.append(finding(path, n, "I8", "media", "Se analiza la respuesta del modelo como JSON sin salida estructurada",
                                   "Salidas estructuradas con esquema y validación (Zod, Pydantic)", m.group(0)[:90]))
            # I6: prompts o mensajes completos en los logs
            m = re.search(r"\b(?:console\.(?:log|info|debug)|logger\.\w+|logging\.\w+|print)\(\s*[^)]*\b(?:prompt|messages|system_?prompt)\b", line)
            if m:
                out.append(finding(path, n, "I6", "baja", "Se registran prompts o mensajes completos (pueden llevar datos personales)",
                                   "Registra metadatos (modelo, tokens, coste, versión del prompt), no el contenido",
                                   m.group(0)[:90]))
        if calls:
            first = calls[0]
            # I5: sin límite de tokens de salida
            if not re.search(r"max_?(?:completion_|output_)?tokens|max(?:Output)?Tokens|maxCompletionTokens|num_predict|max_new_tokens", text, re.I):
                add(path, text, first.start(), "I5", "media", "Llamada al modelo sin límite de tokens de salida",
                    "Fija max_tokens (o el equivalente) según la tarea", first.group(0))
            # I5: bucle de agente sin máximo de pasos
            loop = re.search(r"while\s*(?:True|\(\s*true\s*\))|for\s*\(\s*;\s*;\s*\)", text)
            if loop and not re.search(r"max_?(?:steps|iterations|turns|rounds)|max(?:Steps|Iterations|Turns)|stopWhen|stepCountIs|recursion_limit", text, re.I):
                add(path, text, loop.start(), "I5", "media", "Bucle de agente sin máximo de pasos",
                    "Tope de pasos y de gasto por tarea", loop.group(0))
            # I9: no se comprueba por qué terminó la respuesta
            reads = re.search(r"choices\[0\]\.message\.content|content\[0\]\.text|\.output_text\b|response\.text\b|\.text\(\)", text)
            if reads and not re.search(r"stop_reason|finish_reason|finishReason|stopReason|refusal|stop_details", text):
                add(path, text, reads.start(), "I9", "baja", "No se comprueba por qué terminó la respuesta",
                    "Comprueba stop_reason / finish_reason (cortada, rechazada, filtrada) antes de usarla", reads.group(0))
        # I14: búsqueda vectorial sin filtro por usuario o cliente
        for m in re.finditer(r"\b(?:similarity_search(?:_with_score|_by_vector)?|max_marginal_relevance_search|as_retriever)\((?![^)]*(?:filter|where|tenant|user_id|namespace))[^)]*\)"
                             r"|\.query\(\s*\{(?=[^}]*\b(?:vector|topK|top_k|queryEmbeddings|query_embeddings)\b)(?![^}]*\b(?:filter|where|namespace)\b)", text):
            add(path, text, m.start(), "I14", "baja", "Búsqueda vectorial sin filtro por usuario, cliente o permisos",
                "Filtra por tenant/usuario en la propia búsqueda, no después", m.group(0)[:90])
    # I15: modelos o código remoto cargados sin precaución (cualquier archivo Python)
    for path, text in texts.items():
        if not path.lower().endswith(".py"):
            continue
        for m in re.finditer(r"\btorch\.load\((?![^)]*weights_only\s*=\s*True)[^)]*\)|trust_remote_code\s*=\s*True", text):
            add(path, text, m.start(), "I15", "media", "Carga de modelo que puede ejecutar código",
                "safetensors, torch.load(..., weights_only=True) y nada de trust_remote_code sin revisarlo", m.group(0)[:90])
    # I5: hay llamadas al modelo pero ningún límite de peticiones
    if any(LLM_CALL.search(t) for t in llm_files.values()) and not re.search(
            r"rate.?limit|ratelimit|slowapi|limiter|throttl|express-rate-limit|@upstash/ratelimit|RateLimit", joined, re.I):
        out.append(finding("(proyecto)", 0, "I5", "media", "Se llama a un LLM y no hay ningún límite de peticiones por usuario",
                           "Rate limit por usuario y día, y límite de gasto en el proveedor"))
    # I12: sin evals
    if not re.search(r"promptfoo|deepeval|ragas|braintrust|langsmith|inspect_ai|openai\.evals|\bevals?\b", joined, re.I) \
            and not any(re.search(r"(?:^|[/\\])evals?(?:[/\\]|\.)|\.eval\.", p, re.I) for p in texts):
        out.append(finding("(proyecto)", 0, "I12", "baja", "Se usa un LLM y no se encuentran evals",
                           "Un conjunto de casos reales con criterios de acierto, ejecutado en CI"))
    return out


TS_RULES = [
    ("C2", "media", "Doble aserción (as unknown as): se salta el compilador",
     "Estrecha el tipo comprobándolo, o valida el dato con un esquema",
     re.compile(r"\bas\s+unknown\s+as\b")),
    ("C3", "media", "Dato externo con aserción de tipo y sin validar",
     "Valida con un esquema (Zod, Valibot) y usa z.infer",
     re.compile(r"\.json\(\)\s*\)?\s*as\s+[A-Z]\w*|JSON\.parse\([^;]*\)\s*as\s+[A-Z]\w*")),
    ("C3", "baja", "Variable de entorno con ! (puede no existir)",
     "Valida las variables de entorno al arrancar (@t3-oss/env o un esquema)",
     re.compile(r"\bprocess\.env\.\w+!|\bimport\.meta\.env\.\w+!")),
    ("C5", "baja", "Tipo que no dice nada (Function, Object, {}, Record<string, any>)",
     "Firma concreta, unión de literales o unknown",
     re.compile(r"(?<=[\w)?]):\s*(?:Function|Object)\b(?!\.)|(?<=[\w)?]):\s*\{\}\s*[;,)=]|Record<\s*string\s*,\s*any\s*>")),
    ("C6", "media", "catch (e: any)",
     "catch (e: unknown) y comprueba e instanceof Error",
     re.compile(r"catch\s*\(\s*\w+\s*:\s*any\s*\)")),
    ("C6", "media", "Se lanza una cadena en vez de un Error",
     "throw new Error(\"…\") o una subclase con código",
     re.compile(r"\bthrow\s+[\"'`]")),
    ("C12", "media", "Componente definido dentro de otro componente (se recrea en cada render)",
     "Defínelo a nivel de módulo y pásale lo que necesite por props",
     re.compile(r"^\s{2,}(?:const|let)\s+[A-Z][A-Za-z0-9]*\s*=\s*(?:React\.)?(?:memo\()?\s*\([^)]*\)\s*(?::\s*\w[\w.<>]*\s*)?=>\s*[(<]|^\s{2,}function\s+[A-Z][A-Za-z0-9]*\s*\([^)]*\)\s*\{")),
    ("C13", "baja", "Import relativo muy profundo",
     "Alias de rutas (@/…) y estructura por funcionalidad",
     re.compile(r"""from\s+["'](?:\.\./){4,}|require\(\s*["'](?:\.\./){4,}""")),
    ("C14", "baja", "z-index enorme",
     "Escala de z-index en los tokens (--z-dropdown, --z-modal, --z-toast)",
     re.compile(r"z-index\s*:\s*\d{4,}|\bz-\[\d{4,}\]|zIndex\s*:\s*\d{4,}")),
    ("C15", "media", "URL de localhost en el código",
     "URL base desde la configuración (variable de entorno validada)",
     re.compile(r"""["'`]https?://(?:localhost|127\.0\.0\.1)(?::\d+)?/""")),
    ("C16", "media", "eslint-disable de un archivo entero",
     "Desactiva solo la regla concreta en la línea concreta, con el motivo",
     re.compile(r"/\*\s*eslint-disable\s*\*/|^\s*//\s*eslint-disable\s*$")),
    ("C16", "media", "Aviso de exhaustive-deps silenciado",
     "Arregla las dependencias del efecto (o saca la lógica del efecto)",
     re.compile(r"eslint-disable(?:-next-line|-line)?\s+react-hooks/exhaustive-deps")),
]
COMPONENT_BASES = r"(?:Button|Btn|Modal|Dialog|Card|Input|TextField|Dropdown|Select|Spinner|Loader|Toast|Navbar|NavBar|Header|Footer|Sidebar|Badge|Avatar|Tooltip)"


def ts_arch_checks(texts: dict[str, str]) -> list[dict]:
    """TypeScript y arquitectura del frontend (C*)."""
    out = []
    code_exts = {".ts", ".tsx", ".js", ".jsx", ".mts", ".cts", ".vue", ".svelte", ".astro"}
    is_ts_project = any(os.path.basename(p) == "tsconfig.json" for p in texts) or \
        any(p.endswith((".ts", ".tsx")) for p in texts)
    important = 0
    groups: dict[str, list[str]] = {}
    for path, text in texts.items():
        name = os.path.basename(path)
        ext = os.path.splitext(path)[1].lower()
        # C1: tsconfig sin strict o con strict desactivado
        if name == "tsconfig.json":
            m = re.search(r"\"(?:strict|noImplicitAny|strictNullChecks)\"\s*:\s*false", text)
            if m:
                out.append(finding(path, line_of(text, m.start()), "C1", "alta", f"Compilador relajado: {m.group(0)}",
                                   "\"strict\": true (y noUncheckedIndexedAccess)", m.group(0)))
            elif not re.search(r"\"strict\"\s*:\s*true", text) and not re.search(r"\"(?:extends|references)\"", text):
                out.append(finding(path, 0, "C1", "media", "tsconfig.json sin \"strict\": true",
                                   "\"strict\": true desde el principio"))
            continue
        if re.match(r"next\.config\.[cm]?[jt]s$", name):
            for m in re.finditer(r"ignore(?:BuildErrors|DuringBuilds)\s*:\s*true", text):
                sev = "alta" if "BuildErrors" in m.group(0) else "media"
                out.append(finding(path, line_of(text, m.start()), "C1", sev,
                                   "El build ignora los errores de " + ("tipos" if sev == "alta" else "ESLint"),
                                   "Que el build falle; arregla los errores", m.group(0)))
            continue
        if ext not in code_exts and ext not in CSS_EXTS:
            continue
        important += len(re.findall(r"!important\b", text))
        if ext in CSS_EXTS:
            for n, line in enumerate(text.splitlines(), 1):
                m = TS_RULES[8][4].search(line)
                if m and IGNORE_MARK not in line:
                    out.append(finding(path, n, "C14", "baja", TS_RULES[8][2], TS_RULES[8][3], m.group(0)))
            continue
        is_test = bool(TEST_FILE.search(path.replace("\\", "/")))
        lines = text.splitlines()
        bangs = 0
        for n, line in enumerate(lines, 1):
            if IGNORE_MARK in line:
                continue
            for rid, sev, msg, fix, pat in TS_RULES:
                ts_only = rid in ("C2", "C3", "C5") or (rid == "C6" and "catch" in msg)
                if ts_only and ext not in {".ts", ".tsx", ".mts", ".cts", ".vue", ".svelte", ".astro"}:
                    continue
                if rid == "C12" and ext not in {".tsx", ".jsx"}:
                    continue
                if is_test and (rid == "C15" or (rid == "C3" and "entorno" in msg)):
                    continue
                m = pat.search(line)
                if m:
                    out.append(finding(path, n, rid, sev, msg, fix, m.group(0).strip()[:90]))
            if ext in {".ts", ".tsx", ".mts", ".cts"}:
                bangs += len(re.findall(r"(?<=[\w\])])!(?=\.|\)|;|,|\]|\s*$)", line))
        if bangs > 5 and not is_test:
            out.append(finding(path, 0, "C2", "baja", f"{bangs} aserciones no nulas (!) en el archivo",
                               "Comprueba el valor (if, ?., ??) en vez de afirmar que existe"))
        # C8: componentes gigantes
        if ext in {".tsx", ".jsx", ".vue", ".svelte"} and not is_test:
            if len(lines) > 400:
                out.append(finding(path, 0, "C8", "media", f"Componente de {len(lines)} líneas",
                                   "Divide por responsabilidad: lógica en funciones, datos en hooks, UI en componentes pequeños"))
            states = len(re.findall(r"\buseState\s*[<(]", text))
            if states > 8:
                out.append(finding(path, 0, "C8", "baja", f"{states} useState en un solo componente",
                                   "Agrupa el estado (useReducer, uniones discriminadas) o divide el componente"))
            base = re.sub(r"\.(?:tsx|jsx|vue|svelte)$", "", name)
            m = re.fullmatch(r"(?:Custom|Primary|Secondary|Base|My|App|New|Styled|Simple|Fancy|Reusable|Generic|Common|Main)?"
                             + COMPONENT_BASES + r"(?:2|V2|New|Component|Copy|Old)?", base)
            if m:
                core = re.search(COMPONENT_BASES, base).group(0).lower().replace("btn", "button").replace("navbar", "navbar")
                groups.setdefault(core, []).append(base)
        if ext in {".ts", ".tsx", ".js", ".jsx"} and re.search(r"(?:^|[/\\])(?:utils|helpers|common|misc)\.[jt]sx?$", path) \
                and len(lines) > 500:
            out.append(finding(path, 0, "C13", "baja", f"{name} de {len(lines)} líneas",
                               "Reparte por funcionalidad (features/…) o por tema (lib/fechas, lib/dinero)"))
    for core, names in groups.items():
        uniq = sorted(set(names))
        if len(uniq) > 1:
            out.append(finding("(proyecto)", 0, "C9", "baja", f"Componentes que parecen duplicados: {', '.join(uniq)}",
                               "Un solo componente con variantes (cva / tailwind-variants)"))
    if important > 10:
        out.append(finding("(proyecto)", 0, "C14", "baja", f"!important aparece {important} veces",
                           "Capas de cascada (@layer) y una sola estrategia de estilos"))
    # C16: proyecto TypeScript sin linter
    names = {os.path.basename(p).lower() for p in texts}
    pkg = "\n".join(t for p, t in texts.items() if os.path.basename(p) == "package.json")
    if is_ts_project and pkg and not re.search(r"\"(?:eslint|@biomejs/biome|oxlint)\"", pkg) \
            and not any(n.startswith((".eslintrc", "eslint.config", "biome.json")) for n in names):
        out.append(finding("(proyecto)", 0, "C16", "baja", "Proyecto TypeScript sin ESLint, Biome ni Oxlint",
                           "typescript-eslint (strict-type-checked) + react-hooks + jsx-a11y, y en CI"))
    return out


BACKEND_FW = re.compile(r"""(?:from\s+["']|require\(\s*["'])(?:express|fastify|koa|hono|@nestjs/core|@hapi/hapi)["']"""
                        r"""|^\s*(?:from|import)\s+(?:flask|fastapi|django|starlette|aiohttp|sanic|litestar)\b""", re.M)


def obs_checks(texts: dict[str, str]) -> list[dict]:
    """Errores y observabilidad en producción (O*)."""
    out = []
    if not texts:
        return out
    joined = "\n".join(texts.values())
    norm = {p: p.replace("\\", "/") for p in texts}
    code = {p: t for p, t in texts.items()
            if os.path.splitext(p)[1].lower() in (JS_EXTS | {".py", ".mts", ".cts"}) and not TEST_FILE.search(norm[p])}
    backend = {p: t for p, t in code.items() if BACKEND_FW.search(t)}
    # O1: app de React sin error boundary / Next.js App Router sin error.tsx
    react = any(re.search(r"""from\s+["']react["']""", t) or p.endswith((".jsx", ".tsx")) for p, t in code.items())
    if react and not re.search(r"ErrorBoundary|componentDidCatch|getDerivedStateFromError|react-error-boundary", joined):
        app_pages = [p for p in code if re.search(r"/app/(?:.*/)?page\.[jt]sx?$", norm[p])]
        has_error_file = any(re.search(r"/app/(?:.*/)?(?:global-)?error\.[jt]sx?$", norm[p]) for p in texts)
        if app_pages and not has_error_file:
            out.append(finding("(proyecto)", 0, "O1", "media", "Next.js App Router sin error.tsx ni global-error.tsx",
                               "error.tsx por segmento y global-error.tsx, con reintentar y reporte del error"))
        elif not app_pages:
            out.append(finding("(proyecto)", 0, "O1", "media", "App de React sin ningún error boundary (un error deja la pantalla en blanco)",
                               "react-error-boundary por zonas, con pantalla de reintentar y reporte del error"))
    for path, text in code.items():
        for n, line in enumerate(text.splitlines(), 1):
            if IGNORE_MARK in line:
                continue
            # O3: detalle interno del error enviado al cliente
            m = re.search(r"\bres\.(?:status\(\s*\d+\s*\)\.)?(?:json|send)\(\s*[^;]*\b(?:err|error|e|ex)\.(?:stack|message)\b"
                          r"|\breturn\b[^#\n]*traceback\.format_exc\(\)|detail\s*=\s*str\(\s*(?:e|err|exc|ex)\s*\)", line)
            if m:
                out.append(finding(path, n, "O3", "media", "Se envía al cliente el detalle interno del error",
                                   "Al usuario, un mensaje claro y el ID de la petición; el detalle, al log y al seguimiento de errores",
                                   m.group(0)[:90]))
            # O4: 200 con un error dentro
            m = re.search(r"\bres\.status\(\s*200\s*\)\.json\(\s*\{\s*(?:error|success\s*:\s*false|ok\s*:\s*false)"
                          r"|\bstatus(?:_code)?\s*=\s*200\b[^\n]*[\"']error[\"']", line)
            if m:
                out.append(finding(path, n, "O4", "media", "Respuesta 200 que contiene un error",
                                   "Código HTTP correcto (4xx/5xx) y un formato de error único (Problem Details, RFC 9457)",
                                   m.group(0)[:90]))
            # O8: datos personales enviados al seguimiento de errores
            m = re.search(r"sendDefaultPii\s*:\s*true|send_default_pii\s*=\s*True", line)
            if m:
                out.append(finding(path, n, "O8", "media", "El seguimiento de errores envía datos personales",
                                   "Desactívalo y añade solo el contexto necesario, seudonimizado", m.group(0)))
        # O2: uncaughtException que no termina el proceso
        m = re.search(r"process\.on\(\s*[\"'](?:uncaughtException|unhandledRejection)[\"']", text)
        if m and not re.search(r"process\.exit\(|process\.exitCode\s*=|\bthrow\b", text[m.start():m.start() + 600]):
            out.append(finding(path, line_of(text, m.start()), "O2", "media",
                               "Se captura un error global y el proceso sigue en marcha",
                               "Registra, reporta y termina el proceso (process.exit(1)) para que se reinicie limpio",
                               m.group(0)))
    if backend:
        bj = "\n".join(backend.values()) + "\n" + "\n".join(code.values())
        express = any(re.search(r"""["']express["']""", t) for t in backend.values())
        # O2: Express sin middleware de errores
        if express and not re.search(r"\(\s*(?:err|error|e)\s*(?::\s*\w+)?\s*,\s*req\b[^)]*,\s*res\b[^)]*,\s*next\b", bj) \
                and not re.search(r"express-async-errors|express-async-handler", joined):
            out.append(finding("(proyecto)", 0, "O2", "media", "Express sin middleware de errores",
                               "app.use((err, req, res, next) => …) al final, y Express 5 o un wrapper para los handlers async"))
        # O5: sin logger estructurado y con muchos console.log / print
        if not re.search(r"\b(?:pino|winston|bunyan|log4js|consola|structlog|loguru)\b|logging\.getLogger|"
                         r"logging\.config|new\s+Logger\(|@nestjs/common[^\n]*Logger|fastify\(\s*\{[^}]*logger", bj):
            out.append(finding("(proyecto)", 0, "O5", "baja", "Backend sin logger estructurado",
                               "pino, winston, structlog o logging en JSON, con niveles y request_id"))
        prints = sum(len(re.findall(r"\bconsole\.(?:log|debug)\(", t)) + len(re.findall(r"^\s*print\(", t, re.M))
                     for t in code.values())
        if prints > 10:
            out.append(finding("(proyecto)", 0, "O5", "baja", f"{prints} console.log/print en el código",
                               "Logger con niveles; no-console en el linter"))
        # O7: sin ID de petición ni trazas
        if not re.search(r"request[-_]?id|requestId|x-request-id|correlation[-_]?id|traceparent|opentelemetry|"
                         r"@vercel/otel|cls-rtracer|asgi[-_]correlation[-_]id|django[-_]guid", joined, re.I):
            out.append(finding("(proyecto)", 0, "O7", "baja", "Sin ID de petición ni trazas",
                               "request_id en cada log y en la cabecera X-Request-Id; OpenTelemetry si hay varios servicios"))
        # O10: sin health check
        if not re.search(r"""["'](?:/api)?/(?:health|healthz|livez|readyz|ready|ping|status)["']""", bj):
            out.append(finding("(proyecto)", 0, "O10", "baja", "Sin endpoint de health check",
                               "/livez (el proceso responde) y /readyz (base de datos y lo imprescindible)"))
        # O13: sin apagado ordenado (servidores Node)
        if any(re.search(r"\.listen\(", t) for p, t in backend.items() if not p.endswith(".py")) \
                and "SIGTERM" not in joined and "lightship" not in joined and "terminus" not in joined:
            out.append(finding("(proyecto)", 0, "O13", "baja", "El servidor no gestiona SIGTERM (apagado brusco en cada despliegue)",
                               "Al recibir SIGTERM: dejar de aceptar, terminar lo que está en curso, cerrar conexiones y salir"))
    # O8: sin seguimiento de errores
    has_project = any(os.path.basename(p) in ("package.json", "pyproject.toml", "requirements.txt") for p in texts)
    if has_project and (backend or react) and not re.search(
            r"sentry|rollbar|bugsnag|honeybadger|highlight\.run|@highlight-run|datadog|dd-trace|newrelic|"
            r"opentelemetry|@vercel/otel|appsignal|raygun|airbrake|logrocket|trackjs|glitchtip", joined, re.I):
        out.append(finding("(proyecto)", 0, "O8", "baja", "No se encuentra ninguna herramienta de seguimiento de errores",
                           "Sentry, Rollbar, Bugsnag u OpenTelemetry en frontend y backend, con source maps privados"))
    return out


SECRET_NAME = r"[A-Z0-9_]*(?:SECRET|PASSWORD|PASSWD|TOKEN|API_?KEY|PRIVATE_?KEY|ACCESS_?KEY)[A-Z0-9_]*"
CI_FILES = re.compile(r"(?:^|/)(?:\.github/workflows/[^/]+\.ya?ml|\.gitlab-ci\.ya?ml|\.circleci/config\.ya?ml|"
                      r"azure-pipelines\.ya?ml|bitbucket-pipelines\.ya?ml|Jenkinsfile|\.drone\.ya?ml|"
                      r"\.woodpecker\.ya?ml|cloudbuild\.ya?ml|buildspec\.ya?ml)$")


def deploy_checks(texts: dict[str, str]) -> list[dict]:
    """Despliegue y CI/CD (H*)."""
    out = []
    if not texts:
        return out
    norm = {p: p.replace("\\", "/") for p in texts}
    names = {os.path.basename(p) for p in texts}
    has_project = bool(names & {"package.json", "pyproject.toml", "requirements.txt", "go.mod", "Gemfile",
                                "composer.json", "Cargo.toml", "pom.xml", "build.gradle"})
    # H1: .env sin ignorar
    gitignores = [t for p, t in texts.items() if os.path.basename(p) == ".gitignore"]
    env_ignored = any(re.search(r"^\s*(?:/?\*?\*?/?)\.env(?:\*|\.\*|\.local)?\s*$|^\s*\*\.env\s*$|^\s*\.env\*", g, re.M)
                      for g in gitignores)
    env_files = [p for p in texts if re.fullmatch(r"\.env(?:\.(?:local|production|prod|development|dev|staging))?",
                                                   os.path.basename(p))]
    if env_files and not env_ignored:
        for p in env_files:
            if re.search(r"^\s*\w+\s*=\s*\S", texts[p], re.M):
                out.append(finding(p, 0, "H1", "alta", "Archivo .env con valores y sin ignorar en .gitignore",
                                   ".env* en .gitignore; si ya se subió, revoca y rota las claves"))
    elif has_project and gitignores and not env_ignored:
        out.append(finding("(proyecto)", 0, "H1", "baja", ".gitignore no excluye los archivos .env",
                           "Añade .env* (y !.env.example) al .gitignore"))
    elif has_project and not gitignores:
        out.append(finding("(proyecto)", 0, "H1", "media", "Proyecto sin .gitignore",
                           ".gitignore con .env*, dependencias, builds y archivos locales"))
    for p in texts:
        if re.fullmatch(r"\.env\.(?:example|sample|template)", os.path.basename(p)):
            m = re.search(r"^\s*" + SECRET_NAME + r"\s*=\s*(?![\"']?(?:|changeme|change-me|your[_-]\w*|xxx+|\.\.\.|<[^>]*>|tu[_-]\w*)[\"']?\s*$)\S{12,}",
                          texts[p], re.M)
            if m:
                out.append(finding(p, line_of(texts[p], m.start()), "H1", "media",
                                   "Posible clave real en el archivo de ejemplo", "Deja el valor vacío o un marcador",
                                   m.group(0).strip()[:60]))
    # CI
    ci = {p: t for p, t in texts.items() if CI_FILES.search(norm[p])}
    gh = {p: t for p, t in ci.items() if "/.github/workflows/" in "/" + norm[p]}
    if has_project and not ci and not any(n in names for n in ("vercel.json", "netlify.toml")):
        out.append(finding("(proyecto)", 0, "H3", "baja", "No se encuentra ninguna configuración de CI",
                           "CI en cada PR: instalar con lockfile, tipos, linter, tests y build"))
    for path, text in ci.items():
        lines = text.splitlines()
        is_gh = path in gh
        if is_gh:
            if not re.search(r"^\s*permissions\s*:", text, re.M):
                out.append(finding(path, 0, "H4", "baja", "Workflow sin bloque permissions (token con permisos por defecto)",
                                   "permissions: contents: read arriba y lo necesario en cada job"))
            if re.search(r"\bpull_request_target\b", text) and \
                    re.search(r"ref\s*:\s*\$\{\{\s*github\.(?:event\.pull_request\.head\.(?:sha|ref)|head_ref)", text):
                m = re.search(r"\bpull_request_target\b", text)
                out.append(finding(path, line_of(text, m.start()), "H5", "alta",
                                   "pull_request_target hace checkout del código del PR (se ejecuta con los secretos)",
                                   "Usa pull_request para código de terceros", "pull_request_target"))
        if not re.search(r"\b(?:test|tests|pytest|vitest|jest|playwright|cypress|check|lint|tsc|mypy|ruff|go vet)\b", text):
            out.append(finding(path, 0, "H3", "baja", "La CI no parece ejecutar tests, tipos ni linter",
                               "Tipos, linter y tests obligatorios en cada PR"))
        in_run = False
        run_indent = -1
        for n, line in enumerate(lines, 1):
            if IGNORE_MARK in line:
                continue
            ind = len(line) - len(line.lstrip())
            if re.match(r"\s*-?\s*run\s*:", line):
                in_run, run_indent = True, ind
            elif in_run and line.strip() and ind <= run_indent:
                in_run = False
            m = re.search(r"uses\s*:\s*[\"']?([\w.-]+/[\w./-]+)@([\w.-]+)", line)
            if is_gh and m and not re.fullmatch(r"[0-9a-f]{40}", m.group(2)) \
                    and not m.group(1).startswith(("actions/", "github/", "docker/")) and not m.group(1).startswith("./"):
                out.append(finding(path, n, "H4", "media", f"Acción de terceros fijada por etiqueta: {m.group(1)}@{m.group(2)}",
                                   "Fíjala por SHA de commit (con la versión en un comentario)", m.group(0)))
            m = re.search(r"permissions\s*:\s*write-all", line)
            if m:
                out.append(finding(path, n, "H4", "media", "permissions: write-all",
                                   "Solo los permisos que necesita cada job", m.group(0)))
            if in_run or re.match(r"\s*-?\s*run\s*:", line) or re.match(r"\s*script\s*:", line):
                m = re.search(r"\$\{\{\s*github\.(?:event\.(?:issue|pull_request|comment|review|review_comment|discussion|head_commit|commits|pages)\.[\w.\[\]*]*(?:title|body|message|name|ref|label|email|head_ref)|head_ref)\s*\}\}", line)
                if m:
                    out.append(finding(path, n, "H5", "alta", "Dato del evento interpolado en un comando (inyección en la CI)",
                                       "Pásalo por env: y úsalo como \"$VARIABLE\"", m.group(0)))
                m = re.search(r"\b(?:echo|printf|cat)\b[^\n]*\$\{\{\s*secrets\.", line)
                if m:
                    out.append(finding(path, n, "H2", "media", "Se imprime un secreto en la CI",
                                       "No imprimas secretos; pásalos por env: al programa que los usa", m.group(0)))
                m = re.search(r"\bnpm\s+(?:install|i)\b(?![\w-])(?!\s+-g)(?!\s+--global)", line)
                if m:
                    out.append(finding(path, n, "H3", "baja", "npm install en la CI (no respeta el lockfile)",
                                       "npm ci (o pnpm i --frozen-lockfile)", m.group(0)))
                m = re.search(r"\|\|\s*true\b|;\s*true\s*$|--passWithNoTests|--exit-zero", line)
                if m and re.search(r"\b(?:test|lint|tsc|check|audit|mypy|ruff|eslint|pytest|vitest|jest)\b", line):
                    out.append(finding(path, n, "H3", "media", "Comprobación de la CI que nunca falla",
                                       "Que la CI falle si fallan los tests, los tipos o el linter", m.group(0)))
            m = re.search(r"continue-on-error\s*:\s*true|allow_failure\s*:\s*true", line)
            if m:
                ctx = "\n".join(lines[max(0, n - 6):n + 3])
                if re.search(r"\b(?:test|lint|tsc|check|typecheck|audit|mypy|ruff|eslint|pytest|vitest|jest)\b", ctx):
                    out.append(finding(path, n, "H3", "media", "Comprobación de la CI marcada para no bloquear",
                                       "Arregla la comprobación; que sea obligatoria", m.group(0)))
            m = re.search(r"aws-access-key-id\s*:\s*\$\{\{\s*secrets\.", line)
            if m:
                out.append(finding(path, n, "H2", "baja", "Claves de nube de larga duración en la CI",
                                   "OIDC (role-to-assume) para credenciales temporales", m.group(0)))
    # H7/H8: Dockerfile
    dockerfiles = {p: t for p, t in texts.items() if is_dockerfile(p)}
    for path, text in dockerfiles.items():
        lines = text.splitlines()
        stages = []
        for n, line in enumerate(lines, 1):
            if IGNORE_MARK in line:
                continue
            m = re.match(r"\s*FROM\s+(?:--platform=\S+\s+)?(\S+)(?:\s+AS\s+(\S+))?", line, re.I)
            if m:
                img = m.group(1)
                stages.append((m.group(2) or "").lower())
                if img.lower() not in [st for st in stages[:-1] if st] and img.lower() != "scratch" and "$" not in img:
                    if img.endswith(":latest") or (":" not in img.split("/")[-1] and "@" not in img):
                        out.append(finding(path, n, "H7", "media", f"Imagen base sin versión fija: {img}",
                                           "Versión concreta (mejor con digest) y variante pequeña", line.strip()))
            m = re.match(r"\s*(?:ENV|ARG)\s+(" + SECRET_NAME + r")(?:\s*=\s*|\s+)(\S+)", line, re.I)
            if m and not m.group(2).startswith("$"):
                out.append(finding(path, n, "H2", "alta", f"Secreto en el Dockerfile ({m.group(1)}): queda en las capas",
                                   "Variables en tiempo de ejecución o RUN --mount=type=secret", line.strip()))
            m = re.search(r"\bnpm\s+(?:install|i)\b(?!\s+-g)(?!\s+--global)", line)
            if m and line.lstrip().upper().startswith("RUN"):
                out.append(finding(path, n, "H7", "baja", "npm install en el Dockerfile",
                                   "npm ci --omit=dev (con el lockfile copiado antes)", line.strip()))
            m = re.search(r"\b(?:curl|wget)\b[^|\n]*\|\s*(?:sudo\s+)?(?:ba|z)?sh\b", line)
            if m:
                out.append(finding(path, n, "H7", "media", "Se descarga y ejecuta un script (curl | sh)",
                                   "Paquete del sistema o binario con checksum verificado", m.group(0)))
        last_from = max((i for i, l in enumerate(lines) if re.match(r"\s*FROM\b", l, re.I)), default=-1)
        final = "\n".join(lines[last_from:]) if last_from >= 0 else text
        base = re.match(r"\s*FROM\s+(?:--platform=\S+\s+)?(\S+)", lines[last_from], re.I).group(1) if last_from >= 0 else ""
        if not re.search(r"^\s*USER\s+(?!root\b|0\b)\S", final, re.M | re.I) and "distroless" not in base \
                and not re.search(r":nonroot|chainguard", base):
            out.append(finding(path, 0, "H8", "media", "El contenedor se ejecuta como root",
                               "USER sin privilegios (node, un UID propio) en la etapa final"))
        d = os.path.dirname(path)
        if re.search(r"^\s*COPY\s+\.\s+\S", text, re.M | re.I) and \
                not any(os.path.dirname(p) == d and os.path.basename(p) == ".dockerignore" for p in texts):
            out.append(finding(path, 0, "H2", "media", "COPY . . sin .dockerignore (puede meter .env y .git en la imagen)",
                               ".dockerignore con .env*, .git, node_modules y los builds"))
    # H8: docker-compose con la base de datos publicada
    for path, text in texts.items():
        if not re.search(r"(?:^|[/\\])(?:docker-)?compose(?:\.[\w-]+)?\.ya?ml$", path):
            continue
        for n, line in enumerate(text.splitlines(), 1):
            m = re.search(r"""^\s*-\s*["']?(?:0\.0\.0\.0:)?(5432|3306|27017|6379|9200|5672|11211|1433):\d+""", line)
            if m and IGNORE_MARK not in line:
                out.append(finding(path, n, "H8", "media", f"Puerto de base de datos o servicio interno publicado ({m.group(1)})",
                                   "Solo en la red interna, o 127.0.0.1:puerto:puerto en local", line.strip()))
    # H14: Terraform
    for path, text in texts.items():
        if not path.endswith(".tf"):
            continue
        for n, line in enumerate(text.splitlines(), 1):
            if IGNORE_MARK in line:
                continue
            m = re.search(r"""acl\s*=\s*["']public-read(?:-write)?["']|block_public_acls\s*=\s*false|"""
                          r"""restrict_public_buckets\s*=\s*false""", line)
            if m:
                out.append(finding(path, n, "H14", "alta", "Bucket público", "Privado y URLs firmadas", m.group(0)))
            m = re.search(r"""cidr_blocks\s*=\s*\[\s*["']0\.0\.0\.0/0["']""", line)
            if m:
                block = "\n".join(text.splitlines()[max(0, n - 8):n + 2])
                if re.search(r"(?:from|to)_port\s*=\s*(22|3389|5432|3306|27017|6379|9200)\b", block):
                    out.append(finding(path, n, "H14", "alta", "SSH o base de datos abiertos a todo internet (0.0.0.0/0)",
                                       "Red privada, VPN o bastión; solo las IP necesarias", m.group(0)))
            m = re.search(r"""["']Action["']\s*[:=]\s*["']\*["']|actions\s*=\s*\[\s*["']\*["']""", line)
            if m:
                out.append(finding(path, n, "H14", "media", "Permisos IAM con Action \"*\"",
                                   "Solo las acciones necesarias sobre los recursos necesarios", m.group(0)))
    # H15: sin actualizaciones automáticas de dependencias
    has_updater = any(re.search(r"(?:^|/)\.github/dependabot\.ya?ml$|(?:^|/)renovate\.json5?$|(?:^|/)\.renovaterc", norm[p])
                      for p in texts)
    if has_project and ci and not has_updater:
        out.append(finding("(proyecto)", 0, "H15", "baja", "Sin Dependabot ni Renovate",
                           "Actualizaciones automáticas en PR pequeños y auditoría de dependencias en CI"))
    return out


REQ_SRC = r"(?:req\.(?:body|query|params)|request\.(?:args|form|json|GET|POST|query_params)|body|searchParams\.get\(|formData\.get\(|params|input|data)"
PAY_EVENTS = re.compile(r"checkout\.session\.completed|payment_intent\.succeeded|invoice\.paid|invoice\.payment_succeeded|"
                        r"charge\.succeeded|customer\.subscription\.(?:created|updated|deleted)|order\.paid|PAYMENT\.CAPTURE\.COMPLETED")
INTEG_RULES = [
    ("K1", "media", "Firma comparada con === (no es de tiempo constante)",
     "crypto.timingSafeEqual / hmac.compare_digest",
     re.compile(r"\b\w*(?:signature|firma|digest|hmac)\w*\s*(?:===|!==|==|!=)\s*[\w\"'`]|"
                r"(?:===|!==|==|!=)\s*\w*(?:signature|firma)\w*\b(?!\s*\()", re.I)),
    ("K3", "alta", "Importe o precio tomado de la petición",
     "El servidor fija el precio (price_id guardado en el servidor); el cliente solo dice qué y cuántos",
     re.compile(r"\b(?:unit_amount|amount|price|precio|importe)\s*[:=]\s*(?:Number\(|parseInt\(|parseFloat\(|int\(|float\()?\s*"
                r"(?:req\.(?:body|query)|request\.(?:json|form|args)|body|input)\.?\[?[\"']?\w*(?:amount|price|precio|importe|total)",
                re.I)),
    ("K5", "media", "Redirección abierta: el destino sale de la petición",
     "Solo rutas internas (empieza por / y no por //) o una lista permitida",
     re.compile(r"(?:res\.redirect|redirect|NextResponse\.redirect|RedirectResponse|window\.location(?:\.href)?\s*=|location\.assign)\s*\(?\s*"
                r"(?:new URL\(\s*)?(?:req\.query|request\.args(?:\.get)?|request\.query_params|searchParams\.get|params|query)"
                r"[.\[(]\s*[\"']?(?:next|redirect\w*|return\w*|url|callback\w*|continue|dest\w*|goto|to)\b", re.I)),
    ("K6", "alta", "Token decodificado sin verificar la firma",
     "Verifica firma (JWKS), aud, iss y exp; usa la librería del proveedor",
     re.compile(r"verify_signature[\"']?\s*:\s*False|verify\s*=\s*False\s*\)|algorithms\s*=\s*\[\s*[\"']none[\"']|"
                r"\bjwt\.decode\(\s*(?:\w*(?:id_?token|idToken|token|credential)\w*)\s*(?:,\s*\{\s*complete|\))", re.I)),
    ("K6", "media", "Unión de cuentas por email peligrosa activada",
     "Une cuentas solo con email verificado y confirmación del usuario",
     re.compile(r"allowDangerousEmailAccountLinking\s*:\s*true")),
    ("K9", "media", "El destinatario del email sale de la petición",
     "El destinatario lo decide el servidor; límite de envíos por usuario e IP",
     re.compile(r"\bto\s*:\s*(?:req\.body|body|data|input|formData\.get\()\.?\w*|"
                r"\b(?:to_emails?|recipients?)\s*=\s*\[?\s*request\.(?:json|form)", re.I)),
    ("K9", "media", "Datos de la petición sin escapar en el HTML del email",
     "Plantilla que escape los datos (React Email, MJML, el motor de plantillas)",
     re.compile(r"\bhtml\s*:\s*`[^`]*\$\{\s*(?:req\.body|body|data|input|formData)\b")),
    ("K8", "baja", "Email enviado por el SMTP de Gmail",
     "Proveedor transaccional con SPF, DKIM y DMARC en tu dominio",
     re.compile(r"smtp\.gmail\.com|service\s*:\s*[\"']gmail[\"']", re.I)),
    ("K11", "alta", "Se descarga una URL que manda el usuario (SSRF)",
     "Lista permitida, bloquear IP privadas y de metadatos, solo https, timeout y tamaño máximo",
     re.compile(r"\b(?:fetch|axios(?:\.(?:get|post|request))?|got|ky|needle|superagent\.get|requests\.(?:get|post|head)|"
                r"httpx\.(?:get|post)|urllib\.request\.urlopen|urlopen)\s*\(\s*(?:req\.(?:body|query|params)|"
                r"request\.(?:args|json|form|GET|POST|query_params)|body|searchParams\.get\(|input)[.\[(]?\s*[\"']?\w*", re.I)),
    ("K16", "media", "Nombre de archivo del usuario como ruta de almacenamiento",
     "El servidor decide la ruta (identificador aleatorio) y limita tamaño y tipo",
     re.compile(r"\bKey\s*:\s*(?:`[^`]*)?\$?\{?\s*(?:file\.(?:originalname|name)|req\.body\.\w*(?:name|filename|key|path))|"
                r"\bKey\s*:\s*(?:file\.(?:originalname|name)|req\.body\.\w*(?:name|filename|key|path))", re.I)),
]


def integ_checks(texts: dict[str, str]) -> list[dict]:
    """Integraciones de terceros (K*)."""
    out = []
    code = {p: t for p, t in texts.items()
            if os.path.splitext(p)[1].lower() in (JS_EXTS | {".py", ".mts", ".cts", ".rb", ".php", ".go"})
            and not TEST_FILE.search(p.replace("\\", "/"))}
    for path, text in code.items():
        lines = text.splitlines()
        for n, line in enumerate(lines, 1):
            if IGNORE_MARK in line:
                continue
            for rid, sev, msg, fix, pat in INTEG_RULES:
                m = pat.search(line)
                if m:
                    out.append(finding(path, n, rid, sev, msg, fix, m.group(0).strip()[:90]))
        # K1: webhook de pagos sin verificar la firma
        m = PAY_EVENTS.search(text)
        if m and not re.search(r"constructEvent|construct_event|constructEventAsync|webhooks\.(?:verify|unwrap)|"
                               r"verifyWebhook|Webhook\(\s*\w+\s*\)\.verify|wh\.verify|verify_?signature|"
                               r"verifyWebhookSignature|validateWebhook|timingSafeEqual|compare_digest|"
                               r"createHmac|hmac\.new|svix", text, re.I):
            out.append(finding(path, line_of(text, m.start()), "K1", "alta",
                               "Webhook de pagos que no verifica la firma",
                               "stripe.webhooks.constructEvent(rawBody, firma, secreto) (o el SDK del proveedor); sin firma, 400",
                               m.group(0)))
        # K4: cobros sin clave de idempotencia
        for m in re.finditer(r"\bstripe\.(?:paymentIntents|charges|refunds|transfers|payouts|subscriptions)\.create\(|"
                             r"\bstripe\.(?:PaymentIntent|Charge|Refund|Transfer|Payout|Subscription)\.create\(", text):
            window = text[m.start():m.start() + 900]
            if not re.search(r"idempotency_?[kK]ey", window):
                out.append(finding(path, line_of(text, m.start()), "K4", "media",
                                   "Operación que mueve dinero sin clave de idempotencia",
                                   "Pasa idempotencyKey (idempotency_key) estable por operación", m.group(0)))
        # K5: URL de autorización OAuth sin state ni PKCE
        for m in re.finditer(r"[\"'`][^\"'`\n]*response_type=code[^\"'`\n]*", text):
            ctx = text[max(0, m.start() - 400):m.end() + 600]
            if "state" not in ctx:
                out.append(finding(path, line_of(text, m.start()), "K5", "media",
                                   "URL de autorización OAuth sin state",
                                   "Librería con state ligado a la sesión y PKCE", m.group(0)[:80]))
            elif "code_challenge" not in ctx:
                out.append(finding(path, line_of(text, m.start()), "K5", "baja",
                                   "Flujo OAuth sin PKCE",
                                   "code_challenge (S256) y code_verifier en la sesión", m.group(0)[:80]))
        # K13: cliente de Stripe sin versión de API
        for m in re.finditer(r"new\s+Stripe\(\s*[^,()]+(?:\([^)]*\))?\s*\)", text):
            out.append(finding(path, line_of(text, m.start()), "K13", "baja",
                               "Cliente de Stripe sin apiVersion fijada",
                               "new Stripe(clave, { apiVersion: \"…\" }) y actualizarla a propósito", m.group(0)))
    return out


ROUTE_DEF = r"""(?:\b(?:app|router|server|fastify|api|r)\.(get|post|put|patch|delete|all)\(\s*["'`]|@(?:app|router|bp|api)\.(get|post|put|patch|delete|route)\(\s*["']|@(Get|Post|Put|Patch|Delete)\(\s*["'])"""
API_RULES = [
    ("J1", "baja", "Verbo en la ruta de la API",
     "Recursos en plural con métodos HTTP (GET /usuarios, DELETE /usuarios/{id})",
     re.compile(ROUTE_DEF + r"""[^"'`]*/(?:get|create|update|delete|remove|add|fetch|list|edit|save)(?:[A-Z_-]\w*)?(?:["'`/?])""")),
    ("J1", "media", "GET que borra o modifica (lo ejecutan precargadores y rastreadores)",
     "DELETE / POST / PATCH; GET nunca cambia nada",
     re.compile(r"""(?:\b(?:app|router|server|api|r)\.get\(\s*|@(?:app|router|bp|api)\.get\(\s*|@Get\(\s*)["'`][^"'`]*"""
                r"""(?:delete|remove|borrar|eliminar|destroy|update|actualizar|logout|unsubscribe|cancel)""", re.I)),
    ("J3", "media", "Serializador con todos los campos (fields = \"__all__\")",
     "Campos elegidos a propósito; distintos según quién pide",
     re.compile(r"""fields\s*=\s*["']__all__["']""")),
    ("J3", "baja", "Se devuelve el resultado de la base de datos sin elegir campos",
     "select / DTO / response_model con los campos que se pueden ver",
     re.compile(r"""\b(?:res\.(?:json|send)|Response\.json|NextResponse\.json|return\s+Response\.json)\(\s*(?:await\s+)?"""
                r"""(?:prisma|db|this\.prisma)\.\w+\.find(?:Many|Unique|First)\w*\(\s*(?:\)|\{\s*where\s*:[^}]*\}\s*\))""")),
    ("J4", "alta", "Asignación masiva: el cuerpo de la petición va directo a la base de datos",
     "Esquema de entrada con los campos permitidos; rol, saldo y dueño los decide el servidor",
     re.compile(r"""\b(?:create|update|updateOne|updateMany|findByIdAndUpdate|findOneAndUpdate|insert|insertOne|upsert|build|"""
                r"""forceFill|fill|update_attributes|assign_attributes)\(\s*(?:\{\s*(?:data|values)\s*:\s*)?(?:req\.body|request\.(?:json|data|form)|"""
                r"""\$request->all\(\)|params)\s*[,)}]|data\s*:\s*(?:\{\s*\.\.\.)?req\.body\b|"""
                r"""Object\.assign\(\s*\w+\s*,\s*req\.body\s*\)|\b[A-Z]\w*\(\s*\*\*\s*(?:request\.(?:json|data|form|get_json\(\))|data|payload|body)\s*\)|"""
                r"""params\.permit!|\$guarded\s*=\s*\[\s*\]|\$request->all\(\)\s*\)""")),
    ("J6", "media", "Límite de la petición sin tope del servidor",
     "Math.min(limit, 100) (o el máximo que toque) y paginación por cursor",
     re.compile(r"""\b(?:limit|take|per_page|page_size|pageSize|size)\s*[:=]\s*(?:Number|parseInt|int)\(\s*(?:req\.query|request\.args(?:\.get\()?|searchParams\.get\()"""
                r"""|\b(?:limit|take)\s*[:=]\s*req\.query\.\w+|\.limit\(\s*(?:Number|parseInt|int)?\(?\s*(?:req\.query|request\.args)""")),
    ("J6", "media", "Orden o campo de la consulta tomado de la petición",
     "Lista permitida de campos de orden y filtro",
     re.compile(r"""orderBy\s*:\s*\{\s*\[\s*(?:req\.query|query|searchParams)|\.sort\(\s*req\.query\.|order_by\(\s*request\.args|"""
                r"""ORDER BY\s*["'`]?\s*\+\s*req\.|ORDER BY \$\{\s*req\.""", re.I)),
    ("J7", "baja", "Tamaño máximo de cuerpo muy alto",
     "Límite ajustado a lo que necesita cada ruta (las subidas, aparte y directas al almacenamiento)",
     re.compile(r"""limit\s*:\s*["'](?:(?:1[1-9]|[2-9]\d|[1-9]\d{2,})mb|\d+gb)["']""", re.I)),
    ("J10", "alta", "El usuario de la consulta sale de la petición, no de la sesión",
     "Usa el usuario de la sesión (session.userId) y filtra por dueño",
     re.compile(r"""\b(?:user_?[iI]d|owner_?[iI]d|account_?[iI]d|usuario_?[iI]d)\s*[:=]\s*(?:Number\(|parseInt\(|int\()?\s*"""
                r"""(?:req\.(?:query|body|params)|request\.(?:args|json|form)(?:\.get\()?|searchParams\.get\()\s*\.?\[?["']?(?:user_?[iI]d|owner_?[iI]d|account_?[iI]d|usuario_?[iI]d|id)""")),
    ("J12", "media", "Credencial en la URL (acaba en logs, historial y Referer)",
     "Authorization: Bearer … en la cabecera",
     re.compile(r"""[?&](?:api_?key|apikey|access_token|auth_token|token|secret|password)=(?:\$\{|["'`]\s*\+|\{|%s)""", re.I)),
    ("J13", "media", "GraphQL introspection activada",
     "Desactívala en producción (o tras autenticación)",
     re.compile(r"""introspection\s*:\s*true""")),
    ("J13", "baja", "Ruta de depuración o de pruebas",
     "Elimínala o limítala a desarrollo",
     re.compile(ROUTE_DEF.replace("(get|post|put|patch|delete|all)", "(?:get|post|put|patch|delete|all|use)").replace("(get|post|put|patch|delete|route)", "(?:get|post|put|patch|delete|route)").replace("(Get|Post|Put|Patch|Delete)", "(?:Get|Post|Put|Patch|Delete)")
                + r"""/(?:api/)?(?:debug|_debug|test|tests|phpinfo|dev|seed|reset-db|resetdb)\b""")),
]


def api_checks(texts: dict[str, str]) -> list[dict]:
    """Diseño de APIs (J*)."""
    out = []
    code = {p: t for p, t in texts.items()
            if os.path.splitext(p)[1].lower() in (JS_EXTS | {".py", ".mts", ".cts", ".rb", ".php", ".go"})
            and not TEST_FILE.search(p.replace("\\", "/"))}
    for path, text in code.items():
        for n, line in enumerate(text.splitlines(), 1):
            if IGNORE_MARK in line:
                continue
            for rid, sev, msg, fix, pat in API_RULES:
                m = pat.search(line)
                if m:
                    out.append(finding(path, n, rid, sev, msg, fix, m.group(0).strip()[:90]))
        # J11: Server Actions que escriben sin comprobar la sesión
        if re.match(r"""\s*(?://[^\n]*\n\s*)*["']use server["']""", text) or re.search(r"""^\s*["']use server["']\s*;?\s*$""", text, re.M):
            for m in re.finditer(r"export\s+(?:default\s+)?async\s+function\s+(\w+)\s*\([^)]*\)[^{]*\{", text):
                start = m.end()
                depth, i = 1, start
                while i < len(text) and depth:
                    depth += {"{": 1, "}": -1}.get(text[i], 0)
                    i += 1
                body = text[start:i]
                if re.search(r"\.(?:create|update|upsert|delete|deleteMany|updateMany|insert|createMany)\(|"
                             r"\bdb\.(?:insert|update|delete)\(|\bsql`\s*(?:INSERT|UPDATE|DELETE)", body, re.I) and \
                        not re.search(r"\b(?:auth|getServerSession|currentUser|getUser|getSession|requireUser|requireAuth|"
                                      r"getCurrentUser|validateRequest|getKindeServerSession|verifySession|session)\b", body):
                    out.append(finding(path, line_of(text, m.start()), "J11", "alta",
                                       f"Server Action que escribe sin comprobar la sesión: {m.group(1)}",
                                       "Comprueba sesión y permiso y valida los argumentos (es un endpoint público)",
                                       m.group(0)[:80]))
    # J7: sin límite de peticiones / GraphQL sin límites
    joined = "\n".join(code.values())
    if BACKEND_FW.search(joined) and not re.search(
            r"rate.?limit|ratelimit|rate-limiter|RateLimiter|slowapi|throttl|express-slow-down|@upstash/ratelimit|"
            r"limiter\.limit|django_ratelimit|rack-attack|Throttle", joined, re.I):
        out.append(finding("(proyecto)", 0, "J7", "baja", "Backend sin límite de peticiones",
                           "Límite por usuario, IP y endpoint (más estricto en login y registro), con 429 y Retry-After"))
    if re.search(r"\b(?:ApolloServer|createYoga|graphqlHTTP|mercurius|GraphQLModule|strawberry\.Schema|graphene\.Schema)\b", joined) \
            and not re.search(r"depthLimit|depth_limit|graphql-depth-limit|graphql-armor|costAnalysis|"
                              r"query-complexity|createComplexityLimitRule|QueryDepthLimiter|MaxDepth|maxDepth", joined):
        out.append(finding("(proyecto)", 0, "J7", "media", "GraphQL sin límite de profundidad ni de complejidad",
                           "graphql-armor / depthLimit y análisis de coste; persisted queries"))
    return out


I18N_LIB = re.compile(r"""["'](?:i18next|react-i18next|next-i18next|react-intl|next-intl|vue-i18n|@lingui/[\w-]+|svelte-i18n|"""
                      r"""@inlang/paraglide[\w/-]*|@formatjs/[\w-]+|rosetta|typesafe-i18n|@nuxtjs/i18n|i18n-js|"""
                      r"""ngx-translate[\w/-]*|@angular/localize)["']|\bfrom\s+(?:django\.utils\.translation|flask_babel|babel)\b|"""
                      r"""\bgettext\(""")
I18N_RULES = [
    ("U2", "media", "Frase construida concatenando una traducción",
     "Una frase completa por clave con variables: t(\"clave\", { nombre })",
     re.compile(r"""\b(?:t|i18n\.t|\$t|_|gettext|intl\.formatMessage)\(\s*["'][\w.:-]+["'][^)]*\)\s*\+\s*(?!\s*["']\s*["'])|"""
                r"""["'`][^"'`\n]{2,}["'`]\s*\+\s*(?:t|i18n\.t|\$t|gettext)\(\s*["']""")),
    ("U3", "media", "Plural hecho a mano (=== 1 ? … : …)",
     "ICU MessageFormat ({n, plural, one {…} other {…}}) o Intl.PluralRules",
     re.compile(r"""(?:===?|!==?)\s*1\s*\?\s*["'`][^"'`\n]*["'`]\s*:\s*["'`][^"'`\n]*["'`]|"""
                r"""\+\s*\(\s*\w+(?:\.\w+)*\s*(?:===?|!==?|>)\s*1\s*\?\s*["'`]s?["'`]\s*:\s*["'`]s?["'`]\s*\)""")),
    ("U6", "media", "Símbolo de moneda concatenado a mano",
     "Intl.NumberFormat(locale, { style: \"currency\", currency })",
     re.compile(r"""["'`]\s*[$€£¥]\s*["'`]\s*\+\s*\w|\+\s*["'`]\s*(?:€|EUR|USD|£)\s*["'`]|"""
                r"""["'`][$€£]\$\{|\$\{[^}]*toFixed\(\d\)\}\s*(?:€|EUR)|toFixed\(2\)\s*\+\s*["'`]\s*[€$£]""")),
    ("U6", "baja", "toLocaleString/DateString sin idioma (cambia entre servidor y navegador)",
     "Pasa el idioma (y la zona horaria) explícitos, o usa Intl.*Format",
     re.compile(r"""\.toLocale(?:Date|Time)?String\(\s*\)""")),
    ("U7", "baja", "Fecha formateada a mano (getMonth() + 1)",  # anti-slop: ignore
     "Intl.DateTimeFormat(locale, { dateStyle, timeZone })",
     re.compile(r"""getMonth\(\)\s*\+\s*1""")),  # anti-slop: ignore
    ("U8", "media", "Nombre validado solo con letras sin acentos ([A-Za-z])",
     "No restrinjas los caracteres de los nombres (José, Øystein, 李)",
     re.compile(r"""(?i:name|nombre|apellido|first|last)\w*["']?\s*[:=,(][^\n]*(?:/\^?\[(?:a-zA-Z|A-Za-z)[\s\\s ']*\]|"""
                r"""pattern\s*=\s*["']\^?\[(?:a-zA-Z|A-Za-z))|pattern\s*=\s*["']\^?\[(?:a-zA-Z|A-Za-z)[ \\s]*\]\+?\$?["'][^>]*(?i:name|nombre)""")),
    ("U9", "baja", "Ordenación de texto con < o > (no respeta el idioma)",
     "a.localeCompare(b, locale) o Intl.Collator",
     re.compile(r"""\.sort\(\s*\(\s*(\w+)\s*,\s*(\w+)\s*\)\s*=>\s*\(?\s*\1\.\w*(?:name|nombre|title|titulo|label)\w*\s*[<>]""", re.I)),
    ("U10", "media", "Juego de caracteres utf8 de MySQL (no admite emojis)",
     "utf8mb4 con su collation (utf8mb4_0900_ai_ci o utf8mb4_unicode_ci)",
     re.compile(r"""(?i:(?:CHARSET|CHARACTER SET)\s*=?\s*["']?utf8|charset\s*[:=]\s*["']utf8)(?!mb4)(?![\w-])""")),
    ("U10", "baja", "Texto recortado con slice/substring (parte emojis y letras compuestas)",
     "Intl.Segmenter para recortar por grafemas, o text-overflow: ellipsis",
     re.compile(r"""\.(?:slice|substring|substr)\(\s*0\s*,\s*\d+\s*\)\s*\+\s*["'`](?:\.\.\.|…)""")),
    ("U13", "baja", "Banderas para elegir idioma",
     "El nombre de cada idioma en su idioma («Español», «Deutsch»); banderas solo para países",
     re.compile(r"""(?i:lang|locale|idioma|language)[^\n]*[\U0001F1E6-\U0001F1FF]{2}|[\U0001F1E6-\U0001F1FF]{2}[^\n]*(?i:lang|locale|idioma|language)""")),
]
RTL_LANGS = re.compile(r"""<html\b[^>]*\blang\s*=\s*["']?(ar|he|fa|ur|yi|ps|sd|ckb|dv)\b""", re.I)


def i18n_checks(texts: dict[str, str]) -> list[dict]:
    """Internacionalización (U*)."""
    out = []
    code = {p: t for p, t in texts.items()
            if os.path.splitext(p)[1].lower() in (JS_EXTS | {".py", ".mts", ".cts", ".rb", ".php", ".go", ".sql",
                                                             ".html", ".htm", ".vue", ".svelte", ".astro"})
            and not TEST_FILE.search(p.replace("\\", "/"))}
    for path, text in code.items():
        for n, line in enumerate(text.splitlines(), 1):
            if IGNORE_MARK in line:
                continue
            for rid, sev, msg, fix, pat in I18N_RULES:
                m = pat.search(line)
                if m:
                    out.append(finding(path, n, rid, sev, msg, fix, m.group(0).strip()[:90]))
        m = RTL_LANGS.search(text)
        if m and not re.search(r"""\bdir\s*=\s*["']?(?:rtl|auto)|\bdir\s*=\s*\{""", m.group(0) + text[m.end():m.end() + 200], re.I):
            out.append(finding(path, line_of(text, m.start()), "U11", "media",
                               f"Página en un idioma de derecha a izquierda ({m.group(1)}) sin dir=\"rtl\"",
                               "dir=\"rtl\" en <html> y propiedades CSS lógicas", m.group(0)))
    # U1: textos literales en JSX en un proyecto que ya traduce
    joined = "\n".join(code.values())
    if I18N_LIB.search(joined):
        for path, text in code.items():
            if os.path.splitext(path)[1].lower() not in {".jsx", ".tsx", ".vue", ".svelte", ".astro"}:
                continue
            hits = [(n, m.group(1)) for n, line in enumerate(text.splitlines(), 1) if IGNORE_MARK not in line
                    for m in [re.search(r""">\s*([A-ZÁÉÍÓÚÑ¿¡][\wáéíóúñü¿¡?!.,' -]{3,}[\w?!.])\s*</""", line)] if m
                    and len(m.group(1).split()) >= 2]
            hits += [(n, m.group(0)) for n, line in enumerate(text.splitlines(), 1) if IGNORE_MARK not in line
                     for m in [re.search(r"""\b(?:placeholder|title|aria-label|alt|label)\s*=\s*["'][A-ZÁÉÍÓÚÑ¿¡][^"'{}]{3,}["']""", line)] if m]
            if hits:
                n, txt = hits[0]
                out.append(finding(path, n, "U1", "baja",
                                   f"{len(hits)} texto(s) sin traducir en un proyecto que usa i18n",
                                   "Mueve los textos a los archivos de traducción (t(\"clave\"))", txt[:60]))
    return out


HIDDEN_CHARS = re.compile("[​-‏‪-‮⁠-⁤⁦-⁩﻿\U000e0000-\U000e007f]")
AGENT_CLI_FLAGS = re.compile(r"--dangerously-skip-permissions|--dangerously-bypass-approvals-and-sandbox|"  # anti-slop: ignore
                             r"--permission-mode[= ]bypassPermissions|(?<![\w-])--yolo\b")  # anti-slop: ignore
AGENT_IN_CI = re.compile(r"anthropics/claude-code-(?:base-)?action|openai/codex-action|run-gemini-cli|"
                         r"\bclaude\s+-p\b|\bcodex\s+exec\b|\bgemini\s+-p\b|\baider\b|cursor-agent")


def agents_checks(texts: dict[str, str]) -> list[dict]:
    """Trabajar con agentes de IA (A*)."""
    out = []
    if not texts:
        return out
    norm = {p: p.replace("\\", "/") for p in texts}
    names = {os.path.basename(p) for p in texts}
    has_project = bool(names & {"package.json", "pyproject.toml", "requirements.txt", "go.mod", "Gemfile",
                                "composer.json", "Cargo.toml", "pom.xml", "build.gradle"})
    instr = {p: t for p, t in texts.items()
             if os.path.basename(p) in AGENT_INSTR or norm[p].endswith(".mdc")}
    # A5: sin instrucciones, demasiado largas o repartidas
    if has_project and not instr:
        out.append(finding("(proyecto)", 0, "A5", "baja", "Sin instrucciones para agentes (AGENTS.md / CLAUDE.md)",
                           "AGENTS.md corto: cómo ejecutar tests, tipos y linter, convenciones y lo que no debe hacer"))
    for p, t in instr.items():
        n = len(t.splitlines())
        if n > 500:
            out.append(finding(p, 0, "A5", "baja", f"Instrucciones para el agente de {n} líneas",
                               "Corto y concreto; lo detallado, en archivos enlazados que se leen cuando hacen falta"))
    by_dir: dict[str, list[str]] = {}
    for p in instr:
        if os.path.basename(p) in ("CLAUDE.md", "AGENTS.md", "GEMINI.md", ".cursorrules", ".windsurfrules"):
            by_dir.setdefault(os.path.dirname(p), []).append(p)
    for d, ps in by_dir.items():
        if len(ps) > 1:
            linked = any(any(os.path.basename(o) in texts[p] for o in ps if o != p) for p in ps)
            if not linked:
                out.append(finding(ps[0], 0, "A5", "baja",
                                   "Varios archivos de instrucciones que no se enlazan: " + ", ".join(sorted(os.path.basename(x) for x in ps)),
                                   "Una sola fuente (AGENTS.md) y los demás apuntando a ella (@AGENTS.md o un enlace)"))
    # A6: caracteres invisibles en lo que lee el agente
    for p, t in texts.items():
        if not is_agent_file(p):
            continue
        for m in HIDDEN_CHARS.finditer(t):
            if m.start() == 0 and m.group(0) == "﻿":
                continue
            out.append(finding(p, line_of(t, m.start()), "A6", "alta",
                               f"Carácter Unicode invisible (U+{ord(m.group(0)):04X}) en un archivo que lee el agente",
                               "Revísalo en un editor que muestre invisibles; puede esconder instrucciones"))
            break
    # A9/A10: configuración de permisos
    settings = {p: t for p, t in texts.items()
                if re.search(r"(?:^|/)\.(?:claude|vscode|cursor|gemini)/settings(?:\.local)?\.json$", norm[p])}
    env_present = any(re.fullmatch(r"\.env(?:\.\w+)?", os.path.basename(p)) and not p.endswith((".example", ".sample", ".template"))
                      for p in texts)
    for p, t in settings.items():
        for pat, sev, msg in (
                (r"\"defaultMode\"\s*:\s*\"bypassPermissions\"", "alta", "Modo sin confirmaciones por defecto (bypassPermissions)"),
                (r"\"Bash\(\*\)\"|\"Bash\"\s*[,\]]", "alta", "El agente puede ejecutar cualquier comando (Bash(*))"),
                (r"\"chat\.tools\.(?:global\.)?autoApprove\"\s*:\s*true", "alta", "Aprobación automática de herramientas"),
                (r"\"skipDangerousModePermissionPrompt\"\s*:\s*true", "media", "Se omite el aviso del modo peligroso")):
            m = re.search(pat, t)
            if m:
                out.append(finding(p, line_of(t, m.start()), "A9", sev, msg,
                                   "Lista permitida concreta, lista prohibida para lo destructivo; sin confirmaciones solo en un contenedor",
                                   m.group(0)))
        if "/.claude/" in "/" + norm[p] and env_present and not re.search(r"\.env", t):
            out.append(finding(p, 0, "A10", "baja", "El agente puede leer los archivos .env",
                               "permissions.deny: [\"Read(.env*)\", \"Read(**/.env*)\"] y las carpetas de credenciales"))
    # A4: saltarse los permisos en scripts y CI
    for p, t in texts.items():
        if p.lower().endswith((".md", ".mdc")) or os.path.basename(p).lower() in DOC_FILES:
            continue
        for n, line in enumerate(t.splitlines(), 1):
            m = AGENT_CLI_FLAGS.search(line)
            if m and IGNORE_MARK not in line:
                out.append(finding(p, n, "A4", "media", "El agente se ejecuta sin confirmaciones",
                                   "Solo en un entorno desechable, sin credenciales reales; si no, lista permitida concreta",
                                   m.group(0)))
    # A11: servidores MCP
    for p, t in texts.items():
        if os.path.basename(p) not in (".mcp.json", "mcp.json", "claude_desktop_config.json"):
            continue
        for m in re.finditer(r"\"(?:-y|--yes)\"\s*,\s*\"(@?[\w.-]+(?:/[\w.-]+)?)(@[\w.^~-]+)?\"", t):
            if not m.group(2) or m.group(2) == "@latest":
                out.append(finding(p, line_of(t, m.start()), "A11", "media", f"Servidor MCP sin versión fija: {m.group(1)}",
                                   "Fija la versión (paquete@1.2.3) y usa servidores de fuentes conocidas", m.group(0)))
        for m in re.finditer(r"\"(\w*(?:TOKEN|KEY|SECRET|PASSWORD|PAT)\w*)\"\s*:\s*\"(?!\$\{|\$\w|<|your|tu_|xxx)([^\"]{12,})\"", t):
            out.append(finding(p, line_of(t, m.start()), "A11", "alta", f"Token escrito en la configuración MCP ({m.group(1)})",
                               "Desde variables de entorno (${VAR}) y con el mínimo alcance", m.group(1)))
    # A17: agentes en CI que cualquiera puede activar o que fusionan solos
    for p, t in texts.items():
        if "/.github/workflows/" not in "/" + norm[p] or not AGENT_IN_CI.search(t):
            continue
        m = re.search(r"allowed_non_write_users\s*:\s*[\"']?\*", t)
        if m:
            out.append(finding(p, line_of(t, m.start()), "A17", "alta", "Agente de IA en CI que cualquiera puede activar",
                               "Solo colaboradores con permiso de escritura", m.group(0)))
        elif re.search(r"\b(?:issue_comment|issues|pull_request_target|discussion_comment)\b", t) and \
                not re.search(r"author_association|anthropics/claude-code|openai/codex-action|run-gemini-cli", t):
            out.append(finding(p, 0, "A17", "media", "Agente de IA en CI activado por comentarios o issues sin comprobar el autor",
                               "Comprueba github.event.comment.author_association (OWNER/MEMBER/COLLABORATOR)"))
        m = re.search(r"gh\s+pr\s+merge\b[^\n]*--(?:auto|admin)\b|\bgh\s+pr\s+merge\b", t)
        if m:
            out.append(finding(p, line_of(t, m.start()), "A17", "media", "Un workflow con agente de IA fusiona PRs",
                               "El agente abre PR; una persona aprueba (protección de rama)", m.group(0)))
    return out


HISTORIC = r"(?:invoice|factura|payment|pago|order|pedido|transaction|transaccion|ledger|audit|receipt|recibo|charge|cobro)"
DB_CODE_RULES = [
    ("P26", "alta", "El ORM cambia el esquema al arrancar (synchronize / sync alter/force)",
     "Migraciones versionadas aplicadas en el despliegue; synchronize solo en local",
     re.compile(r"\bsynchronize\s*:\s*true\b|\.sync\(\s*\{\s*(?:force|alter)\s*:\s*true")),
    ("P26", "alta", "Migración que acepta perder datos",
     "prisma migrate con una migración revisada; nunca --accept-data-loss contra datos reales",  # anti-slop: ignore
     re.compile(r"--accept-data-loss|--force-reset")),  # anti-slop: ignore
    ("P27", "media", "Stock, saldo o contador calculado en la aplicación (condición de carrera)",
     "Operación atómica: UPDATE … SET stock = stock - 1 WHERE stock >= 1, { decrement: 1 }, F('stock') - 1",
     re.compile(r"\b(stock|saldo|balance|inventory|inventario|quantity|cantidad|credits|creditos|plazas|seats|available)\s*:\s*"
                r"\w+(?:\.\w+)*\.\1\s*[-+]\s*\w|\.(?:stock|saldo|balance|inventory|inventario|credits|creditos|plazas|seats)\s*[-+]=\s*\w", re.I)),
    ("P32", "media", "La app se conecta como superusuario de la base de datos",
     "Rol de la app con privilegios mínimos; otro para migraciones",
     re.compile(r"\b(?:postgres(?:ql)?|mysql|mariadb|mssql|sqlserver)(?:\+\w+)?://(?:postgres|root|sa|admin)(?::|@)", re.I)),
]


def db_checks(texts: dict[str, str]) -> list[dict]:
    """Bases de datos y modelado (P18–P33)."""
    out = []
    for path, text in texts.items():
        name = os.path.basename(path)
        ext = os.path.splitext(path)[1].lower()
        norm = path.replace("\\", "/")
        is_seed = bool(re.search(r"(?:^|/)(?:seeds?|seeders?|fixtures)(?:/|\.)|seed\.\w+$", norm, re.I))
        if ext in (JS_EXTS | {".py", ".mts", ".cts", ".rb", ".php", ".go", ".yml", ".yaml", ".toml", ".env", ".sh"}) \
                or name in ("package.json", "Dockerfile", "docker-compose.yml"):
            if not TEST_FILE.search(norm):
                for n, line in enumerate(text.splitlines(), 1):
                    if IGNORE_MARK in line:
                        continue
                    for rid, sev, msg, fix, pat in DB_CODE_RULES:
                        m = pat.search(line)
                        if m:
                            out.append(finding(path, n, rid, sev, msg, fix, m.group(0)[:90]))
                    if name == "package.json":
                        m = re.search(r"\"(?:start|build|deploy|postinstall|prestart|release|vercel-build|migrate[\w:-]*)\"\s*:\s*\"[^\"]*(prisma\s+db\s+push)", line)
                    else:
                        m = re.search(r"prisma\s+db\s+push", line)
                    if m and (name == "package.json" or "/.github/workflows/" in "/" + norm
                              or name in ("Dockerfile", "Procfile") or ext == ".sh"):
                        out.append(finding(path, n, "P26", "media", "prisma db push en un script de despliegue o CI",
                                           "prisma migrate deploy con migraciones versionadas", m.group(0)))
                    if is_seed:
                        m = re.search(r"""(?i)\bpass(?:word|wd)?\w*\s*[:=]\s*(?:await\s+)?(?:\w+\.hash\w*\(\s*)?["'](?:admin|password|123456\w*|admin123|changeme|secret|qwerty|test1234|demo)\w*["']""", line)
                        if m:
                            out.append(finding(path, n, "P30", "alta", "Contraseña fija en los datos iniciales (seed)",
                                               "Seeds solo en desarrollo; el administrador inicial con contraseña generada o invitación",
                                               m.group(0)[:60]))
        # SQL
        if ext == ".sql":
            for m in re.finditer(r"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?[`\"\[]?(\w+)[`\"\]]?\s*\((.*?)\)\s*(?:;|ENGINE|WITH|$)",
                                 text, re.I | re.S):
                table, body = m.group(1), m.group(2)
                ln = line_of(text, m.start())
                if table.lower() in ("user", "order", "group", "select", "table", "check", "key"):
                    out.append(finding(path, ln, "P22", "baja", f"Tabla con nombre reservado: {table}",
                                       "Nombres en plural (users, orders) o que no sean palabras reservadas", table))
                fk_cols = re.findall(r"^\s*[`\"]?(\w+_id)[`\"]?\s+\w+", body, re.M | re.I)
                for col in fk_cols:
                    if not re.search(r"\b" + col + r"\b[^,\n]*\bREFERENCES\b|FOREIGN\s+KEY\s*\(\s*[`\"]?" + col, body, re.I) \
                            and not re.search(r"ALTER\s+TABLE\s+[`\"]?" + table + r"[`\"]?[^;]*FOREIGN\s+KEY\s*\(\s*[`\"]?" + col, text, re.I):
                        out.append(finding(path, ln, "P18", "media", f"{table}.{col} sin clave foránea",
                                           "FOREIGN KEY … REFERENCES (con ON DELETE decidido)", col))
                em = re.search(r"^\s*[`\"]?(e?mail|correo)[`\"]?\s+[^,\n]*", body, re.M | re.I)
                if em and "UNIQUE" not in em.group(0).upper() and not re.search(
                        r"UNIQUE\s*(?:KEY|INDEX)?\s*\w*\s*\(\s*[`\"]?(?:lower\()?" + em.group(1), text, re.I):
                    out.append(finding(path, ln, "P18", "media", f"{table}.{em.group(1)} sin UNIQUE",
                                       "UNIQUE (sobre el email normalizado)", em.group(0).strip()[:60]))
                for cm in re.finditer(r"^\s*[`\"]?(\w*(?:price|precio|amount|importe|total|saldo|balance|cost|coste|fee|tarifa)\w*)[`\"]?\s+(FLOAT|DOUBLE|REAL)\b",
                                      body, re.M | re.I):
                    out.append(finding(path, ln, "P19", "alta", f"Dinero en coma flotante: {table}.{cm.group(1)} {cm.group(2)}",
                                       "NUMERIC(12,2) o entero en céntimos", cm.group(0).strip()))
                for cm in re.finditer(r"^\s*[`\"]?(\w*(?:fecha|date|_at|birth|nacimiento|created|updated)\w*)[`\"]?\s+(VARCHAR|TEXT|CHAR)\b",
                                      body, re.M | re.I):
                    out.append(finding(path, ln, "P19", "media", f"Fecha guardada como texto: {table}.{cm.group(1)}",
                                       "DATE o TIMESTAMPTZ (en UTC)", cm.group(0).strip()))
                if len(re.findall(r"\bJSONB?\b", body, re.I)) > 3:
                    out.append(finding(path, ln, "P20", "baja", f"{table} con más de 3 columnas JSON",
                                       "Columnas para lo que se consulta o restringe; JSON solo para lo variable"))
                if re.search(HISTORIC, table, re.I) and re.search(r"ON\s+DELETE\s+CASCADE", body, re.I):
                    out.append(finding(path, ln, "P23", "media", f"ON DELETE CASCADE en {table} (datos con valor contable o legal)",
                                       "ON DELETE RESTRICT; anula o archiva en vez de borrar", "ON DELETE CASCADE"))
        # Prisma
        if ext == ".prisma":
            m = re.search(r"relationMode\s*=\s*\"prisma\"", text)
            if m:
                out.append(finding(path, line_of(text, m.start()), "P18", "baja", "relationMode = \"prisma\": sin claves foráneas en la base de datos",
                                   "Claves foráneas reales salvo que la base de datos no las admita"))
            for mm in re.finditer(r"^model\s+(\w+)\s*\{(.*?)^\}", text, re.M | re.S):
                model, body = mm.group(1), mm.group(2)
                ln = line_of(text, mm.start())
                for fm in re.finditer(r"^\s*(\w+Id)\s+(?:String|Int|BigInt)\b(?![^\n]*@id)", body, re.M):
                    col = fm.group(1)
                    if not re.search(r"fields\s*:\s*\[[^\]]*\b" + col + r"\b", body):
                        out.append(finding(path, ln, "P18", "media", f"{model}.{col} sin relación (@relation)",
                                           "Relación con @relation(fields: […], references: […]) para tener clave foránea", col))
                em = re.search(r"^\s*(email|correo)\s+String\b[^\n]*", body, re.M | re.I)
                if em and "@unique" not in em.group(0) and "@id" not in em.group(0) and \
                        not re.search(r"@@unique\(\s*\[[^\]]*\b" + em.group(1), body):
                    out.append(finding(path, ln, "P18", "media", f"{model}.{em.group(1)} sin @unique",
                                       "@unique (y normalizar el email antes de guardar)", em.group(0).strip()))
                if em and "@id" in em.group(0):
                    out.append(finding(path, ln, "P25", "baja", f"{model}: el email es la clave primaria",
                                       "Clave interna estable (BigInt o UUID v7) y el email con @unique", em.group(0).strip()))
                for fm in re.finditer(r"^\s*(\w*(?:price|precio|amount|importe|total|saldo|balance|cost|coste|fee|tarifa)\w*)\s+Float\b", body, re.M | re.I):
                    out.append(finding(path, ln, "P19", "alta", f"Dinero en Float: {model}.{fm.group(1)}",
                                       "Decimal @db.Decimal(12, 2) o Int en céntimos", fm.group(0).strip()))
                for fm in re.finditer(r"^\s*(\w*(?:At|Date|fecha|Fecha)\w*)\s+String\b", body, re.M):
                    out.append(finding(path, ln, "P19", "media", f"Fecha guardada como texto: {model}.{fm.group(1)}",
                                       "DateTime (UTC)", fm.group(0).strip()))
                if len(re.findall(r"^\s*\w+\s+Json\b", body, re.M)) > 3:
                    out.append(finding(path, ln, "P20", "baja", f"{model} con más de 3 campos Json",
                                       "Columnas para lo que se consulta o restringe; JSON solo para lo variable"))
                if re.search(HISTORIC, model, re.I) and re.search(r"onDelete\s*:\s*Cascade", body):
                    out.append(finding(path, ln, "P23", "media", f"onDelete: Cascade en {model} (datos con valor contable o legal)",
                                       "onDelete: Restrict; anula o archiva en vez de borrar", "onDelete: Cascade"))
                if not re.search(r"^\s*createdAt\s+DateTime|^\s*created_at\s+DateTime|@default\(now\(\)\)", body, re.M) \
                        and len(body.strip().splitlines()) > 3:
                    out.append(finding(path, ln, "P22", "baja", f"{model} sin createdAt",
                                       "createdAt DateTime @default(now()) y updatedAt DateTime @updatedAt"))
    return out


AUTH_LINE_RULES = [
    ("S11", "alta", "Contraseña comparada directamente (autenticación casera, sin hash ni tiempo constante)",
     "Usa una librería de autenticación; si no, bcrypt.compare / argon2.verify",
     re.compile(r"\bpass(?:word|wd)\w*\s*[!=]==?\s*\w+(?:\.\w+)*\.pass(?:word|wd)\b|"
                r"\w+(?:\.\w+)*\.pass(?:word|wd)\s*[!=]==?\s*(?:req\.body\.|body\.|data\.|input\.|form\.)?pass(?:word|wd)\w*\b", re.I)),
    ("S25", "alta", "Contraseña comparada con un texto fijo (contraseña maestra o cuenta de prueba)",
     "Sin contraseñas maestras ni cuentas de prueba en producción",
     re.compile(r"\bpass(?:word|wd)\w*\s*[!=]==?\s*[\"'][^\"'\s]{3,}[\"']", re.I)),
    ("S12", "media", "bcrypt con coste bajo",
     "Argon2id, o bcrypt con coste 10 o más",
     re.compile(r"\bbcrypt\w*\.(?:hash(?:Sync)?|genSalt(?:Sync)?)\(\s*(?:[\w.]+\s*,\s*)?[4-9]\s*\)|gensalt\(\s*(?:rounds\s*=\s*)?[4-9]\s*\)|"
                r"BCRYPT_ROUNDS\s*[=:]\s*[\"']?[4-9]\b")),
    ("S14", "media", "El mensaje revela si la cuenta existe",
     "El mismo mensaje y el mismo tiempo exista o no: «Email o contraseña incorrectos»",
     re.compile(r"[\"'`][^\"'`]*(?:(?:email|correo|usuario|user|account|cuenta)\s+(?:no existe|no encontrad[oa]|not found|does not exist|doesn't exist|"
                r"no está registrad[oa]|is not registered|not registered)|contraseña incorrecta|incorrect password|wrong password|invalid password)",  # anti-slop: ignore
                re.I)),
    ("S14", "baja", "El registro revela que el email ya tiene cuenta",
     "Mensaje neutro y aviso por email al dueño de la cuenta",
     re.compile(r"[\"'`][^\"'`]*(?:email (?:already (?:registered|in use|exists|taken))|ya existe una cuenta|(?:el )?(?:email|correo) ya (?:está|esta) (?:registrado|en uso))",  # anti-slop: ignore
                re.I)),
    ("S15", "alta", "JWT firmado con un secreto corto escrito en el código",
     "Secreto largo y aleatorio desde variables de entorno (o claves asimétricas)",
     re.compile(r"\bjwt\.(?:sign|encode)\(\s*(?:\{[^{}]*\}|[^,{]+),\s*[\"'][^\"']{0,31}[\"']")),
    ("S15", "alta", "Secreto de sesión o JWT con valor por defecto",
     "Sin valor por defecto: que la app no arranque si falta",
     re.compile(r"\b(?:process\.env\.|os\.(?:environ\.get|getenv)\(\s*[\"'])(?:JWT|SESSION|AUTH|COOKIE|TOKEN|NEXTAUTH|APP)_?(?:SECRET|KEY)\w*[\"']?\s*"
                r"(?:\|\||\?\?|,)\s*[\"']")),
    ("S17", "alta", "Cookie de sesión sin HttpOnly o sin Secure",
     "httpOnly: true, secure: true, sameSite: 'lax'",
     re.compile(r"\bhttpOnly\s*:\s*false\b|SESSION_COOKIE_(?:HTTPONLY|SECURE)\s*=\s*False|httponly\s*=\s*False", re.I)),
    ("S19", "alta", "Token de recuperación o verificación predecible",
     "crypto.randomBytes(32) / secrets.token_urlsafe, guardado como hash, de un solo uso y con caducidad",
     re.compile(r"\b\w*(?:reset|recover|recovery|verif\w*|confirm\w*|magic|invite)\w*_?token\w*\s*[:=]\s*[^;\n]*"
                r"(?:Date\.now\(\)|new Date\(\)|time\.time\(\)|\.id\b|\buuid(?:v4|\.v4|4)?\(|randomUUID\(|Math\.random\(|email)", re.I)),
    ("S19", "alta", "Enlace de recuperación o invitación construido con la cabecera Host",
     "Usa el dominio de la configuración (APP_URL), nunca la cabecera Host de la petición",
     re.compile(r"(?=[^\n]*(?:reset|recover|verify|confirm|invite|magic|activate))[^\n]*"
                r"(?:req\.headers\.host|req\.headers\[[\"']host[\"']\]|req\.get\(\s*[\"']host[\"']\)|request\.host\b|request\.get_host\(\)|"
                r"headers\(\)\.get\(\s*[\"']host[\"']\))", re.I)),
    ("S22", "alta", "El rol o los permisos salen de la petición",
     "El servidor asigna el rol; ignora role/isAdmin del cuerpo",
     re.compile(r"\b(?:role|roles|is_?admin|isAdmin|permissions|is_staff|is_superuser)\s*[:=]\s*(?:req\.body|request\.(?:json|data|form|POST)|body|input|data)"
                r"(?:\.|\[\s*[\"'])(?:role|roles|is_?admin|isAdmin|permissions|is_staff|is_superuser)\b")),
]


def auth_checks(texts: dict[str, str]) -> list[dict]:
    """Autenticación y cuentas (S11–S26)."""
    out = []
    for path, text in texts.items():
        ext = os.path.splitext(path)[1].lower()
        norm = path.replace("\\", "/")
        if TEST_FILE.search(norm) or re.search(r"(?:^|/)(?:seeds?|fixtures|mocks?|__mocks__)(?:/|\.)", norm, re.I):
            continue
        code = ext in (JS_EXTS | {".py", ".mts", ".cts", ".rb", ".php", ".go"})
        markup = ext in {".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte", ".astro", ".erb", ".php"}
        if not (code or markup):
            continue
        lines = text.splitlines()
        for i, line in enumerate(lines):
            if IGNORE_MARK in line:
                continue
            n = i + 1
            if code:
                for rid, sev, msg, fix, pat in AUTH_LINE_RULES:
                    m = pat.search(line)
                    if m:
                        out.append(finding(path, n, rid, sev, msg, fix, m.group(0).strip()[:90]))
                win = "\n".join(lines[i:i + 6])
                # S15: JWT sin caducidad o con caducidad larga
                if re.search(r"\bjwt\.sign\(", line) and not re.search(r"\brefresh", line, re.I):
                    m = re.search(r"expiresIn\s*:\s*[\"'`]?(\d+)\s*([dwy]|days?)\b", win)
                    if not re.search(r"expiresIn|\bexp\s*:", win):
                        out.append(finding(path, n, "S15", "media", "JWT sin caducidad (expiresIn)",
                                           "Access token de 5–15 minutos con refresh token rotado", line.strip()[:90]))
                    elif m and (m.group(2) in ("w", "y") or int(m.group(1)) > 1):
                        out.append(finding(path, n, "S15", "media", f"JWT de acceso que dura {m.group(1)}{m.group(2)}",
                                           "Access token de 5–15 minutos con refresh token rotado", m.group(0)))
                # S17: cookie de sesión sin httpOnly
                m = re.search(r"\b(?:res|response|reply|cookies\(\))\.(?:cookie|set|setCookie)\(\s*[\"'`]((?:__Host-|__Secure-)?(?:session|sid|token|auth|jwt|access|refresh)[\w-]*)[\"'`]", line, re.I)
                if m and not re.search(r"httpOnly\s*:\s*true", win, re.I) and not re.search(r"\.\.\.\w*(?:cookie|options|opts)", win, re.I):
                    out.append(finding(path, n, "S17", "media", f"Cookie de sesión «{m.group(1)}» sin httpOnly",
                                       "httpOnly: true, secure: true, sameSite: 'lax'", m.group(0)))
            if markup:
                if re.search(r"type\s*=\s*[\"']password[\"']", line):
                    tag = "\n".join(lines[max(0, i - 3):i + 4])
                    m = re.search(r"max[lL]ength\s*=\s*\{?[\"']?(\d+)", tag)
                    if m and int(m.group(1)) < 64:
                        out.append(finding(path, n, "S12", "media", f"Contraseña limitada a {m.group(1)} caracteres",
                                           "Permite al menos 64 caracteres (frases de contraseña y gestores)", m.group(0)))
                    if re.search(r"onpaste\s*=\s*[\"']\s*return\s+false|onPaste\s*=\s*\{[^}]*preventDefault", tag, re.I):
                        out.append(finding(path, n, "S12", "media", "Se bloquea pegar en el campo de contraseña",
                                           "Permite pegar: los gestores de contraseñas lo necesitan", "onpaste"))
    return out


def _ms(expr: str):
    """Evalúa una duración en milisegundos escrita como producto de números (60 * 60_000)."""
    nums = re.findall(r"\d[\d_]*", expr)
    if not nums or not re.fullmatch(r"[\d_\s*]+", expr.strip()):
        return None
    v = 1
    for x in nums:
        v *= int(x.replace("_", ""))
    return v


def jobs_checks(texts: dict[str, str]) -> list[dict]:
    """Tareas en segundo plano: colas, cron y workers (Y*)."""
    out = []
    has_celery = any(re.search(r"\bCelery\(", t) for t in texts.values())
    has_acks = any(re.search(r"acks_late|task_acks_late", t) for t in texts.values())
    for path, text in texts.items():
        ext = os.path.splitext(path)[1].lower()
        norm = path.replace("\\", "/")
        if TEST_FILE.search(norm) or re.search(r"(?:^|/)tests?/|(?:^|/)test_\w+\.py$|_test\.py$", norm):
            continue
        lines = text.splitlines()
        # Kubernetes CronJob sin concurrencyPolicy
        if ext in (".yml", ".yaml"):
            for doc in re.split(r"^---\s*$", text, flags=re.M):
                m = re.search(r"^kind:\s*CronJob\b", doc, re.M)
                if m and "concurrencyPolicy" not in doc:
                    off = text.find(doc) + m.start()
                    out.append(finding(path, line_of(text, off), "Y3", "media", "CronJob sin concurrencyPolicy (por defecto Allow: se solapan)",
                                       "concurrencyPolicy: Forbid (o Replace) y tareas idempotentes", "kind: CronJob"))
            continue
        js = ext in (JS_EXTS | {".mts", ".cts"})
        py = ext == ".py"
        if not (js or py):
            continue
        server = bool(BACKEND_FW.search(text) or re.search(r"\.listen\(\s*(?:\d|PORT|port|process\.env)", text)
                      or re.search(r"(?:^|/)(?:app|pages)/api/|(?:^|/)route\.[jt]s$|(?:^|/)server/|(?:^|/)routes?/", norm))
        if py and has_celery and not has_acks and re.search(r"\bCelery\(", text):
            m = re.search(r"\bCelery\(", text)
            out.append(finding(path, line_of(text, m.start()), "Y14", "baja", "Celery sin acks_late (el mensaje se confirma antes de procesarlo)",
                               "task_acks_late = True y task_reject_on_worker_lost = True, con tareas idempotentes"))
        atomic_indent = None
        for i, line in enumerate(lines):
            if IGNORE_MARK in line:
                continue
            n = i + 1
            win = "\n".join(lines[i:i + 8])
            if js:
                m = re.search(r"\bset(Timeout|Interval)\(\s*(?:async\s*)?(?:\([^)]*\)\s*=>|function\b|\w+).*?,\s*([\d_\s*]+)\)", win, re.S)
                if m and m.start() < len(line) and server:
                    ms = _ms(m.group(2))
                    if ms and ms >= 60_000:
                        if m.group(1) == "Timeout":
                            out.append(finding(path, n, "Y1", "media", f"setTimeout de {ms // 60000} min en el servidor (se pierde al reiniciar o escalar)",
                                               "Tarea en una cola persistente con retraso (delay)", line.strip()[:90]))
                        else:
                            out.append(finding(path, n, "Y2", "media", "setInterval periódico en el servidor web (se ejecuta en cada réplica)",
                                               "Un único planificador: el cron de la plataforma o el de la cola", line.strip()[:90]))
                m = re.search(r"\b(?:cron\.schedule|new\s+CronJob|schedule\.scheduleJob|Cron\()\s*\(?", line)
                if m and server:
                    out.append(finding(path, n, "Y2", "media", "Cron dentro del proceso del servidor web (una ejecución por réplica)",
                                       "Un único planificador (cron de la plataforma, repeatable jobs de la cola) con bloqueo", m.group(0)))
                m = re.search(r"\battempts\s*:\s*(\d+)", line)
                if m and int(m.group(1)) > 1 and re.search(r"\b(?:add|addBulk|defaultJobOptions|Queue)\b", "\n".join(lines[max(0, i - 6):i + 6])):
                    ctx = "\n".join(lines[max(0, i - 6):i + 6])
                    if int(m.group(1)) > 25:
                        out.append(finding(path, n, "Y6", "media", f"{m.group(1)} reintentos por tarea",
                                           "3–10 reintentos con espera exponencial; los errores permanentes, a fallidos", m.group(0)))
                    elif "backoff" not in ctx:
                        out.append(finding(path, n, "Y6", "baja", "Reintentos sin espera creciente (backoff)",
                                           "backoff: { type: 'exponential', delay: 1000 }", m.group(0)))
                m = re.search(r"\bremoveOnFail\s*:\s*true", line)
                if m:
                    out.append(finding(path, n, "Y7", "media", "Las tareas fallidas se borran (removeOnFail: true)",
                                       "Conserva las fallidas (removeOnFail: { count: 1000 }), alerta y reintento manual", m.group(0)))
                m = re.search(r"\.add(?:Bulk)?\(\s*[\"'`][\w:.-]+[\"'`]\s*,\s*(req(?:uest)?(?:\.body)?|user|order|pedido|customer|cliente|\{\s*(?:user|order|pedido|req)\s*\})\s*[,)]", line)
                if m:
                    out.append(finding(path, n, "Y9", "media", "La tarea lleva el objeto entero, no su identificador",
                                       "Encola solo identificadores ({ userId }) y lee el estado actual al procesar", m.group(0)))
            if py:
                ind = len(line) - len(line.lstrip())
                if re.match(r"\s*with\s+transaction\.atomic\(", line):
                    atomic_indent = ind
                elif atomic_indent is not None and line.strip() and ind <= atomic_indent:
                    atomic_indent = None
                if atomic_indent is not None and re.search(r"\.(?:delay|apply_async|send_task|enqueue)\(", line) and "on_commit" not in line:
                    out.append(finding(path, n, "Y4", "media", "Tarea encolada dentro de transaction.atomic() (el worker puede llegar antes del COMMIT)",
                                       "transaction.on_commit(lambda: tarea.delay(id))", line.strip()[:90]))
                if server:
                    m = re.search(r"\b(?:threading\.Thread|Thread)\(\s*target\s*=|\basyncio\.(?:create_task|ensure_future)\(|\bloop\.create_task\(", line)
                    if m:
                        out.append(finding(path, n, "Y1", "media", "Trabajo lanzado en un hilo o tarea suelta del servidor web (se pierde al reiniciar)",
                                           "Cola persistente (Celery, RQ, Dramatiq, arq) o BackgroundTasks solo para lo trivial", m.group(0)))
                    m = re.search(r"\b(?:BackgroundScheduler|AsyncIOScheduler)\(|\bschedule\.every\(", line)
                    if m:
                        out.append(finding(path, n, "Y2", "media", "Planificador dentro del proceso del servidor web (una ejecución por réplica)",
                                           "Un único planificador (Celery beat, cron de la plataforma) con bloqueo", m.group(0)))
                m = re.search(r"max_retries\s*=\s*None", line)
                if m:
                    out.append(finding(path, n, "Y6", "media", "Reintentos infinitos (max_retries=None)",  # anti-slop: ignore
                                       "Límite de 3–10 reintentos con retry_backoff=True", m.group(0)))
                m = re.search(r"autoretry_for\s*=\s*\(\s*Exception\s*,?\s*\)", line)
                if m and "retry_backoff" not in win and "retry_backoff" not in "\n".join(lines[max(0, i - 4):i]):
                    out.append(finding(path, n, "Y6", "baja", "Reintenta cualquier excepción sin espera creciente",
                                       "autoretry_for solo con errores transitorios y retry_backoff=True", m.group(0)))
                m = re.search(r"\.(?:delay|apply_async)\(\s*(?:args\s*=\s*\[\s*)?(request(?:\.user)?|user|order|pedido|customer|cliente)\s*[,)\]]", line)
                if m:
                    out.append(finding(path, n, "Y9", "media", "La tarea lleva el objeto entero, no su identificador",
                                       "Pasa solo el id (user.id) y lee el estado actual en la tarea", m.group(0)))
    return out


def _bytes(expr: str):
    """Evalúa un tamaño escrito como producto (1e8, 100 * 1024 * 1024)."""
    expr = expr.strip()
    if re.fullmatch(r"\d+(?:\.\d+)?e\d+", expr):
        return int(float(expr))
    return _ms(expr)


def realtime_checks(texts: dict[str, str]) -> list[dict]:
    """Tiempo real: WebSocket, SSE y Socket.IO (Y17–Y32)."""
    out = []
    has_adapter = any(re.search(r"createAdapter|\.adapter\(|socket\.io-redis|@socket\.io/\w+-adapter", t) for t in texts.values())
    for path, text in texts.items():
        ext = os.path.splitext(path)[1].lower()
        norm = path.replace("\\", "/")
        if TEST_FILE.search(norm) or re.search(r"(?:^|/)tests?/|(?:^|/)test_\w+\.py$|_test\.py$", norm):
            continue
        js = ext in (JS_EXTS | {".mts", ".cts"})
        py = ext == ".py"
        if not (js or py):
            continue
        lines = text.splitlines()
        if py:
            m = re.search(r"\bwebsockets\.(?:serve|server\.serve)\(", text)
            if m and not re.search(r"\borigins\s*=", text):
                out.append(finding(path, line_of(text, m.start()), "Y21", "media", "Servidor WebSocket sin lista de orígenes (CSWSH)",
                                   "websockets.serve(..., origins=[\"https://tu-dominio\"])", m.group(0)))
            m = re.search(r"@\w+\.websocket\(", text)
            if m and not re.search(r"""headers(?:\.get\(\s*|\[\s*)["']origin["']|\bOrigin\b|check_origin|allowed_origins""", text, re.I):
                out.append(finding(path, line_of(text, m.start()), "Y21", "media", "WebSocket sin comprobar el origen (CSWSH)",
                                   "Compara websocket.headers['origin'] con una lista exacta antes de aceptar", m.group(0)))
            continue
        # --- JS/TS ---
        m = re.search(r"new\s+(?:WebSocketServer|WebSocket\.Server|WSServer)\(", text)
        if m and not re.search(r"verifyClient|headers\.origin|headers\[\s*[\"']origin|handleUpgrade|allowRequest|checkOrigin", text, re.I):
            out.append(finding(path, line_of(text, m.start()), "Y21", "media", "Servidor WebSocket sin comprobar el origen (CSWSH)",
                               "verifyClient (o en el evento upgrade) con una lista exacta de orígenes", m.group(0)))
        server_io = bool(re.search(r"""from\s+["']socket\.io["']|require\(\s*["']socket\.io["']\)|new\s+(?:Server|SocketIOServer)\(""", text))
        effects = []
        seen_id = set()
        for i, line in enumerate(lines):
            if IGNORE_MARK in line:
                continue
            n = i + 1
            win = "\n".join(lines[i:i + 8])
            m = re.search(r"\bcors\s*:\s*\{[^}]*\borigin\s*:\s*(?:[\"']\*[\"']|true\b)", win if server_io else "")
            if m and m.start() < len(line):
                out.append(finding(path, n, "Y21", "media", "Socket.IO acepta conexiones de cualquier origen",
                                   "cors: { origin: [\"https://tu-dominio\"], credentials: true }", m.group(0)[:80]))
            m = re.search(r"new\s+(?:WebSocket|EventSource|ReconnectingWebSocket)\(\s*[`\"'][^`\"']*[?&](?:token|access_token|jwt|auth|api_?key|password)=", line, re.I)
            if m:
                out.append(finding(path, n, "Y22", "media", "Token largo en la URL de la conexión (acaba en logs)",
                                   "Ticket de un solo uso y corta duración, o cookie HttpOnly con comprobación de Origin", m.group(0)[:80]))
            m = re.search(r"\.on\(\s*[\"'`](?:join|subscribe|enter|join[_-]?room|joinRoom)[\"'`]\s*,\s*(?:async\s*)?\(?\s*\{?\s*(\w+)", line)
            if m:
                body = "\n".join(lines[i:i + 6])
                if re.search(r"\.join\(\s*" + re.escape(m.group(1)), body) and not re.search(r"\bif\b|\bcan\w*\(|authori[sz]|permi|allowed|check|assert|verify|member", body, re.I):
                    out.append(finding(path, n, "Y23", "media", "Entra en la sala que pide el cliente sin comprobar permisos",
                                       "Comprueba que el usuario de la conexión puede acceder a esa sala antes de socket.join", line.strip()[:90]))
            if re.search(r"\.on\(\s*[\"'`][\w:-]+[\"'`]\s*,", line):
                body = "\n".join(lines[i:i + 6])
                m = re.search(r"\b(?:data|msg|message|payload|body|params)\.(?:userId|user_id|senderId|sender_id|authorId|from)\b", body)
                ln = n + body[:m.start()].count("\n") if m else 0
                if m and ln not in seen_id:
                    seen_id.add(ln)
                    out.append(finding(path, ln, "Y23", "media", "La identidad sale del mensaje del cliente",
                                       "Usa el usuario de la conexión autenticada (socket.data.user), nunca el del mensaje", m.group(0)))
            m = re.search(r"\b(maxHttpBufferSize|maxPayload)\s*:\s*([\d_.e\s*]+)", line)
            if m:
                v = _bytes(m.group(2))
                if v and v > 10 * 1024 * 1024:
                    out.append(finding(path, n, "Y24", "media", f"{m.group(1)} de {v // (1024 * 1024)} MB",
                                       "Tamaño máximo de mensaje pequeño (1 MB o menos); ficheros por subida aparte", m.group(0).strip()))
            m = re.search(r"\b(?:io|socketServer|server)\.emit\(|\bsocket\.broadcast\.emit\(", line)
            if m and (server_io or "wss" in text):
                out.append(finding(path, n, "Y26", "baja", "Evento enviado a todos los conectados",
                                   "Salas o canales por recurso y permiso: io.to(sala).emit", m.group(0)))
            m = re.search(r"\b(?:const|let)\s+(rooms|salas|clients|clientes|connections|conexiones|sockets|users|usuarios|online)\s*=\s*new\s+(?:Map|Set)\(", line)
            if m and (server_io or re.search(r"WebSocketServer|wss\.", text)) and not has_adapter:
                out.append(finding(path, n, "Y25", "baja", f"Estado de las conexiones en memoria ({m.group(1)}): con varias réplicas no se comparte",
                                   "Adaptador de Redis o Postgres (backplane) o servicio gestionado; el estado importante en la base de datos", m.group(0)))
            if re.search(r"\buseEffect\(", line):
                end = i
                for j in range(i, min(i + 30, len(lines))):
                    end = j
                    if j > i and re.match(r"\s*\}\s*,\s*\[", lines[j]):
                        break
                effects.append((i, "\n".join(lines[i:end + 1])))
        for i, body in effects:
            m = re.search(r"new\s+(?:WebSocket|EventSource)\(|\.channel\(\s*[`\"']|\bio\(\s*[`\"']?|\.subscribe\(|\.on\(\s*[\"'`][\w:-]+[\"'`]", body)
            if m and not re.search(r"\breturn\b", body):
                out.append(finding(path, i + 1, "Y29", "media", "Conexión o suscripción en useEffect sin limpieza (se acumulan)",
                                   "Devuelve la limpieza: return () => { ws.close(); channel.unsubscribe(); socket.off(...) }", m.group(0)[:60]))
        m = re.search(r"new\s+WebSocket\(", text)
        if m and not re.search(r"onclose|addEventListener\(\s*[\"']close|reconnect|Reconnecting|WebSocketServer|\.on\(\s*[\"']close", text):
            out.append(finding(path, line_of(text, m.start()), "Y18", "media", "WebSocket sin reconexión (onclose)",
                               "Reconexión con espera exponencial y jitter, o una librería que la traiga", m.group(0)))
    return out


PII_WORDS = r"(?:e-?mail|correo|phone|tel[eé]fono|telefono|mobile|m[oó]vil|first_?name|last_?name|full_?name|nombre|apellidos?|address|direcci[oó]n|dni|nif|nie|ssn|passport|pasaporte|birth\w*|dob|fecha_?nacimiento)"
PRIV_LINE_RULES = [
    ("L19", "media", "Dato personal en la URL (historial, logs, Referer y analítica)",
     "Envíalo en el cuerpo (POST) y usa identificadores opacos en la URL",
     re.compile(r"[`\"'][^`\"'\s]*/[^`\"'\s]*[?&](?:e-?mail|correo|phone|tel[eé]fono|telefono|dni|nif|nie|ssn|passport|pasaporte|dob|birth\w*|fecha_?nacimiento|address|direccion)=", re.I)),
    ("L20", "media", "Dato personal enviado al píxel o a la analítica publicitaria",
     "Eventos con identificadores internos; nunca email, teléfono ni nombre (ni su hash) sin consentimiento y contrato",
     re.compile(r"\b(?:gtag|fbq|ttq\.track|snaptr|_hsq\.push|lintrk|twq|rdt)\b\s*\(?[^\n]{0,200}?\b(?:em|ph|fn|ln|email|e-?mail|phone|user_?email|first_?name|last_?name)\b\s*:", re.I)),
    ("L21", "media", "Sentry envía datos personales por defecto (sendDefaultPii)",
     "sendDefaultPii: false y filtrado en beforeSend",
     re.compile(r"\bsendDefaultPii\s*:\s*true|\bsend_default_pii\s*=\s*True")),
    ("L21", "media", "Grabación de sesión sin enmascarar textos o campos",
     "maskAllText y maskAllInputs a true; excluye las páginas sensibles",
     re.compile(r"\bmask(?:AllText|AllInputs|_all_text|_all_inputs|TextInputs|Inputs)\s*:\s*false\b")),
    ("L19", "media", "Referrer-Policy que envía la URL completa a otros sitios",
     "Referrer-Policy: strict-origin-when-cross-origin (o no-referrer)",
     re.compile(r"""(?i)(?:referrer-?policy["']?\s*[:,=]\s*["']?|referrerpolicy\s*=\s*\{?["']|name=["']referrer["']\s+content=["'])(?:unsafe-url|always|no-referrer-when-downgrade)\b""")),
    ("L24", "media", "Datos personales guardados en el navegador (localStorage)",
     "En el navegador solo lo imprescindible; datos personales en el servidor y limpieza al cerrar sesión",
     re.compile(r"\b(?:local|session)Storage\.setItem\(\s*[\"'`][\w.:-]*(?:user|usuario|profile|perfil|e-?mail|correo|dni|nif|address|direccion|phone|telefono|health|salud|patient|paciente|medical|ssn|birth|nacimiento)[\w.:-]*[\"'`]", re.I)),
    ("L16", "baja", "Geolocalización de alta precisión",
     "Ubicación aproximada si basta (ciudad, código postal); la precisa solo cuando la función la necesita",
     re.compile(r"\benableHighAccuracy\s*:\s*true")),
    ("L18", "media", "Librería de fingerprinting del navegador",
     "Sin fingerprinting; identificadores con consentimiento y que el usuario pueda borrar",
     re.compile(r"""["'](?:@fingerprintjs/fingerprintjs(?:-pro)?|fingerprintjs2?|clientjs|@thumbmarkjs/thumbmarkjs|thumbmarkjs|imprint\.js)["']""")),
]


def privacy_checks(texts: dict[str, str]) -> list[dict]:
    """Privacidad técnica (L16–L31)."""
    out = []
    for path, text in texts.items():
        ext = os.path.splitext(path)[1].lower()
        name = os.path.basename(path)
        norm = path.replace("\\", "/")
        if TEST_FILE.search(norm) or re.search(r"(?:^|/)tests?/|(?:^|/)test_\w+\.py$|_test\.py$|(?:^|/)(?:seeds?|fixtures|mocks?)/", norm):
            continue
        code = ext in (JS_EXTS | {".mts", ".cts", ".py", ".rb", ".php", ".go", ".html", ".htm", ".erb", ".json", ".toml", ".conf"}) \
            or name in ("_headers", "vercel.json", "netlify.toml", "nginx.conf")
        if not code:
            continue
        markup = ext in {".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte", ".astro", ".erb", ".php"}
        seen_fields = set()
        for n, line in enumerate(text.splitlines(), 1):
            if IGNORE_MARK in line:
                continue
            for rid, sev, msg, fix, pat in PRIV_LINE_RULES:
                m = pat.search(line)
                if m:
                    out.append(finding(path, n, rid, sev, msg, fix, m.group(0).strip()[:90]))
            if ext in (JS_EXTS | {".mts", ".cts"}):
                m = re.search(r"\b(?:analytics|posthog|mixpanel|amplitude|heap|segment|plausible|umami|gtag)\b\.?(?:track|capture|logEvent|people\.set|register)?\s*\(\s*[\"'`][^\"'`]*[\"'`]\s*,\s*\{[^}]*\b(?:email|e-?mail|phone|telefono|first_?name|last_?name|nombre|address|direccion|dni|birth\w*)\b\s*:", line, re.I)
                if m and not re.search(r"\b(?:gtag|fbq)\b", line):
                    out.append(finding(path, n, "L20", "baja", "Dato personal en un evento de analítica",
                                       "Eventos con identificadores internos; los datos del perfil, solo si hacen falta y con contrato", m.group(0)[:90]))
            if markup:
                m = re.search(r"""\bname\s*=\s*\{?["'`](dni|nif|nie|ssn|passport|pasaporte|birth_?date|birthdate|date_?of_?birth|dob|fecha_?nacimiento|diagnos\w*|medical\w*|health\w*|salud|religion|religi[oó]n|orientaci[oó]n\w*|sexual\w*)["'`]""", line, re.I)
                if m and m.group(1).lower() not in seen_fields:
                    seen_fields.add(m.group(1).lower())
                    out.append(finding(path, n, "L16", "baja", f"Campo «{m.group(1)}» en un formulario: ¿hace falta?",
                                       "Pide solo lo necesario; los datos sensibles, con base legal, cifrados y fuera de analítica y logs", m.group(0)))
    return out


SIGNING_EXTS = (".jks", ".keystore", ".p12", ".mobileprovision", ".p8", ".pfx")
MOBILE_RULES = [
    ("Z1", "alta", "Secreto en una variable pública de la app (se empaqueta y se puede extraer)",
     "En la app solo claves públicas; lo secreto, detrás de tu servidor",
     re.compile(r"\bEXPO_PUBLIC_\w*(?:SECRET|PRIVATE|SERVICE_ROLE|OPENAI|ANTHROPIC|GEMINI|GROQ|STRIPE_SK|STRIPE_SECRET|AWS_SECRET|ADMIN)\w*", re.I)),
    ("Z1", "alta", "Clave secreta en la configuración de la app",
     "En la app solo claves públicas; lo secreto, detrás de tu servidor",
     re.compile(r"""["'<](?:key>)?\w*(?:openai|anthropic|service_?role|stripe_?secret|secret_?key|api_?secret|client_?secret|aws_?secret)\w*(?:["']\s*:\s*["'][^"'$]{8,}|</key>)""", re.I)),
    ("Z2", "alta", "Token guardado en almacenamiento sin cifrar",
     "Keychain/Keystore: expo-secure-store, react-native-keychain, flutter_secure_storage, EncryptedSharedPreferences",
     re.compile(r"""\b(?:AsyncStorage\.setItem|MMKV\w*\.set|storage\.set|prefs\.set(?:String)?|putString|setString)\(\s*["'`][\w.:-]*(?:token|jwt|session|auth|refresh|password|secret|credential)[\w.:-]*["'`]|"""
                r"""UserDefaults\.standard\.set\([^)]*forKey:\s*"[\w.]*(?:token|jwt|session|auth|password|secret)""", re.I)),
    ("Z3", "alta", "Tráfico HTTP sin cifrar permitido",
     "Solo HTTPS; excepciones limitadas al dominio de desarrollo y solo en depuración",
     re.compile(r"""usesCleartextTraffic\s*[=:]\s*["']?true|"NSAllowsArbitraryLoads"\s*:\s*true|<base-config[^>]*cleartextTrafficPermitted="true\"""")),
    ("Z6", "alta", "Compilación depurable",
     "debuggable solo en la compilación de depuración",
     re.compile(r"""android:debuggable\s*=\s*"true\"""")),
    ("Z6", "media", "Copia de seguridad del sistema activada (puede incluir tokens y datos)",
     "allowBackup=\"false\" o reglas de copia que excluyan lo sensible",
     re.compile(r"""android:allowBackup\s*=\s*"true"|"allowBackup"\s*:\s*true""")),
    ("Z5", "media", "WebView que acepta cualquier origen",
     "Lista de dominios propios; lo externo en el navegador del sistema",
     re.compile(r"""originWhitelist\s*=\s*\{\s*\[\s*["']\*["']""")),
    ("Z5", "alta", "WebView con acceso a ficheros locales",
     "Sin acceso a ficheros desde la WebView",
     re.compile(r"""allow(?:File|UniversalAccessFromFile|FileAccessFromFile)\w*\s*=\s*\{?\s*true|setAllow(?:File|UniversalAccessFromFile|FileAccessFromFile)\w*\(\s*true""")),
    ("Z7", "media", "Permiso sensible (Google Play exige justificarlo)",
     "Quítalo si no es imprescindible; si lo es, pídelo en contexto y decláralo en la tienda",
     re.compile(r"""\b(?:android\.permission\.)?(ACCESS_BACKGROUND_LOCATION|READ_SMS|SEND_SMS|RECEIVE_SMS|READ_CALL_LOG|WRITE_CALL_LOG|PROCESS_OUTGOING_CALLS|QUERY_ALL_PACKAGES|MANAGE_EXTERNAL_STORAGE|SYSTEM_ALERT_WINDOW|REQUEST_INSTALL_PACKAGES)\b""")),
    ("Z7", "baja", "Ubicación «siempre» en iOS",
     "«Mientras se usa» salvo que la función necesite segundo plano",
     re.compile(r"""NSLocationAlways(?:AndWhenInUse)?UsageDescription""")),
    ("Z13", "media", "Se desactiva el tamaño de texto del usuario",
     "Respeta el tamaño de texto del sistema y diseña para que crezca",
     re.compile(r"""allowFontScaling\s*=\s*\{\s*false\s*\}|maxFontSizeMultiplier\s*=\s*\{\s*1(?:\.0)?\s*\}|TextScaler\.noScaling|textScaleFactor\s*:\s*1(?:\.0)?\b""")),
    ("Z16", "alta", "Contraseña de firma escrita en la configuración",
     "Credenciales de firma en variables de entorno o en el gestor de la CI (EAS, fastlane match)",
     re.compile(r"""\b(?:storePassword|keyPassword)\s*[=(]?\s*["'][^"'$]{4,}["']""")),
]


def mobile_checks(texts: dict[str, str], roots: list[str]) -> list[dict]:
    """Apps móviles: React Native, Expo, Flutter y nativas (Z*)."""
    out = []
    for path, text in texts.items():
        ext = os.path.splitext(path)[1].lower()
        name = os.path.basename(path)
        norm = path.replace("\\", "/")
        if TEST_FILE.search(norm) or re.search(r"(?:^|/)(?:tests?|__tests__|test_driver|integration_test)/", norm):
            continue
        mobile_file = ext in (JS_EXTS | {".mts", ".cts", ".dart", ".kt", ".kts", ".swift", ".java", ".gradle", ".env"}) \
            or name in ("app.json", "eas.json", "AndroidManifest.xml", "network_security_config.xml", "Info.plist") \
            or name.startswith(".env") or name.startswith("app.config")
        if not mobile_file:
            continue
        debug_only = bool(re.search(r"(?:^|/)(?:src/)?debug/", norm))
        lines = text.splitlines()
        for i, line in enumerate(lines):
            if IGNORE_MARK in line:
                continue
            n = i + 1
            for rid, sev, msg, fix, pat in MOBILE_RULES:
                if debug_only and rid in ("Z3", "Z6"):
                    continue
                if rid == "Z1" and msg.startswith("Clave") and not (name in ("app.json", "Info.plist", "eas.json") or name.startswith("app.config")):
                    continue
                if rid == "Z7" and not (name in ("AndroidManifest.xml", "app.json", "Info.plist") or name.startswith("app.config")):
                    continue
                m = pat.search(line)
                if m:
                    out.append(finding(path, n, rid, sev, msg, fix, m.group(0).strip()[:90]))
            if ext in JS_EXTS and re.search(r"<ScrollView\b", line):
                body = "\n".join(lines[i:i + 15])
                if re.search(r"\.map\(", body) and not re.search(r"horizontal|\.slice\(\s*0\s*,\s*\d\)", body):
                    out.append(finding(path, n, "Z15", "media", "ScrollView con .map(): renderiza todos los elementos",
                                       "FlatList o FlashList (virtualizadas) con keyExtractor", line.strip()[:90]))
        if name == "Info.plist":
            m = re.search(r"<key>NSAllowsArbitraryLoads</key>\s*<true\s*/>", text)
            if m:
                out.append(finding(path, line_of(text, m.start()), "Z3", "alta", "App Transport Security desactivado (NSAllowsArbitraryLoads)",
                                   "Solo HTTPS; excepciones por dominio (NSExceptionDomains) y solo para desarrollo", "NSAllowsArbitraryLoads"))
    # Claves de firma en el repositorio
    for root_path in roots:
        if os.path.isfile(root_path):
            continue
        for root, dirs, files in os.walk(root_path):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for f in files:
                ignored = any(re.search(r"(?m)^\s*(?:\*\*/)?(?:\*" + re.escape(os.path.splitext(f)[1]) + r"|" + re.escape(f) + r")\s*$", t)
                              for k, t in texts.items() if os.path.basename(k) == ".gitignore")
                if f.lower().endswith(SIGNING_EXTS) and f != "debug.keystore" and not ignored:
                    out.append(finding(os.path.join(root, f), 0, "Z16", "alta", "Clave o certificado de firma en el repositorio",
                                       "Fuera del repositorio: Play App Signing, EAS credentials, fastlane match o el gestor de secretos de la CI", f))
    return out


EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿⭐✅❌⚠]")
MARKETING = re.compile(r"(?i)\b(?:blazingly fast|lightning[- ]fast|production[- ]ready|enterprise[- ]grade|battle[- ]tested|highly scalable|"
                       r"bulletproof|state[- ]of[- ]the[- ]art|cutting[- ]edge|seamless(?:ly)?|robust|world[- ]class|next[- ]gen(?:eration)?|"
                       r"listo para producci[oó]n|ultrarr[aá]pid[oa]|altamente escalable|de nivel empresarial|a prueba de balas|de [uú]ltima generaci[oó]n)\b")
AGENT_REPORT = re.compile(r"^[A-Z0-9_-]*(?:SUMMARY|IMPLEMENTATION|FIXES|FIX_REPORT|CHANGES_MADE|COMPLETION|PROGRESS|IMPROVEMENTS|FINAL_REPORT|"
                          r"REFACTOR(?:ING)?_\w+|RESUMEN|CAMBIOS_REALIZADOS|INFORME)[A-Z0-9_-]*\.md$")
NPM_BUILTIN = {"install", "i", "ci", "add", "remove", "rm", "uninstall", "dlx", "exec", "create", "init", "x", "up", "upgrade",
               "update", "link", "publish", "audit", "outdated", "why", "list", "ls", "run", "global", "config", "set", "info", "dedupe"}
YARN_SCRIPTISH = {"dev", "build", "test", "start", "lint", "format", "typecheck", "preview", "setup", "seed", "migrate", "deploy"}
DOC_STOP = {"the", "a", "an", "this", "function", "method", "returns", "return", "given", "for", "of", "el", "la", "los", "las",
            "de", "del", "un", "una", "función", "funcion", "devuelve", "obtiene", "and", "y", "to", "by", "con", "with"}
PY_DOCSTRING_LINE = re.compile(r"[rRuU]?(\"{3}|'{3})(.+?)\1")


def _words(x: str) -> set:
    x = re.sub(r"([a-z])([A-Z])", r"\1 \2", x)
    return {w[:-1] if w.endswith("s") and len(w) > 3 else w for w in re.findall(r"[a-záéíóúñ]+", x.lower())}


def docs_checks(texts: dict[str, str], roots: list[str]) -> list[dict]:
    """Documentación generada por IA (M9–M24)."""
    out = []
    pkgs = {}
    for path, text in texts.items():
        if os.path.basename(path) == "package.json":
            try:
                pkgs[os.path.dirname(os.path.abspath(path))] = json.loads(text)
            except ValueError:
                pkgs[os.path.dirname(os.path.abspath(path))] = {}  # package.json inválido: sin scripts ni licencia que comparar
    for path, text in texts.items():
        name = os.path.basename(path)
        low = name.lower()
        ext = os.path.splitext(path)[1].lower()
        norm = path.replace("\\", "/")
        folder = os.path.dirname(os.path.abspath(path))
        if low in ("readme.md", "readme"):
            lines = text.splitlines()
            badges = len(re.findall(r"!\[[^\]]*\]\(https?://(?:img\.shields\.io|badge\.fury\.io|badgen\.net|codecov\.io|coveralls\.io|github\.com/[^)\s]*/badge)", text))
            if badges > 6:
                out.append(finding(path, 1, "M9", "baja", f"README con {badges} insignias",
                                   "Solo las insignias conectadas a algo real (CI, versión publicada)"))
            in_code, heads = False, []
            for i, l in enumerate(lines):
                if l.lstrip().startswith("```"):
                    in_code = not in_code
                elif not in_code and re.match(r"#{1,4}\s", l):
                    heads.append(i)
            emo = sum(1 for i in heads if EMOJI.search(lines[i]))
            if emo >= 4:
                out.append(finding(path, heads[0] + 1, "M9", "baja", f"README con emojis en {emo} títulos",
                                   "Títulos sobrios; lo que necesita quien llega: qué es, cómo instalar, ejecutar, probar y configurar"))
            for k, i in enumerate(heads):
                end = heads[k + 1] if k + 1 < len(heads) else len(lines)
                level = len(lines[i]) - len(lines[i].lstrip("#"))
                nxt_level = (len(lines[end]) - len(lines[end].lstrip("#"))) if end < len(lines) else 0
                body = "\n".join(lines[i + 1:end]).strip()
                if (not body and end < len(lines) and nxt_level <= level) or \
                        re.fullmatch(r"(?i)(?:tbd|todo|coming soon|pr[oó]ximamente|por hacer|wip|\.\.\.|-)\.?", body):
                    out.append(finding(path, i + 1, "M9", "media", f"Sección vacía: {lines[i].strip()[:50]}",
                                       "Quítala hasta que tenga contenido real", lines[i].strip()))
            pkg = pkgs.get(folder) or pkgs.get(os.path.dirname(folder))
            if pkg is not None:
                scripts = set((pkg.get("scripts") or {}).keys())
                seen = set()
                for i, l in enumerate(lines):
                    for m in re.finditer(r"\b(npm run|yarn run|pnpm run|bun run|yarn|pnpm)\s+([\w:.-]+)", l):
                        tool, sc = m.group(1), m.group(2)
                        if sc in NPM_BUILTIN or sc in scripts or sc in seen or sc.startswith("-") or "@" in sc:
                            continue
                        if tool in ("yarn", "pnpm") and sc not in YARN_SCRIPTISH:
                            continue
                        seen.add(sc)
                        out.append(finding(path, i + 1, "M10", "media", f"El README manda ejecutar «{m.group(0)}», que no está en package.json",
                                           "Copia los comandos de package.json y prueba las instrucciones en limpio", m.group(0)))
            for i, l in enumerate(lines):
                m = MARKETING.search(l)
                if m:
                    out.append(finding(path, i + 1, "M11", "baja", f"Afirmación sin medir: «{m.group(0)}»",
                                       "Hechos comprobables (cifras y cómo se midieron) o el estado real", m.group(0)))
                    break
            continue
        if low.startswith("license"):
            pkg = pkgs.get(folder) or {}
            lic = pkg.get("license") if isinstance(pkg.get("license"), str) else None
            kinds = [("AGPL", r"GNU AFFERO"), ("LGPL", r"GNU LESSER"), ("GPL", r"GNU GENERAL PUBLIC LICENSE"),
                     ("MIT", r"\bMIT License\b|Permission is hereby granted, free of charge"), ("Apache", r"Apache License"),
                     ("ISC", r"\bISC License\b"), ("MPL", r"Mozilla Public License"), ("Unlicense", r"unencumbered software"),
                     ("BSD", r"Redistribution and use in source and binary forms")]
            found = next((k for k, rx in kinds if re.search(rx, text[:3000])), None)
            if lic and found and not lic.upper().replace("-", "").startswith(found.upper()):
                out.append(finding(path, 1, "M23", "media", f"LICENSE ({found}) no coincide con package.json ({lic})",
                                   "Una licencia elegida a propósito y la misma en todos los sitios"))
            continue
        js = ext in (JS_EXTS | {".mts", ".cts"})
        py = ext == ".py"
        if not (js or py) or "node_modules" in norm or TEST_FILE.search(norm):
            continue
        lines = text.splitlines()
        emoji_lines = []
        jsdoc_types = 0
        for i, line in enumerate(lines):
            if IGNORE_MARK in line:
                continue
            n = i + 1
            st = line.strip()
            m = re.search(r"(?:^|\s)(?://|#)\s*(?:(?:updated|changed|modified|refactored|switched|migrated|cambiad[oa]|actualizad[oa]|modificad[oa])\s+(?:to|from|para|de|a)\b|"
                          r"previously\b|antes (?:era|usaba|estaba)|now (?:uses|using|we)\b|fixed (?:the )?(?:bug|issue|error)|this was broken|"
                          r"new (?:implementation|version|logic)\b|old (?:code|implementation|version)\b|(?:per|as per) (?:your|the user'?s?) (?:request|instructions))", line, re.I)
            if m and not st.startswith(("#!", "# -*-")):
                out.append(finding(path, n, "M15", "baja", "Comentario que cuenta el historial del cambio, no el porqué",
                                   "El historial va en git; el comentario explica por qué el código es así ahora", st[:90]))
            if EMOJI.search(line) and (st[:2] in ("//", "/*") or st.startswith("#") or st.startswith("*")
                                       or re.search(r"\b(?:console\.\w+|print|logger\.\w+|logging\.\w+)\(", line)):
                emoji_lines.append(n)
            if ext in (".ts", ".tsx", ".mts", ".cts") and re.search(r"^\s*\*\s*@(?:param|returns?)\s*\{", line):
                jsdoc_types += 1
            if js and st.startswith("/**"):
                block, j = [], i
                while j < len(lines) and j < i + 40:
                    block.append(lines[j])
                    if "*/" in lines[j]:
                        break
                    j += 1
                params = [re.sub(r"[\]=].*", "", p).lstrip("[").split(".")[0]
                          for p in re.findall(r"@param\s+(?:\{[^}]*\}\s*)?(\[?[\w.$]+)", "\n".join(block))]
                sig = "\n".join(lines[j + 1:j + 3])
                ms = re.search(r"(?:function\s*\*?\s*[\w$]*|[\w$]+\s*[:=]\s*(?:async\s*)?(?:function\s*)?|^\s*(?:export\s+)?(?:async\s+)?[\w$]+)\s*\(([^)]*)\)", sig, re.M)
                if params and ms and "{" not in ms.group(1) and "..." not in ms.group(1):
                    names = set(re.findall(r"([A-Za-z_$][\w$]*)\s*(?:[?:=,]|$)", ms.group(1).strip()))
                    for pname in params:
                        if pname and pname not in names:
                            out.append(finding(path, n, "M14", "media", f"JSDoc documenta «{pname}», que no está en la firma",
                                               "Actualiza o borra el comentario; eslint-plugin-jsdoc (check-param-names) lo vigila", pname))
            if py:
                m = re.match(r"\s*(?:async\s+)?def\s+(\w+)\s*\(([^)]*)\)", line)
                if m and i + 1 < len(lines):
                    md = PY_DOCSTRING_LINE.fullmatch(lines[i + 1].strip())
                    if md:
                        dw = _words(md.group(2)) - DOC_STOP
                        nw = _words(m.group(1).replace("_", " "))
                        if dw and dw <= nw | {"get", "set"}:
                            out.append(finding(path, n + 1, "M13", "baja", f"Docstring que solo repite el nombre de {m.group(1)}()",
                                               "Documenta lo que la firma no dice (unidades, errores, efectos) o quítalo", lines[i + 1].strip()[:80]))
                    params_src = m.group(2)
                    if "*" not in params_src:
                        sig_params = set(re.findall(r"(\w+)\s*(?:[:=,]|$)", params_src.strip())) | {"self", "cls"}
                        first = lines[i + 1].strip() if i + 1 < len(lines) else ""
                        q = first[:3] if first[:3] in ('"' * 3, "'" * 3) else (first[1:4] if first[1:4] in ('"' * 3, "'" * 3) else "")
                        body = ""
                        if q and first.count(q) < 2:
                            for k in range(i + 2, min(i + 60, len(lines))):
                                if q in lines[k]:
                                    body = "\n".join(lines[i + 1:k + 1])
                                    break
                        ma = re.search(r"\n\s*(?:Args|Arguments|Parameters|Parámetros)\s*:\s*\n(.*?)(?:\n\s*\n|\n\s*(?:Returns|Raises|Yields|Examples?)\s*:|\"\"\"|''')", body, re.S)
                        if ma:
                            for pm in re.finditer(r"^\s{2,}(\w+)\s*(?:\([^)]*\))?\s*:", ma.group(1), re.M):
                                if pm.group(1) not in sig_params:
                                    out.append(finding(path, n, "M14", "media", f"El docstring documenta «{pm.group(1)}», que no está en la firma",
                                                       "Actualiza o borra el docstring; ruff (D417) o darglint lo vigilan", pm.group(1)))
        if len(emoji_lines) >= 3:
            out.append(finding(path, emoji_lines[0], "M16", "baja", f"Emojis en {len(emoji_lines)} comentarios o logs",
                               "Comentarios y logs sobrios (logs estructurados, sin emojis)"))
        if jsdoc_types >= 3:
            out.append(finding(path, 1, "M13", "baja", f"JSDoc repite tipos que TypeScript ya declara ({jsdoc_types} veces)",
                               "Con TypeScript, @param sin {tipo}: documenta solo lo que el tipo no dice"))
    for root_path in roots:
        if os.path.isfile(root_path):
            continue
        for root, dirs, files in os.walk(root_path):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for f in files:
                if AGENT_REPORT.match(f):
                    out.append(finding(os.path.join(root, f), 0, "M12", "media", f"Informe de una sesión del agente en el repositorio ({f})",
                                       "El resumen va en la descripción del PR o en el commit; borra el archivo", f))
    return out


def _tf_blocks(text: str, rtype: str):
    """Devuelve (inicio, cuerpo) de cada bloque resource "rtype" de un fichero Terraform."""
    for m in re.finditer(r'resource\s+"' + rtype + r'"\s+"[\w-]+"\s*\{', text):
        depth, j = 1, m.end()
        while j < len(text) and depth:
            depth += {"{": 1, "}": -1}.get(text[j], 0)
            j += 1
        yield m.start(), text[m.end():j - 1]


def cost_checks(texts: dict[str, str]) -> list[dict]:
    """Coste en la nube (H17–H32)."""
    out = []
    tf = {p: t for p, t in texts.items() if p.endswith(".tf")}
    tf_all = "\n".join(tf.values())
    if tf:
        aws = re.search(r'provider\s+"aws"|resource\s+"aws_', tf_all)
        gcp = re.search(r'provider\s+"google"|resource\s+"google_', tf_all)
        first = next(iter(tf))
        if aws and "aws_budgets_budget" not in tf_all:
            out.append(finding(first, 0, "H19", "media", "Infraestructura de AWS sin presupuesto ni alertas de gasto",
                               "aws_budgets_budget con avisos al 50, 80 y 100 % (y Cost Anomaly Detection)"))
        if gcp and "google_billing_budget" not in tf_all:
            out.append(finding(first, 0, "H19", "media", "Infraestructura de Google Cloud sin presupuesto ni alertas de gasto",
                               "google_billing_budget con umbrales y notificaciones"))
        if aws and "default_tags" not in tf_all:
            for p, t in tf.items():
                untagged = [start for start, body in _tf_blocks(t, r"aws_(?:instance|db_instance|rds_cluster|s3_bucket|lambda_function|ecs_service|eks_cluster|nat_gateway|lb|elasticache_cluster)")
                            if not re.search(r"^\s*tags\s*=", body, re.M)]
                if untagged:
                    out.append(finding(p, line_of(t, untagged[0]), "H25", "baja", f"{len(untagged)} recursos sin etiquetas (no se sabe de quién son ni qué cuestan)",
                                       "default_tags en el provider (proyecto, entorno, responsable)"))
        for p, t in tf.items():
            for start, body in _tf_blocks(t, "aws_cloudwatch_log_group"):
                m = re.search(r"retention_in_days\s*=\s*(\d+)", body)
                if not m or m.group(1) == "0":
                    out.append(finding(p, line_of(t, start), "H22", "media", "Grupo de logs sin retención (se guarda y se paga para siempre)",
                                       "retention_in_days = 14 o 30 (más para auditoría, en almacenamiento barato)"))
            for start, body in _tf_blocks(t, "aws_s3_bucket_versioning"):
                if re.search(r'status\s*=\s*"Enabled"', body) and "noncurrent_version_expiration" not in tf_all:
                    out.append(finding(p, line_of(t, start), "H24", "media", "Bucket versionado sin borrar versiones antiguas (crece sin fin)",
                                       "aws_s3_bucket_lifecycle_configuration con noncurrent_version_expiration y abort_incomplete_multipart_upload"))
            for m in re.finditer(r'\b(instance_type|instance_class|node_type)\s*=\s*"(?:db\.|cache\.)?[a-z]+\d+[a-z]*\.(\d+)xlarge"', t):
                if int(m.group(2)) >= 4:
                    out.append(finding(p, line_of(t, m.start()), "H17", "baja", f"Instancia grande ({m.group(0).split('=')[1].strip()}): ¿medida con carga real?",
                                       "Empieza con el tamaño mínimo que aguante la carga y sube con métricas", m.group(0)))
            for m in re.finditer(r'resource\s+"aws_nat_gateway"', t):
                out.append(finding(p, line_of(t, m.start()), "H26", "baja", "NAT Gateway (coste fijo por hora y por GB procesado)",
                                   "VPC endpoints para S3/DynamoDB, uno solo fuera de producción, o subred pública con security groups"))
            for m in re.finditer(r"\b(max_size|max_capacity|maximum_capacity|max_instance_count|max_replicas)\s*=\s*(\d+)", t):
                if int(m.group(2)) >= 50:
                    out.append(finding(p, line_of(t, m.start()), "H18", "baja", f"Escalado hasta {m.group(2)} instancias",
                                       "Máximo que puedas pagar en el peor caso, con alerta al acercarse", m.group(0)))
            for m in re.finditer(r"\btimeout\s*=\s*(\d+)", t):
                if int(m.group(1)) >= 600 and "aws_lambda_function" in t[max(0, m.start() - 1500):m.start()]:
                    out.append(finding(p, line_of(t, m.start()), "H21", "baja", f"Función con timeout de {m.group(1)} s",
                                       "Funciones cortas; lo largo a una cola o a un contenedor", m.group(0)))
    for path, text in texts.items():
        name = os.path.basename(path)
        norm = path.replace("\\", "/")
        if name == "vercel.json" or name.startswith("serverless."):
            for m in re.finditer(r'"schedule"\s*:\s*"(\*|\*/1) \* \* \* \*"|\brate\(\s*1\s+minute\s*\)|schedule:\s*["\']?(?:\*|\*/1) \* \* \* \*', text):
                out.append(finding(path, line_of(text, m.start()), "H21", "media", "Tarea programada cada minuto (¿para mantener la función caliente?)",
                                   "Intervalo mayor; si la latencia en frío importa, provisioned concurrency o un servidor", m.group(0)))
            for m in re.finditer(r'"maxDuration"\s*:\s*(\d+)|\btimeout:\s*(\d+)', text):
                v = int(m.group(1) or m.group(2))
                if v >= 600:
                    out.append(finding(path, line_of(text, m.start()), "H21", "baja", f"Función con duración máxima de {v} s",
                                       "Funciones cortas; lo largo a una cola o a un contenedor", m.group(0)))
        if re.search(r"(?:^|/)\.env\.(?:production|prod)$|(?:^|/)(?:prod|production)\.(?:ya?ml|json|toml|ini)$", norm):
            m = re.search(r"(?im)^\s*\"?(?:LOG_LEVEL|LOGLEVEL|log_level|level)\"?\s*[:=]\s*[\"']?(?:debug|trace|verbose)\b", text)
            if m:
                out.append(finding(path, line_of(text, m.start()), "H22", "baja", "Nivel de log debug en producción (coste de ingesta)",
                                   "info en producción; debug solo temporal y acotado", m.group(0).strip()))
        if "/.github/workflows/" in "/" + norm and path.endswith((".yml", ".yaml")):
            on_push = re.search(r"(?m)^on:\s*(?:\[?\s*push\b|\n\s+push:\s*$)", text)
            if on_push and "concurrency" not in text and not re.search(r"(?m)^\s+push:\s*\n\s+branches", text):
                out.append(finding(path, line_of(text, on_push.start()), "H27", "baja", "Workflow en cada push a cualquier rama y sin cancelar ejecuciones anteriores",
                                   "concurrency: { group: ${{ github.workflow }}-${{ github.ref }}, cancel-in-progress: true } y filtro de ramas"))
            for m in re.finditer(r"runs-on:\s*[\"']?[\w-]*(?:\d+-cores|xlarge|-large\b|\d{2,}vcpu)", text):
                out.append(finding(path, line_of(text, m.start()), "H27", "baja", "Runner grande (se paga por minuto)",
                                   "Runners grandes solo para los trabajos pesados", m.group(0)))
            if re.search(r"uses:\s*actions/setup-(?:node|python)@", text) and re.search(r"\b(?:npm ci|npm install|pnpm install|yarn install|pip install)\b", text) \
                    and not re.search(r"\bcache:|actions/cache@", text):
                m = re.search(r"uses:\s*actions/setup-(?:node|python)@", text)
                out.append(finding(path, line_of(text, m.start()), "H27", "baja", "Dependencias instaladas sin caché en cada ejecución",
                                   "cache: npm / pip en actions/setup-node o setup-python", m.group(0)))
    return out


def dead_code_checks(texts: dict[str, str]) -> list[dict]:
    count = word_counter(texts)
    out = []
    for path, text in texts.items():
        ext = os.path.splitext(path)[1].lower()
        if ext == ".py":
            out.extend(python_dead_code(path, text, count))
        elif ext in JS_EXTS:
            out.extend(js_dead_code(path, text, count))
        elif ext == ".php":
            out.extend(php_dead_code(path, text, count))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="Escáner de malas prácticas de código generado por IA")
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--json", action="store_true", help="salida JSON")
    ap.add_argument("--min", choices=list(SEV_ORDER), default="baja",
                    help="severidad mínima a mostrar")
    args = ap.parse_args()

    findings, texts = [], {}
    for f in iter_files(args.paths):
        res, text = scan_file(f)
        findings.extend(res)
        texts[f] = text
    front_texts = {k: v for k, v in texts.items() if is_front(k)}
    findings.extend(project_checks(front_texts))
    findings.extend(css_checks(front_texts))
    findings.extend(dead_code_checks(texts))
    findings.extend(legal_checks(texts))
    findings.extend(logic_checks(texts))
    findings.extend(perf_checks(texts))
    findings.extend(frontsec_checks(texts))
    findings.extend(a11y_checks(front_texts))
    findings.extend(seo_checks(texts))
    findings.extend(frontperf_checks(front_texts))
    findings.extend(frontest_checks(texts))
    findings.extend(llm_checks(texts))
    findings.extend(ts_arch_checks(texts))
    findings.extend(obs_checks(texts))
    findings.extend(deploy_checks(texts))
    findings.extend(integ_checks(texts))
    findings.extend(api_checks(texts))
    findings.extend(i18n_checks(texts))
    findings.extend(agents_checks(texts))
    findings.extend(db_checks(texts))
    findings.extend(auth_checks(texts))
    findings.extend(jobs_checks(texts))
    findings.extend(realtime_checks(texts))
    findings.extend(privacy_checks(texts))
    findings.extend(mobile_checks(texts, args.paths))
    findings.extend(docs_checks(texts, args.paths))
    findings.extend(cost_checks(texts))
    findings.extend(lockfile_checks(list(texts)))
    seen, unique = set(), []
    for x in findings:  # sin duplicados (S1: un solo aviso de secreto por línea)
        key = (x["file"], x["line"], x["id"]) + (() if x["id"] == "S1" else (x["msg"],))
        if key not in seen:
            seen.add(key)
            unique.append(x)
    findings = [x for x in unique if SEV_ORDER[x["sev"]] >= SEV_ORDER[args.min]]
    findings.sort(key=lambda x: (-SEV_ORDER[x["sev"]], x["file"], x["line"]))

    high = sum(1 for x in findings if x["sev"] == "alta")
    if args.json:
        print(json.dumps({"files": len(texts), "findings": findings,
                          "high": high}, ensure_ascii=False, indent=2))
    else:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
        if not findings:
            print(f"Sin hallazgos en {len(texts)} archivo(s).")
        for x in findings:
            loc = f"{x['file']}:{x['line']}" if x["line"] else x["file"]
            print(f"[{x['sev'].upper():5}] {x['id']:4} {loc}")
            print(f"        {x['msg']}" + (f"  →  {x['match']}" if x["match"] else ""))
            print(f"        Arreglo: {x['fix']}")
        if findings:
            by = {s: sum(1 for x in findings if x["sev"] == s) for s in SEV_ORDER}
            print(f"\n{len(findings)} hallazgo(s) en {len(texts)} archivo(s): "
                  f"{by['alta']} alta, {by['media']} media, {by['baja']} baja. "
                  "Son heurísticos: revisa cada uno.")
    return 1 if high else 0


if __name__ == "__main__":
    sys.exit(main())
