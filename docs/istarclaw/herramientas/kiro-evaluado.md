# Kiro / Kiro Crew (AWS) — evaluado, no instalado

> **Verificado:** 2026-09-04 · kiro.dev · Kiro Crew: github.com/kirodotdev/KiroCrew (3.6K⭐, Apache 2.0)

## Qué es

Kiro = suite agéntica de AWS (IDE basado en Code OSS + CLI + Web + mobile). **Kiro Crew** = workspace open source persistente que self-improves: Gateway con sesiones ACP (via `kiro-cli`), memoria durable, lessons que cambian comportamiento futuro, skills auto-sintetizadas de patrones, cron jobs unattended, subagents, y canales de mensajería (Slack/Discord/Telegram). Requiere login Kiro (AWS Builder ID) para modelos; créditos por uso.

## Decisión: NO instalar

Misma regla que Agent TARS: es **otro agente duplicado** — no expone tool calls a OpenCode. Nuestro stack ya cubre lo suyo:
- Persistent memory + durable lessons → `memory/` + write gates + failures_log
- Self-evolving skills → `skill-creator` (mismo trigger: patrón 3+ veces)
- Scheduled work → Windows Task Scheduler / cron
- Subagents → flota nativa de OpenCode con fallback chains
- Modelos → requiere créditos Kiro (pagos) vs nuestros free tiers

## Patrones ABSORBIDOS (lo que sí mejoró OpenCode)

1. **Property-based testing → skill `test-engineer` actualizada**: tests que assertean invariantes (unicidad, idempotencia, round-trips, bounds) sobre TODOS los inputs en vez de ejemplos sueltos — atrapan bugs que los unit tests de ejemplos no ven. Casos edge obligatorios: vacío, cero, máximo, negativo, unicode, duplicados.
2. **Spec-driven development con automated reasoning**: Kiro valida specs buscando contradicciones ANTES de codificar — ya cubierto por `/spec` + `grill-me` (nuestro flujo interview→SPEC.md→implementación).
3. **Correction → durable lesson**: formalizado — cada corrección del usuario en `memory/` con write gates (ya operaba así).

## Cuándo reconsiderar

- Si se quiere orquestación multi-dispositivo/multi-sesión unattended 24/7 con dashboard (Kiro Crew Gateway + cron + messaging channels es superior a cron+scripts manual).
- IDE Kiro para property-based testing GUI integrado (de pago, créditos).
