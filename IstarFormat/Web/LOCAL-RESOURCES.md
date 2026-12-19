---
title: Local Web Resources — Inventory and Provenance
description: What is reusable locally, where it lives, and what not to copy blindly.
---

# Local Web Resources — Inventory and Provenance

Inventory based on local files inspected on 2026-11-26. This is a curation map,
not a claim that every source project is safe or ready to publish.
Paths are relative to this directory (the `Web` folder); `<projects dir>`, `<config dir>` and
`<IstarClaw repo>` stand for external checkouts or configuration.

## In Istar Format

| Resource | Path | Provides | Notes |
|---|---|---|---|
| Web decision/UX encyclopedia | `../ENCYCLOPEDIA_WEB.md` | 17 sections: rendering and stack decisions, frontend/toolchain, UX, frameworks, API/data/auth/security, deploy/operations, tests, and quality | Read by section. External APIs and versions still need current upstream verification. |
| Quick web recipes | `../Stack-Web.md` | Short frontend, backend, data, auth, deploy guidance | Companion, not a substitute for current docs. |
| Design and stack index | `../DESIGN_STACKS.md` | Skill routing and 22 stack-specific UI datasets | Local, searchable data lives in `../../Archive/IstarFormat-Skills-frozen-2026/ui-ux-pro-max/data/`. |
| Design and UI skills | `../../Archive/IstarFormat-Skills-frozen-2026/` | 20 frozen local skill folders: design intelligence, brand, design systems, implementation, motion, components, React performance, presentations | `../../Archive/IstarFormat-Skills-frozen-2026/README.md` is the selection index. |
| HTML presentation reference | `../../Archive/IstarFormat-Skills-frozen-2026/slides/references/html-template.md` | HTML/CSS/JS slide structure and Chart.js patterns | The same template is mirrored at `../../Archive/IstarFormat-Skills-frozen-2026/design/references/slides-html-template.md`; both remain for their self-contained skills. |
| Token starter | `../../Archive/IstarFormat-Skills-frozen-2026/design-system/templates/design-tokens-starter.json` | Primitive/semantic/component token model | A generator starter, not an IstarCloud theme. |
| Runnable/static examples | `../Proyectos-Web-de-Ejemplo/` | Static tokens/components, accessible slide deck, Vite app, Astro blog, and agent-oriented blog generator | The first two need no install; the imported projects require dependencies. See each `ISTAR-README.md` and review third-party assets. |
| Host tools | `MCP-TOOLS.md` | Context7, web research, browser, and Playwright workflow | Host-provided only; no credentials or server configuration are included. |

## Downloaded upstream projects

Each snapshot includes its upstream MIT `LICENSE` and original project files.
Pinned commits and setup steps are recorded in the project's `ISTAR-README.md`.
They are local learning references, not security-certified production starters.

| Project | Source snapshot | What it adds | Caveat |
|---|---|---|---|
| Vite Vanilla TypeScript | [`../Proyectos-Web-de-Ejemplo/Vite-Vanilla-TypeScript/`](../Proyectos-Web-de-Ejemplo/Vite-Vanilla-TypeScript/ISTAR-README.md), `vitejs/vite` `86bf3067e8fcaea2ad6226bb77adc72fbb2ab95a` | Small typed baseline, Vite dev/build/preview scripts | Requires a current Node runtime and package install; `.gitignore` is normalized from the create-vite `_gitignore` template file. |
| Astro Blog Starter | [`../Proyectos-Web-de-Ejemplo/Astro-Blog-Starter/`](../Proyectos-Web-de-Ejemplo/Astro-Blog-Starter/ISTAR-README.md), `withastro/astro` `4c72ca58f95c3f78fd51747a027184e711ba200e` | Official content-focused blog example with sample Markdown/MDX | `THIRD-PARTY-NOTICES.md` records the Bear Blog CSS MIT revision and Atkinson font OFL. Sample photo licenses remain unverified; replace/clear those before redistribution. |
| Let an Agent Build Your Blog | [`../Proyectos-Web-de-Ejemplo/Agent-Blog-Generator/`](../Proyectos-Web-de-Ejemplo/Agent-Blog-Generator/ISTAR-README.md), `trebaud/let-an-agent-build-your-blog` `f6324dcb4841e4f6844c1e5100c542f0aa81331b` | Full Bun/TypeScript static generator with content/core/site boundaries and agent customization prompts | Bun required; sample uses an external stylesheet, can fetch theme archives, and includes large gallery previews. Local build not verified because the available Bun launcher failed to execute. |

