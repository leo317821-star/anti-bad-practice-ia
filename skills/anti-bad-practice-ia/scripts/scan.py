#!/usr/bin/env python3
"""Escáner de antipatrones de diseño "AI slop" (skill anti-bad-practice-ia).

Busca en archivos de frontend señales típicas de UI generada por IA y
problemas funcionales. Es heurístico: un hallazgo es una pista para revisar,
no un error seguro. Solo usa la librería estándar.

Uso:
    python scan.py <ruta> [<ruta> ...] [--json] [--min alta|media|baja]

Código de salida: 1 si hay hallazgos de severidad alta, 0 en otro caso.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import dataclass, asdict

EXTS = {".html", ".htm", ".css", ".scss", ".sass", ".less", ".js", ".jsx",
        ".ts", ".tsx", ".vue", ".svelte", ".astro", ".mdx"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", ".nuxt",
             ".svelte-kit", ".astro", "out", "coverage", ".turbo", ".vercel",
             "vendor", ".cache"}
SEV_ORDER = {"baja": 0, "media": 1, "alta": 2}

PURPLE_HEX = r"#(?:7c3aed|8b5cf6|a855f7|9333ea|6366f1|4f46e5|6d28d9|a78bfa|c084fc|818cf8)\b"


@dataclass
class Rule:
    id: str
    sev: str
    msg: str
    fix: str
    pattern: re.Pattern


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
]

EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿⭐✨]")
EMOJI_CTX = re.compile(r"<(?:button|h[1-6]|li|span|div|a)\b[^>]*>[^<]*" + EMOJI.pattern
                       + r"|icon\s*[:=]\s*[\"'`]?" + EMOJI.pattern)


def iter_files(paths: list[str]):
    for p in paths:
        if os.path.isfile(p):
            yield p
            continue
        for root, dirs, files in os.walk(p):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for f in files:
                if os.path.splitext(f)[1].lower() in EXTS:
                    yield os.path.join(root, f)


def scan_file(path: str) -> tuple[list[dict], str]:
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    except OSError:
        return [], ""
    out = []
    for n, line in enumerate(text.splitlines(), 1):
        for rule in LINE_RULES:
            m = rule.pattern.search(line)
            if not m:
                continue
            # F4: si hay focus-visible en la misma línea, no es problema
            if rule.id == "F4" and "focus-visible" in line:
                continue
            out.append({"file": path, "line": n, "id": rule.id, "sev": rule.sev,
                        "msg": rule.msg, "fix": rule.fix,
                        "match": m.group(0)[:80]})
        if EMOJI_CTX.search(line):
            out.append({"file": path, "line": n, "id": "V8", "sev": "media",
                        "msg": "Emoji usado como icono",
                        "fix": "Un set de iconos (Lucide/Phosphor) + texto",
                        "match": line.strip()[:80]})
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
    cards3 = len(re.findall(r"\bgrid-cols-3\b", joined))
    if cards3 >= 3:
        out.append({"file": "(proyecto)", "line": 0, "id": "E1", "sev": "baja",
                    "msg": f"grid-cols-3 aparece {cards3} veces (¿hero + 3 tarjetas por inercia?)",
                    "fix": "Elige layout según contenido: bento, filas editoriales, alternado",
                    "match": ""})
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="Escáner de antipatrones AI slop")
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
    findings.extend(project_checks(texts))
    findings = [x for x in findings if SEV_ORDER[x["sev"]] >= SEV_ORDER[args.min]]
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
