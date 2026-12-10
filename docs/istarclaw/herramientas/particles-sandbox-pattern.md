# Particles Simulator (Casberry) — patrón absorbido: prompts de sandbox WebGL

> **Fuente:** particles.casberry.in · app demo open-WebGL de Casberry India
> **Verificado:** 2026-09-04 · No instalable: es una web app, no una librería

## Qué es

Simulador 3D interactivo de 20,000+ partículas (Three.js/WebGL) con formation editor, export a Vanilla JS/React/Three.js/PLY/GLB/OBJ, y — lo valioso — un **prompt de ingeniería público** para que cualquier LLM (Gemini/Claude) genere funciones de movimiento de partículas que corren en su sandbox.

## El patrón absorbible: "function-body sandbox prompt"

Su prompt es un masterclass de restricción para generación de código hot-path (corre 20K veces por frame). Reglas que aplican a CUALQUIER generación de código de alto rendimiento o sandboxeado:

### 1. API mínima con variables write-only
El LLM solo recibe índices/objetos a mutar (`target.set(x,y,z)`, `color.setHSL(...)`), nunca crea el entorno. Reduces superficie de error y de inyección.

### 2. Zero garbage collection (hot path)
- Prohibido `new` dentro del loop (excepto one-off annotations)
- Prohibido alocar arrays/objetos por frame
- Reusar objetos provistos

### 3. Math over logic
- Evitar branching (`if/else`) en el hot loop
- Usar `Math.sin/cos/abs` para shaping — branchless es más rápido y estable

### 4. Stability lock
- Todo valor finito y real: nunca NaN/Infinity/undefined
- Guards contra división por cero
- Variables declaradas explícitamente (let/const) — ReferenceError = rechazo

### 5. Security validation por patrones prohibidos
Rechazo automático si el código contiene: `document`, `window`, `fetch`, `eval`, `Function(`, `import(`, `process`, `__proto__`, `globalThis`, `localStorage`, `setTimeout`... + dry-run obligatorio sin runtime errors antes de aceptar.

### 6. Formato de salida quirúrgico
"Return ONLY the function body. No markdown, no backticks, no explanations" — salida machine-parseable.

### 7. UI interactiva via API helper
`addControl(id, label, min, max, initial)` genera sliders en runtime → el LLM hace la visualización interactiva sin tocar el DOM.

## Dónde aplicar en Istar

- **Generación de código WebGL/shader/canvas** (portales con animaciones, demos de partículas como los de `portal/demos/`)
- **Cualquier prompt de sandbox execution** (el patrón de validación por patrones prohibidos + dry-run gate es lo que le falta al skill computer-use para evaluar código generado)
- **Hot loops en general** (data processing, streaming) — las 5 reglas de performance son universales
