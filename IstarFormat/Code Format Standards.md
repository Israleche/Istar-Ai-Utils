---
title: Istar Code Format Standards
description: Reglas de formato obligatorias. Leer antes de escribir cualquier código en este ecosistema.
version: 3.0.0
load-when: antes de escribir o modificar CUALQUIER código (.ps1, .md, .txt)
supersedes: versiones con wrapper PowerShell y rutas <projects dir>/Istar's Format Example
---

# Istar Code Format Standards

> **Todo el código generado DEBE seguir exactamente** el formato, estilo, estructura y
> patrones de los archivos de ejemplo de este repo. Detalle de rutas en `AGENTS.md` §1.

## Referencias obligatorias (leer antes de escribir código)

| # | Archivo | Propósito | Acción |
|---|---------|-----------|--------|
| 1 | `Proyectos-PS1-de-Ejemplo/Istar-Pack.ps1` | **Referencia principal de estilo** PowerShell (implementación real, ~2.150 líneas) | ESTUDIAR como referencia de patrones. Catálogo de helpers en `Proyectos-PS1-de-Ejemplo/README.md`; contrato copiable en `ENCYCLOPEDIA_TUI.md` §12–§13. Para un script nuevo, ver la decisión de plantilla en `AGENTS.md` §2 |
| 2 | `ENCYCLOPEDIA_TUI.md` | Estándares de documentación y patrones TUI | LEER para reglas de presentación |
| 3 | `ABECEDARIO_ASCII.txt` | Estándares de texto y caracteres para banners | LEER primero si hay banner |
| 4 | `Proyectos-PS1-de-Ejemplo/Spicetify_Manager.ps1` | Segundo ejemplo real de TUI | ANALIZAR para patrones prácticos |
| 5 | `Proyectos-PS1-de-Ejemplo/` (carpeta) | Ejemplos adicionales | EXPLORAR según patrón necesario |

> Histórico: `Format Example.ps1` (template anterior) está extraviado desde la
> limpieza v2.0.0; la decisión de plantilla vigente está en `AGENTS.md` §2.

## Workflow obligatorio

### Fase 1 — Carga de contexto (antes de escribir código)

1. Lee `Istar-Pack.ps1` (al menos la cabeza, 60 líneas) → estructura base.
2. Lee `ENCYCLOPEDIA_TUI.md` (§ que toque) → reglas de presentación.
3. Lee `ABECEDARIO_ASCII.txt` (25 primeras líneas) → manejo de texto/caracteres.
4. Identifica los patrones comunes a TODOS los ejemplos.
5. Aplica esos patrones al código nuevo.

### Fase 2 — Extracción de patrones

De los archivos de referencia, extrae y aplica:

- ✅ Naming (variables, funciones, archivos)
- ✅ Organización y estructura del código
- ✅ Estilo de comentarios y documentación
- ✅ Formato (indentación 4 espacios, espaciado, longitud de línea)
- ✅ Patrones de error handling
- ✅ Organización de imports/dependencias
- ✅ Convenciones de header/footer
- ✅ Arte ASCII / formato visual (si aplica)
- ✅ Códigos de color / formato de terminal (si es TUI)
- ✅ Orden de secciones dentro del archivo

### Fase 3 — Generación (adherencia estricta)

**DO:**

- ✓ Imita la indentación de los ejemplos EXACTAMENTE
- ✓ Usa el mismo formato de comentarios (idioma, símbolos, posición)
- ✓ Sigue los patrones de naming de las referencias
- ✓ Replica las convenciones de header/estructura
- ✓ Aplica el mismo enfoque de error handling
- ✓ Usa idénticos patrones de espaciado/líneas en blanco
- ✓ Imita el estilo de llaves (misma línea vs nueva línea)
- ✓ Copia el formato de documentación con precisión

**DON'T:**

- ✗ Introducir naming nuevo no presente en los ejemplos
- ✗ Usar estilos de comentario distintos a las referencias
- ✗ Cambiar patrones de organización estructural
- ✗ Ignorar detalles de formato "porque son menores"
- ✗ Mezclar estilos de distintas fuentes
- ✗ Asumir que prácticas "estándar" prevalecen sobre estos ejemplos

## Pattern matching específico

### PowerShell (`.ps1`)

- Sigue la estructura de `Istar-Pack.ps1` exactamente.
- Imita el estilo de definición de funciones (`Verb-Noun` PascalCase).
- Replica el formato de declaración de parámetros (`[CmdletBinding()]`, `param()`).
- Usa el mismo formato de help/comment block (`<# .SYNOPSIS … #>`).
- Aplica patrones idénticos de error handling (`$ErrorActionPreference = 'Stop'`, `try/catch` explícito, nunca `catch {}` silencioso: en sondeos de capacidad de consola se comenta el motivo).
- Guarda siempre en **UTF-8 con BOM** (ver `AGENTS.md` §3).

### Documentación (`.md`)

- Sigue el formato de `ENCYCLOPEDIA_TUI.md`.
- Misma jerarquía de headings, tablas y listas.
- Mismo estilo de links/referencias y bloques de código.

### Texto/ASCII (`.txt`)

- Sigue el uso de caracteres de `ABECEDARIO_ASCII.txt`.
- Mismas convenciones de ancho de línea, separadores y whitespace.

## Quality Checklist (auto-validación)

Antes de presentar cualquier código, verifica:

- [ ] **Structure Match:** ¿la organización coincide con los ejemplos?
- [ ] **Naming Consistent:** ¿variables/funciones siguen los patrones?
- [ ] **Formatting Exact:** ¿indentación, espaciado y llaves coinciden?
- [ ] **Comments Style:** ¿mismo formato, idioma y posición?
- [ ] **Headers/Footers:** ¿mismos bloques de metadata?
- [ ] **Error Handling:** ¿mismo `try/catch` que `Istar-Pack.ps1`?
- [ ] **Documentation:** ¿cumple `ENCYCLOPEDIA_TUI.md`?
- [ ] **Character Set:** ¿respeta `ABECEDARIO_ASCII.txt`?

## Orden de prioridad (ante conflictos)

1. **Archivos de ejemplo de este repo** ← SIEMPRE GANA
2. `AGENTS.md` de este repo (o `.kilorules` legacy)
3. Convenciones del lenguaje/framework
4. Best-practices genéricas

**Los ejemplos de este repo PREVALECEN sobre todo lo demás.**
