---
name: council
description: 'Query multiple AI models in parallel (OpenRouter free: nemotron, laguna, glm-5.2, gemma) and synthesize consensus and divergence. Use for architecture decisions, stalled debugging, security decisions or plans to stress-test, or framework choices, when a single model bias may mislead. Do not use for trivial questions (it costs four calls). Repo: claude-council (hex, MIT).'
---

# Council — multi-model second opinions

Varios modelos responden la misma pregunta en paralelo; la síntesis separa **en qué coinciden** de **dónde divergen** (y cuando coinciden todos, nombra la suposición en la que descansa el acuerdo).

## Invocación (CRÍTICO: Git Bash por ruta completa)

`bash` en PATH apunta al lanzador WSL roto (`C:\WINDOWS\system32\bash.exe`). SIEMPRE usar Git Bash directo:

```powershell
$env:OPENROUTER_API_KEY = [Environment]::GetEnvironmentVariable("OPENROUTER_API_KEY","User")
$env:OPENROUTER_MODELS = [Environment]::GetEnvironmentVariable("OPENROUTER_MODELS","User")
$env:COUNCIL_PROVIDERS = [Environment]::GetEnvironmentVariable("COUNCIL_PROVIDERS","User")
if (-not $env:CLAUDE_COUNCIL_DIR) {   # nunca asumir la ruta: localizar el clone en el workspace
  $env:CLAUDE_COUNCIL_DIR = (Get-ChildItem . -Directory -Filter claude-council -Recurse -Depth 2 |
    Select-Object -First 1).FullName
}
Set-Location $env:CLAUDE_COUNCIL_DIR
& "C:\Program Files\Git\bin\bash.exe" scripts/query-council.sh [FLAGS] "pregunta"
```

Roster actual (4 seats OpenRouter free): nemotron-3-super-120b, laguna-s-2.1, glm-5.2, gemma-4-31b.

## Flags útiles

```bash
--quiet                              # solo síntesis, sin respuestas individuales
--providers=openrouter-2             # un solo seat (evita rate-limit del free tier)
--roles=security,performance         # lentes por proveedor (security/devil/simplicity/...)
--roles=balanced                     # preset: security+performance+maintainability
--debate                             # 2 rondas: responden, luego se refutan entre sí
--file=src/auth.ts                   # adjunta archivo al contexto (máx 5, ~10K tokens)
--output=docs/decision.md            # exporta síntesis a markdown (ADRs!)
--async + result <job-id>            # background para queries largas
--no-cache                           # fuerza respuestas frescas
```

## Síntesis (qué separar, nunca promediar)

1. **Consenso**: qué afirman varios seats de forma independiente. Si todos coinciden, nombra la suposición compartida sobre la que descansa el acuerdo.
2. **Divergencia**: dónde discrepan y por qué (evidencia distinta, supuesto distinto o valores distintos).
3. **Señal única**: el punto que levantó un solo seat y los demás no refutaron; suele ser el blind spot.
4. **Blind spot del grupo**: steelman de lo que nadie dijo + premortem ("si esto falla en 6 meses, ¿por qué?").
5. **Recomendación**: una opción, sus tradeoffs y el trigger que la revertiría.

Los seats responden en paralelo y sin verse: la primera ronda no se contamina. Con `--debate`, máximo 2 rondas: más rondas tienden a uniformar las respuestas sin mejorar la decisión. Si el consenso aparece demasiado rápido, sospecha sycophancy antes que acierto.

## Reglas

- **Free tier = rate limits**: las 4 llamadas paralelas pueden dar 429 upstream. Si falla, reintentar con `--providers=` de a uno o esperar 30s.
- Decisiones grandes: `--debate --roles=balanced --output=docs/adr-XXX.md` (ADR documentado).
- Debugging estancado (3+ intentos fallidos): council con el error + contexto mínimo.
- NUNCA para preguntas triviales o lookups (usa el modelo primario).
- Cache: 1h por defecto (prompt+provider+model+role). `--no-cache` para forzar.
