# anti-bad-practice-ia

Skill para **Claude Code** y **OpenCode** que ayuda a diseñar y revisar webs y apps para que no parezcan hechas por IA («AI slop»).

Incluye:
- **Tendencias** de IA en el frontend (2026): vibe coding, generative UI, MCP, design-to-code, skills anti-slop.
- **Antipatrones** visuales, de estructura y funcionales (degradado morado, Inter en todo, hero + 3 tarjetas, `href="#"`, foco invisible…).
- **Buenas prácticas** que reemplazan cada antipatrón: tokens, tipografía, layout según el contenido, estados, accesibilidad WCAG 2.2 y Vercel Web Interface Guidelines.
- **Checklist** de revisión final.
- **Escáner** (`scan.py`, Python sin dependencias) que detecta los antipatrones en HTML, CSS, JSX/TSX, Vue, Svelte y Astro.

```
skills/anti-bad-practice-ia/
├── SKILL.md                     # flujo de trabajo + reglas rápidas
├── references/
│   ├── tendencias.md
│   ├── antipatrones.md
│   ├── buenas-practicas.md
│   ├── checklist.md
│   └── fuentes.md
└── scripts/scan.py
```

## Instalación

Clona el repo:

```bash
git clone https://github.com/leo317821-star/anti-bad-practice-ia.git
```

### Claude Code

Global (todos los proyectos):

```bash
# macOS / Linux
cp -r anti-bad-practice-ia/skills/anti-bad-practice-ia ~/.claude/skills/
```
```powershell
# Windows (PowerShell)
Copy-Item -Recurse anti-bad-practice-ia\skills\anti-bad-practice-ia "$HOME\.claude\skills\"
```

Solo un proyecto: copia la carpeta a `.claude/skills/anti-bad-practice-ia/` dentro del proyecto.

### OpenCode

OpenCode también lee `~/.claude/skills/`, así que con la instalación de Claude Code ya basta. Si prefieres su carpeta propia:

```bash
# macOS / Linux
cp -r anti-bad-practice-ia/skills/anti-bad-practice-ia ~/.config/opencode/skills/
```
```powershell
# Windows (PowerShell)
Copy-Item -Recurse anti-bad-practice-ia\skills\anti-bad-practice-ia "$HOME\.config\opencode\skills\"
```

Solo un proyecto: `.opencode/skills/anti-bad-practice-ia/`.

## Uso

La skill se activa sola al diseñar, rediseñar o revisar UI. También puedes pedirla: *«usa anti-bad-practice-ia para revisar esta landing»*.

Escáner (requiere Python 3.8+):

```bash
python skills/anti-bad-practice-ia/scripts/scan.py ./src           # informe legible
python skills/anti-bad-practice-ia/scripts/scan.py ./src --json    # JSON
python skills/anti-bad-practice-ia/scripts/scan.py ./src --min alta
```

Devuelve el código de salida `1` si encuentra hallazgos de severidad **alta**, así que puedes usarlo en CI. Las reglas son heurísticas: cada hallazgo es algo que revisar, no un error seguro.

## Fuentes

Investigación de diciembre de 2026 en Wikipedia, GitHub, Hacker News, DEV, Smashing Magazine, las guías de Vercel y W3C. Lista completa en [`references/fuentes.md`](skills/anti-bad-practice-ia/references/fuentes.md). Reddit no fue accesible durante la investigación.

## Licencia

MIT