### Isolated component reference

| Component | Source and license | Scope and limits |
|---|---|---|
| [Motion Primitives Animated Number](../Proyectos-Web-de-Ejemplo/Motion-Primitives-Animated-Number/ISTAR-README.md) | [`ibelick/motion-primitives`](https://github.com/ibelick/motion-primitives), commit `120f64f6ca60348e251f929e9c81f11ccbe45eda`; MIT [license and notice](../Proyectos-Web-de-Ejemplo/Motion-Primitives-Animated-Number/LICENCE.md) included | Isolated component, not runnable or tested. React, `motion/react`, and the consuming project's `@/lib/utils` / `cn` helper are required but not included; review their terms and accessibility. |

## Current external references and providers

Prefer normative standards and official product documentation over copied
snippets. These links were checked on 2026-11-26; re-check changing APIs,
versions, terms, and individual asset licenses at the point of use.

## Visual inspiration and reusable sources

### Research notes

| Study | Content and evidence limits |
|---|---|
| [Visual A](RESEARCH-VISUAL-A.md) | Ten website references based on supplied Chromium observations at one viewport; author did not independently repeat them, and responsive and motion coverage is limited. |
| [Visual B](RESEARCH-VISUAL-B.md) | Ten website references and original design directions based on supplied Edge notes; incomplete screenshots, limited mobile inspection, and no verified interactions or inspection date. |
| [Components and motion](RESEARCH-COMPONENTS.md) | Official component sources, integration boundaries, and reuse conditions; some fetches timed out and no live DOM, accessibility, or animation audit was performed. |
| [Galleries](RESEARCH-GALLERIES.md) | Gallery and template sources, evidence levels, and reuse boundaries; official public pages and indexed snippets, without a visual or interactive audit. |

Each study links its sources and distinguishes observed evidence from inference.
Sites and terms change: check individual code, media, component, and dependency
licenses before reuse. Visual references are not permission to copy assets or branding.

The following 40 references are external, not downloaded assets or prescribed
styles. Pick by product purpose and existing stack; examine accessibility,
responsive behavior, motion preferences, and performance before adapting an
idea. A public site, screenshot, or gallery listing is not permission to copy
branding, media, layout, or code.

### Product, studio, and portfolio inspiration

| Reference | Useful for |
|---|---|
| [Linear](https://linear.app/) | Product UI and SaaS positioning |
| [Lusion](https://lusion.co/) | Immersive digital experiences |
| [Stripe](https://stripe.com/) | Product storytelling and developer-facing marketing |
| [Apple](https://www.apple.com/) | Product presentation and interaction details |
| [Bruno Simon](https://bruno-simon.com/) | Interactive portfolio and 3D exploration |
| [Active Theory](https://activetheory.net/) | Experiential and interactive campaigns |
| [Basement](https://basement.studio/) | Creative studio identity and project presentation |
| [Vercel](https://vercel.com/) | Developer product and platform marketing |
| [Raycast](https://www.raycast.com/) | Productivity product presentation and interaction |
| [Darkroom](https://darkroom.engineering/) | Creative engineering and motion |
| [Dennis Snellenberg](https://dennissnellenberg.com/) | Portfolio structure and transitions |
| [Dogstudio](https://dogstudio.co/) | Studio work and immersive storytelling |
| [Attio](https://attio.com/) | CRM product and SaaS presentation |
| [Resend](https://resend.com/) | Developer tool and product communication |
| [Locomotive](https://locomotive.ca/) | Studio projects and interactive storytelling |
| [Figma](https://www.figma.com/) | Collaboration product and design communication |
| [Rive](https://rive.app/) | Interactive animation examples and tooling |
| [Instrument](https://www.instrument.com/) | Agency case studies and digital experiences |
| [Cosmos](https://www.cosmos.so/) | Visual discovery and moodboards; inspect original creators' rights |
| [Framer](https://www.framer.com/) | Site creation and presentation patterns |

### Galleries and template discovery

| Reference | Application | Reuse boundary |
|---|---|---|
| [Awwwards — recent websites](https://www.awwwards.com/websites/) | Recent award and nominee discovery | Gallery entries are inspiration, not a license for their contents. |
| [Recent](https://recent.design/) | Curated website inspiration; [project information](https://recent.design/info) | Inspect original sites and rights; gallery access does not grant reuse. |
| [Mobbin](https://mobbin.com/) | Product flows and UI research | Screenshots and product assets remain subject to their owners' rights and platform terms. |
| [Land-book](https://land-book.com/) | Landing-page composition | Review original site rights; do not copy assets. |
| [Lapa Ninja](https://www.lapa.ninja/) | Landing-page and marketing references | Review original site rights; do not copy assets. |
| [Vercel Templates](https://vercel.com/templates) | Discover runnable starters | Check each template repository's license, dependencies, media, and deployment requirements. |
| [Framer Marketplace](https://www.framer.com/marketplace/) | Framer templates and assets | Each listing has its own terms, price, and asset rights; check before use. |
| [Webflow](https://webflow.com/) | Site platform and template discovery | Platform terms and each template's license, price, and included assets must be reviewed separately. |

### Components, motion, and creative development

| Reference | Application | Reuse boundary |
|---|---|---|
| [21st](https://21st.dev/) | Community UI component discovery | Verify each component's authorship, license, dependencies, and distribution terms. |
| [React Bits](https://www.reactbits.dev/) | Animated React components and effects | [MIT + Commons Clause](https://github.com/DavidHDev/react-bits/blob/main/LICENSE.md): inspect restrictions on redistribution, sale, ports, and tool exports; retain notices and check third-party assets. |
| [Aceternity UI](https://ui.aceternity.com/) | Visual components and effects | Check [license](https://ui.aceternity.com/licence) and the specific free or paid item; do not assume all offerings share terms. |
| [Magic UI](https://magicui.design/) | Components and animated marketing elements | Review the chosen component, paid offerings, repository license, and bundled assets separately. |
| [Codrops](https://tympanus.net/codrops/) | Creative coding tutorials and demos | [Licensing](https://tympanus.net/codrops/licensing/): downloadable demos are generally MIT unless otherwise stated; design freebies restrict redistribution and sale of the item or derivatives. Check each demo and third-party media. |
| [shadcn/ui](https://ui.shadcn.com/) | UI primitives and copy-in components | Review the selected source, license, dependencies, and any registry item separately. |
| [Motion](https://motion.dev/) | Interaction and animation library | Check library and individual feature terms; Motion+ is separate. |
| [Skiper UI](https://skiper-ui.com/) | Expressive UI components | Check [quick start](https://skiper-ui.com/docs/quick-start), including free-component attribution, and the selected free or premium item's current terms. |
| [Motion Primitives](https://motion-primitives.com/) | Animated interface primitives | Verify component/repository license and any separate dependencies or assets. |
| [Animate UI](https://animate-ui.com/) | Animated UI primitives | [MIT + Commons Clause](https://github.com/imskyleen/animate-ui/blob/main/LICENSE.md) restricts sale or redistribution of original components; retain notices and review the exact terms. |
| [Uiverse](https://uiverse.io/) | Community UI elements | Check each author's item, license, dependencies, and provenance before reuse. |
| [Tailwind Plus](https://tailwindcss.com/plus) | Component and template catalog | Paid/free access and license vary by offering; the checked URL redirected to login. Review applicable terms and assets. |

Prices, availability, licenses, and account requirements can change. Before
copying any source, verify its current license and compatibility with the intended
distribution, keep required notices, and independently clear fonts, images,
logos, and other third-party assets. A site's HTTP success does not establish
that all pages, assets, or authenticated features are accessible.

## Official technical references

| Need | Official starting point | Selection / reuse rule |
|---|---|---|
| React framework vs build-tool choice | [React: Creating a React App](https://react.dev/learn/creating-a-react-app) and [Build a React App from Scratch](https://react.dev/learn/build-a-react-app-from-scratch) | React is a library, not a routing/deployment architecture. Use a framework by default for integrated app concerns; choose Vite/build-tool-only when its tradeoffs are intentional. |
| Alternative full-stack frontend frameworks | [React Router framework mode](https://reactrouter.com/start/framework/installation), [SvelteKit](https://svelte.dev/docs/kit), [Nuxt](https://nuxt.com/docs), [Vue](https://vuejs.org/guide/) | Existing team skill, routing/rendering model, adapter/runtime support, and migration cost matter more than a one-size-fits-all ranking. |
| Backend framework alternatives | [FastAPI](https://fastapi.tiangolo.com/), [Django](https://docs.djangoproject.com/), [NestJS](https://docs.nestjs.com/), [Spring Boot](https://docs.spring.io/spring-boot/), [Rails](https://guides.rubyonrails.org/), [Laravel](https://laravel.com/docs), [ASP.NET Core](https://learn.microsoft.com/aspnet/core/) | Select by team/runtime and product constraints; do not split a small product across languages without a service-boundary reason. |
| Runtime and dependency management | [Node.js](https://nodejs.org/en/about/previous-releases), [pnpm](https://pnpm.io/cli/install), [Bun](https://bun.sh/docs/pm/lockfile) | Follow the repo's runtime/package-manager declaration; commit one lockfile and use reproducible CI installs. Verify framework support before switching runtimes. |
| Language, CSS, and component delivery | [TypeScript](https://www.typescriptlang.org/docs/), [Tailwind CSS](https://tailwindcss.com/docs), [shadcn/ui](https://ui.shadcn.com/docs) | Static types do not validate runtime input. Keep one styling convention; understand whether a component source is copied into the app or installed as a dependency. |
| Client-side data synchronization | [TanStack Query](https://tanstack.com/query/latest/docs/framework/react/overview) | Add a query cache when cross-screen server-state freshness/invalidation needs it; avoid duplicating server state in global UI stores. |
| API shape and contracts | [OpenAPI](https://learn.openapis.org/), [GraphQL](https://graphql.org/learn/) | REST + OpenAPI is a portable default for independently consumed HTTP APIs; GraphQL/typed RPC have different coupling and governance tradeoffs. |
| Databases and stores | [PostgreSQL](https://www.postgresql.org/docs/), [SQLite](https://www.sqlite.org/docs.html), [Redis](https://redis.io/docs/latest/) | Pick by consistency, query, durability, and operational requirements. Treat cache, broker, database, and object storage as separate roles unless guarantees match. |
| Content and search systems | [Astro content collections](https://docs.astro.build/en/guides/content-collections/), [Pagefind](https://pagefind.app/) | Git-backed content works for developer-owned publishing; headless CMS/search services add editorial workflow and operations that should justify their cost. |
| Accessibility requirements | [WCAG 2.2](https://www.w3.org/TR/WCAG22/) and [WAI-ARIA Authoring Practices](https://www.w3.org/WAI/ARIA/apg/practices/read-me-first/) | Prefer native semantics; APG is interaction-pattern guidance, not a substitute for WCAG conformance testing. |
| SEO, localization, and PWA | [Google Search SEO guide](https://developers.google.com/search/docs/fundamentals/seo-starter-guide), [MDN PWA](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps), [MDN JavaScript internationalization](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Internationalization) | Add metadata/structured data, locale routing, or service workers only to satisfy requirements; test crawl output, locale fallback, cache invalidation, and updates. |
| Performance learning | [web.dev Learn Performance](https://web.dev/learn/performance/) and [Core Web Vitals](https://web.dev/articles/vitals) | Measure real user experience; use the current thresholds and field/lab context in the source. |
| Video learning | [Chrome for Developers](https://www.youtube.com/user/ChromeDevelopers), [GSAP video lessons](https://gsap.com/resources/), [Rive tutorials](https://www.youtube.com/@Rive_app) | Prefer publisher-authored tutorials for the installed version; confirm whether linked courses, demos, and assets are free or reusable separately. |
| Accessible interface patterns | [Vercel Web Interface Guidelines](https://vercel.com/design/guidelines) | A living implementation checklist, not a normative standard; adapt to the project's stack and test keyboard/screen-reader behavior. |
| Browser automation | [Playwright best practices](https://playwright.dev/docs/best-practices) | Use role/label-based locators and test user-visible behavior; keep tests local or on an authorized staging target. |
| Unit and component tests | [Vitest](https://vitest.dev/guide/) and [Testing Library](https://testing-library.com/docs/) | Unit/component tests do not replace browser-based E2E, keyboard, assistive-tech, or field-performance checks. |
| Authentication and web security | [Auth.js](https://authjs.dev/), [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/), [OAuth 2.0 Security BCP](https://www.rfc-editor.org/rfc/rfc9700.html) | Prefer maintained identity/session tooling; authorization stays server-side. CORS is not an access-control mechanism. |
| CI, containers, and observability | [GitHub Actions](https://docs.github.com/actions), [Docker](https://docs.docker.com/), [OpenTelemetry](https://opentelemetry.io/docs/) | Keep CI provider-neutral at the contract level; containerize only when needed and instrument signals that have clear owners/alerts. |
| Framework references | [Vite](https://vite.dev/guide/) and [Astro](https://docs.astro.build/en/install-and-setup/) | Verify current runtime requirements and APIs; the example snapshots may age. |
| Deploy runtime compatibility | [SvelteKit adapters](https://svelte.dev/docs/kit/adapters), [Nuxt deployment](https://nuxt.com/docs/4.x/getting-started/deployment), [Cloudflare Pages](https://developers.cloudflare.com/pages/) | Verify adapter support, edge/Node APIs, request limits, regions, cold starts, storage, and exit path against the actual target. |
| Motion references for agents | [Motion AI Kit](https://motion.dev/docs/ai-kit-install) | Its installer/skill are MIT; optional Motion+ is a separate paid offering. The hosted MCP is not bundled here. |
| Icons | [Lucide license](https://lucide.dev/license); [Iconify licenses](https://iconify.design/docs/icon-components/); [Heroicons](https://github.com/tailwindlabs/heroicons) | Audit the selected icon set/package license and retain notices; Iconify aggregates sets with different licenses. |
| Photos / video | [Pexels license](https://www.pexels.com/license/) and [Pexels API terms](https://www.pexels.com/api/documentation/) | Content license and API rules differ; observe attribution/API requirements and do not assume every third-party photo is cleared. |
| Illustrations | [unDraw license](https://undraw.co/license) | Broad use is permitted, but the license restricts repackaging/reselling illustrations and machine-learning use; review the current full terms. |
| Animation | [GSAP docs](https://gsap.com/docs/v3/) and [Motion docs](https://motion.dev/docs) | Check current terms and feature availability; prefer one motion engine per surface and honor reduced-motion preferences. |

Learning material may include video, text, and interactive demonstrations;
prefer the publisher's current course pages and source links over reposted clips.
A video is explanatory material, not a license to copy its code, media, or brand
assets.

## IstarCloud / IstarClaw source material

These local checkouts are optional references, not repository dependencies.
Paths below reflect the inspected machine; elsewhere resolve them relative to
your own projects directory, or skip them if absent. No additional assets are
copied by this inventory. A repository's root license does not automatically
clear third-party code, fonts, media, plugins, or other bundled assets.

| Local source | Reusable part | Curation decision |
|---|---|---|
| `IstarClaw/web/shared/tokens.css`, `IstarClaw/web/shared/theme.js` | Shared CSS tokens and theme behavior | Optional source references; inspect current code and licenses. A prior snapshot of the tokens exists at `../Proyectos-Web-de-Ejemplo/IstarCloud-Design-System/tokens.css`; no additional copying is implied. |
| `<IstarClaw repo>\docs\WEB-DESIGN-SYSTEM.md` | Design rationale, components, accessibility, token synchronization | Source is dated 2026-10-21; its accent-color table does not match the current `tokens.css`. Treat the CSS file as authoritative for current values. |
| `IstarClaw/portal/`, including `portal/demos/` | Static portal and motion demos | Reference only; verify licenses for demos, bundles, plugins, and media individually. Production-specific links, live probes, service status, and incident messaging are not a starter configuration. |
| `<IstarClaw repo>\app-desktop\src\renderer\` | React/Tailwind desktop UI and primitives | Indexed, not copied: Tauri integration and current working-tree changes make a blind snapshot misleading. Check that repo's current source before reuse. |
| `<IstarClaw repo>\src\web\` | Static API-served panel and setup/device pages | Product-specific control plane, not a standalone template. |
| `<IstarClaw repo>\player\public\` | Separate Player web UI and public assets | Independent product surface with dedicated tests; not a generic portal starter. |

The IstarClaw source checkout was substantially modified when inspected. Its
documentation also contains older Electron/PySide descriptions in sections
after the current Tauri architecture. The current product contract is in
`<IstarClaw repo>\AGENTS.md`; verify the source files before copying more.
Do not probe or reconnect the compromised VPS; do not copy its `.env` or
credentials.

## Other local project examples inspected

| Project | Stack / character | Reuse status |
|---|---|---|
| `<projects dir>/Istar-A2DP/apps/istar-a2dp-ui/` | Small React 19 + Tauri UI | Reference only; three source files, device-specific behavior, no repository license found at the inspected app/root level. |
| `Istar-CrossFiles/syncthing-dashboard/src/components/ui/` | Local Sync dashboard UI components | Reference only; license not verified. Inspect component dependencies before reuse. |
| `Istar-Applet/assets/css/` | Styles from an existing HTML app and archived applets | Historical/product-specific; license not verified, not a generic starter. |
| `<projects dir>/Istar-SondaTools/Archivo/projects/gestor-tickets/` | Many versions of a large standalone HTML ticket manager | Not copied: branded SONDA/business application with embedded operational content and no license evidence. |
| `OmniRoute/src/shared/components/` | React components in a full web application | Root MIT license found; inspect component dependencies and third-party assets separately. Reference only, not a standalone component pack. |
| `OpenCode-Source/packages/ui/`, `OpenCode-Source/packages/web/` | Solid UI package and Astro site components | Root MIT license found; check package-specific notices and third-party assets. Reference only. |
| `Istar-ColorScreen/src/components/` | React/Tauri components | Root MIT license found; inspect component dependencies and third-party assets separately. |
| `IstarSound/src/components/` | Application components | Reference only; license not verified. |
| `Varios/templates/static/` | Static templates | Reference only; licenses and included assets not verified. Check each template individually. |
| `Istar-Icons/` | Local icon packs | Check the license, attribution, and redistribution terms for each pack and its individual assets. |

The broader `<projects dir>` scan also found archived, decompiled, generated, and
capture HTML. File count alone is not a quality or reuse signal; those assets
are intentionally not bulk-imported.

## Snapshot provenance

The 12 additional skills copied from `<config dir>/skills/` on 2026-11-25 now
live under `../../Archive/IstarFormat-Skills-frozen-2026/` (archived 2026-12-09).
Their skill directories did
not contain separate `LICENSE`, `NOTICE`, or `COPYING` files when checked.
They are local guidance snapshots; check their upstream provenance and license
before publishing this repository outside its intended audience.
