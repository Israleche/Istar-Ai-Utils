# Web Security Launch Checklist — 20 controles antes de lanzar

> **Fuente:** checklist viral de la comunidad, validado contra OWASP Top 10:2025/2026
> **Verificado:** 2026-09-04 · Usar con `/security-review` o auditoría manual antes de cada lanzamiento

## Los 20 controles

### Base de datos

| # | Control | Cómo |
|---|---------|------|
| 1 | **Clave pública DB fuera del cliente** | La DB nunca se conecta desde el frontend. Backend único con conexión server-side. Connection string solo en env del servidor |
| 2 | **Row-Level Security (RLS)** | Políticas a nivel de fila (Postgres RLS o equivalentes en ORM): cada usuario solo accede a SUS filas, no por confianza del frontend sino por policy en la DB |
| 3 | **Cifrado de datos en reposo** | Disco cifrado (LUKS/bitlocker en server) + columnas sensibles cifradas a nivel app (AES-256-GCM) si son PII/finanzas |
| 4 | **Hashea las contraseñas** | bcrypt/argon2id (nunca MD5/SHA plano). Cost factor >= 10. Nunca guardes la pregunta de seguridad en claro |

### Autenticación y acceso

| # | Control | Cómo |
|---|---------|------|
| 5 | **Fuerza la autenticación** | TODO endpoint que no sea login/health requiere sesión/token válido. Default-deny, no "página por página" |
| 6 | **Restringe acceso a los registros** | Logs sin PII/secrets, accesibles solo por SSH/admin. Nunca servidos por el web server. Rotación activa |
| 7 | **Protege las cookies** | `Secure` + `HttpOnly` + `SameSite=Lax/Strict` en TODAS. Sin expiraciones eternas (max 7-30d con refresh) |

### Entradas y consultas

| # | Control | Cómo |
|---|---------|------|
| 8 | **Parametrización de consultas** | Queries preparadas/ORM siempre. Prohibido concatenar strings SQL — ni "solo internamente" |
| 9 | **Valida entradas** | Allowlist + validación server-side de TODO input (body, query, headers, files). Zod/Pydantic. Longitud, tipo, formato, rango |
| 10 | **Escapa contenido del usuario** | Output encoding según contexto (HTML/JS/URL/attr). Framework auto-escape activo. `dangerouslySetInnerHTML`/`v-html` prohibidos sin sanitizar con DOMPurify |
| 11 | **Bloquea la manipulación de campos** | Mass-assignment: never `req.body` directo al modelo. DTOs/schemas con campos allowlist explícitos. Precios/roles/ids de owner SIEMPRE del servidor, nunca del cliente |

### Secretos y red

| # | Control | Cómo |
|---|---------|------|
| 12 | **Oculta claves API** | Server-side only. Nunca en el bundle frontend (var `VITE_/NEXT_PUBLIC_` = público). Proxy interno para APIs de terceros |
| 13 | **Elimina secretos de Git** | Nunca commiteados (git-secrets/gitleaks en pre-commit). Si se filtraron una vez: rotar YA, el historial es público para siempre |
| 14 | **Restringe archivos** | Uploads: allowlist de extensión + MIME real (magic bytes), tamaño máximo, fuera del webroot o bucket privado con URLs firmadas, nombre regenerado |
| 15 | **Limita API** | Rate limiting por IP+usuario (429), paginación forzada (max page size), timeouts en upstream, body size limit |

### Transporte y headers

| # | Control | Cómo |
|---|---------|------|
| 16 | **Cabeceras de seguridad** | CSP (nonce-based), `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, HSTS |
| 17 | **Fuerza HTTPS** | Redirect 301 + HSTS preload. Sin excepciones "solo para testing" en prod |
| 18 | **(del original: CORS restringido)** | `Access-Control-Allow-Origin` con origins explícitos, nunca `*` con credenciales |
| 19 | **(del original: dependencias auditadas)** | `npm audit`/pip-audit en CI, lockfile commiteado, alertas de dependabot activas |
| 20 | **(del original: backups + plan de respuesta)** | Backups automáticos probados (restore real, no asumido) + who-to-call y pasos de rotación documentados |

## Cómo usarlo con agentes

1. **Pre-launch**: pedí "audita el proyecto contra el security checklist de 20 controles" → `reviewer` o `security-auditor` verifica cada uno con evidencia `archivo:línea`.
2. **Por feature**: los controles 8-11 son por-feature (cada endpoint nuevo los necesita); el resto son por-release.
3. **El orden importa**: 1-4 (DB) y 12-13 (secrets) son los de mayor riesgo×esfuerzo si empezás de cero.

## Fuentes

- Checklist viral de la comunidad (20 items pre-launch)
- OWASP Top 10:2025/2026 (A01 Broken Access Control, A02 Cryptographic Failures, A03 Injection, A05 Security Misconfiguration)
- Masterra "Web Application Security Checklist 2026 (20 Controls)"
