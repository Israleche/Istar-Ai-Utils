# Amoeba — IDE multiplayer para agentes (coordinación anti-colisión)

> **Fuente:** useamoeba.com · docs oficiales · © 2026, build 0.1.x (macOS/Windows)
> **Verificado:** 2026-09-03

## Qué es

El primer **IDE multiplayer AI-native**: un entorno de escritorio donde los agentes de TODO el equipo trabajan como un sistema coordinado en vez de a ciegas. **No corre inferencia ni cobra tokens** — detecta los CLIs que ya pagás (Claude Code, Codex por ahora) y los coordina con hooks. Local-first: nunca guarda credenciales de repo en sus servidores.

## El problema que resuelve

Agentes en paralelo trabajando ciegos se solapan: duplican trabajo, colisionan en código, y queman los tokens que iban a ahorrar. Es EL problema del multi-agente en 2026.

## Features clave

| Feature | Qué hace |
|---------|----------|
| **Live sessions con lanes** | Cada persona (y su agente) tiene una columna propia sobre la MISMA branch; todo streamea en vivo |
| **Session = branch + worktree** | Cada sesión arranca en su propio worktree git — el checkout principal jamás se toca (mismo patrón que ya usamos en OpenCode/Claude Code) |
| **Mission Control** | Board central: qué corre, de quién es, qué archivos está tocando ahora |
| **Prevención de colisiones** | Antes de empezar, el agente ve el estado del equipo: quién trabaja, en qué, qué archivos. Tarea ya cubierta → se detiene, muestra el progreso ajeno y ofrece: unirse o tomar solo pasos **provably unstarted** |
| **Splits seguros automáticos** | Divisiones demostrablemente seguras se hacen solas con aviso pasivo; lo empezado/asignado **siempre pregunta primero**. Nada se duplica silenciosamente |
| **Plans con owners** | Un plan por sesión, cada paso con dueño y estado visibles — el progreso viene del plan, nunca de una adivinanza |
| **Shared Brain** | El contexto del proyecto sigue al trabajo entre sesiones (memoria compartida del equipo) |
| **Handoffs** | El trabajo continúa, no reinicia: el que toma recibe la branch al último sync + plan con estados + memorias frescas |
| **Comentarios anclados** | Sobre línea/diff hunk/transcript; pueden convertirse en plan step o prompt de agente |

## Relación con el stack Istar

- **No reemplaza OpenCode**: es una capa de coordinación visual sobre CLIs existentes (hoy Claude Code y Codex; OpenCode no está soportado aún — seguir el changelog).
- **El patrón absorbible ya está integrado en IstarCode.md** (sección "Collision-avoidance protocol"): partición de ownership de archivos por prompt, out-of-scope = reportar no hacer, dedupe antes de lanzar, pasos con dueño, splits seguros automáticos / lo empezado pregunta.
- Complementa el concepto `dibs`/TTL file claims (claims de archivos en el git common dir) para cuando corramos múltiples instancias OpenCode en paralelo.

## Cuándo usarlo

- Equipos (2+) con agentes sobre el mismo repo — es su caso de uso nativo.
- Solo (1 persona): el valor se reduce al board + worktrees, que OpenCode ya cubre con subagentes + worktrees.

## Estado

Early (0.1.x), Discord como comunidad, team pilots vía contacto. Vigilar: soporte OpenCode como provider sería el punto de integración natural con nuestro stack.
