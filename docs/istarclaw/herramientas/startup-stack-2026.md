# Startup Stack $21/mo — validado y adaptado a Istar (2026)

> **Fuente:** checklist viral de la comunidad + validación contra guías 2026 (MakerKit, Kanopy Labs, BuildThisNow)
> **Verificado:** 2026-09-04

## El stack validado

| Capa | Herramienta | Free tier real | Istar extra |
|------|-------------|----------------|-------------|
| **Coding** | Claude $20/mo (o OpenCode $0 con GLM Plan/NIM/Zen/Freebuff) | Claude Pro sí es $20 | **OpenCode con nuestra flota = $0** con los mismos modelos vía free tiers |
| **Backend/DB** | Supabase (Postgres + Auth + Storage + Realtime) | 500MB DB, 2 projects, 50K MAU | RLS nativo (control #2 del security checklist) + pgvector si necesitas vector DB → **elimina la necesidad de Pinecone** |
| **Deploy** | Vercel | Hobby free (no comercial), Pro $20 | Alternativa: Cloudflare Pages (comercial OK en free) o Netlify |
| **Dominio** | Namecheap ~$12/yr | - | OK, o Cloudflare Registrar al costo |
| **Pagos** | Stripe | 2.9% + $0.30 por transacción (sin fix) | Estándar indiscutido |
| **Version control** | GitHub | Free ilimitado | Ya integrado (gh CLI + MCP github) |
| **Emails** | Resend | 3,000 emails/mes, 100/día | OK. Alternativa: Brevo 300/día |
| **Auth** | Clerk | 10K MAU free | Alternativa sin lock-in: **Better Auth** (open source) o Supabase Auth si ya usás Supabase |
| **DNS/CDN** | Cloudflare | Free ilimitado | ✅ Ya integrado (MCP cloudflare deshabilitado pero key disponible) |
| **Analytics** | PostHog | 1M eventos/mes + session recording + feature flags + A/B | El mejor free tier de analytics, confirma la comunidad |
| **Error tracking** | Sentry | 5K errors/mes | OK |
| **Redis** | Upstash | 10K commands/día | Para rate limiting y caching (control #15 del checklist) |
| ~~**Vector DB**~~ | ~~Pinecone~~ | ~~Free tier elimado en 2024~~ | **pgvector en Supabase** — un servicio menos, misma función |

## Correcciones al checklist viral (verificado 2026-09)

1. **Pinecone free ya no existe** (lo eliminaron) → usar **pgvector dentro de Supabase** = un servicio menos que mantener.
2. **Vercel Hobby no permite uso comercial** — si la startup genera revenue, necesitás Pro $20/mes o migrar a Cloudflare Pages (comercial permitido en free).
3. **Clerk vs Better Auth**: Clerk es más rápido de integrar pero vendor lock-in; Better Auth (open source) corre en tu propio Supabase sin límite de MAU.

## Versión Istar del stack ($0-12/mo)

```
Coding:     OpenCode (GLM Plan Lite $6/mo + NIM/Zen/OR free fallbacks)
Backend:    Supabase (DB + RLS + Auth + Storage + pgvector)
Deploy:     Cloudflare Pages (free comercial OK)
Dominio:    Namecheap/Cloudflare ~$12/yr
Pagos:      Stripe
Git:        GitHub (gh CLI + MCP)
Emails:     Resend 3K/mes
Auth:       Supabase Auth (sin Clerk = sin lock-in extra)
DNS/CDN:    Cloudflare
Analytics:  PostHog 1M eventos
Errors:     Sentry 5K/mes
Cache:      Upstash Redis 10K/día
Security:   Strix + web-security-checklist (20 controles)
```

**Total: $0/mes hasta el dominio ($12/año).** El único pago real es si querés Claude suscripción — pero OpenCode con GLM Plan Lite + fallbacks lo reemplaza.

## Cuándo pagar

- **GLM Plan Lite $6/mo**: si los free tiers (2000 créditos/5h) quedan cortos → tu key Lite ya está en auth.json
- **Vercel Pro $20/mo**: solo cuando haya revenue que exija features Pro (analytics avanzado, SLA)
- **PostHog paid**: solo >1M eventos/mes (mucho tráfico)
- **Regla**: no pagues hasta tener usuarios reales que justifiquen el límite superado

## Integración con el security checklist

El stack cubre nativamente 7 de los 20 controles:
- #1 DB fuera del cliente → Supabase server-side ✓
- #2 RLS → Supabase policies ✓
- #4 Hash passwords → Supabase Auth (bcrypt) ✓
- #12 Oculta claves → env vars server-side ✓
- #15 Limita API → Upstash rate limiting ✓
- #16-17 Headers + HTTPS → Cloudflare/Vercel defaults ✓
- #19 Deps auditadas → GitHub dependabot ✓

Los 13 restantes son por-feature (queries parametrizadas, validación, escape, mass-assignment) → los cubre la skill `security-auditor` + Strix.
