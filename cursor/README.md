# Cursor rules

Project rules for Cursor (`.mdc` files).

| Rule | Description |
|------|-------------|
| `turkish-nouns-fa.mdc` | Turkish noun declension for Persian speakers — use the bundled engine, never guess a form. |

## Install

### Cursor

Copy the `.mdc` files into your project's `.cursor/rules/` directory
(or your global Cursor rules folder) and restart Cursor.

### Windsurf

Windsurf uses the same `.mdc` format. Copy the `.mdc` files into
your project's `.windsurf/rules/` directory and restart Windsurf.

### Cline

Cline reads plain Markdown rule files from `.clinerules/`. Copy the
content of the `.mdc` file (everything after the frontmatter) into
`.clinerules/turkish-nouns-fa.md` in your project.

### Continue

Continue reads Markdown rule files from `.continue/rules/`. Copy the
content of the `.mdc` file (everything after the frontmatter) into
`.continue/rules/turkish-nouns-fa.md` in your project.

### Claude Code / Claude.ai

Use the skill itself, not the rule file: copy
`skills/turkish-nouns-fa/` into `~/.claude/skills/` (Claude Code),
or upload `dist/turkish-nouns-fa-skill.zip` in Claude.ai
(Settings → Capabilities → Skills → Upload skill).
