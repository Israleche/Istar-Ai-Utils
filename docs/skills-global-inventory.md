# Inventario de deriva de skills globales frente al hub (R15)

Fecha: 2026-12-15 · Alcance: inventario publicado con clasificación. **No se ha copiado ni migrado nada al hub en esta pasada** (eso sería la ejecución posterior de las candidatas `migrar`).
Solo se han leído nombres de carpeta, frontmatter (`name:` y, para juzgar solapes, la `description:`) y hashes. No se ha leído `~/.config/opencode/opencode.json` (config viva) ni se reproduce cuerpo alguno de skill global.

## Método

- Directorio global: `%USERPROFILE%\.config\opencode\skills` (`C:\Users\Isra\.config\opencode\skills` en esta máquina) — existe, con **48** carpetas, todas con `SKILL.md`.
- Set vivo del hub: `Skills/` en la raíz del repo - **39** skills (carpetas con skill).
- Por skill: nombre de carpeta; `name:` del frontmatter de su `SKILL.md`; SHA-256 de los bytes de `SKILL.md`; hash agregado de árbol = SHA-256 sobre, por cada fichero en orden alfabético de ruta relativa, `ruta-relativa + "\0" + sha256-hex(fichero) + "\n"` (excluidos solo `.git`, `node_modules`, `.venv`, `__pycache__`, `.pytest_cache`; `desktop.ini` **no** se excluye y cuenta en el hash).
- Deriva (solo conteos, sin contenido): líneas añadidas/eliminadas entre el `SKILL.md` del hub y el global (diff por secuencias, `+` = líneas presentes solo en la global), ficheros comunes que difieren, ficheros solo-en-global y solo-en-hub, bytes y `mtime` UTC del `SKILL.md` de cada lado. Ninguna de las 11 skills solapadas lleva campo de versión en su frontmatter (solo `name`/`description`, y `license` en algunas copias globales), así que la dirección se decide por `mtime` + último commit del hub.
- Criterios de clase: `idéntica al hub` (mismo SHA-256 de `SKILL.md` y de árbol); `divergente` (misma carpeta en ambos, hashes distintos) con dirección `quedarse`/`migrar`; `solo global` con `quedarse` (solape funcional con una skill del hub o capacidad local por diseño) o `migrar-candidata` (sin equivalente en el hub y reutilizable; candidata a evaluar, no migrada); `solo hub` = hueco de instalación, sin deriva.

## Conteos por clase

| Clase | n | Detalle |
|---|---|---|
| Idéntica al hub | 0 | Ninguna global coincide en `SKILL.md` ni en árbol con su copia del hub |
| Divergente · quedarse (canónica = hub) | 11 | Ver tabla B; en las 11 el hub es posterior (mtime dic-2026 y último commit `2026-12-09`) |
| Divergente · migrar | 0 | Ninguna global parece más nueva que la del hub |
| Solo global · quedarse | 35 | Solape con skill del hub o capacidad local; ver justificación por fila |
| Solo global · migrar (candidata, no ejecutada) | 2 | `apple-design`, `ui-ux-pro-max` |
| Solo global · archivar | 0 | Ninguna global es basura/obsoleta según metadatos |
| Solo hub (sin deriva) | 26 | Ver lista al final |
| **Total global** | **48** | 11 solapadas + 37 solo-global |

## Tabla A — todas las skills globales (48)

| Carpeta global | `name:` frontmatter | SKILL.md SHA-256 (global) | Árbol agregado SHA-256 (global) | Fich. | Bytes | Clase | Evidencia / justificación |
|---|---|---|---|---|---|---|---|
| 21st-ui | 21st-ui | ae7c4f0545cd72f3c31f5b4e2d90557160018916ee450bac0bd4fecb3ba49e55 | 7b3a5b57fbd966a2421a684fedc010c978007ae473d32654f7f6543838f5438b | 1 | 2489 | solo global · quedarse | Solape: hub `ui-components` ya integra 21st.dev como fuente |
| android-computer-use | android-computer-use | afce8cd6f80978e7ab7fbd24edaa130504d705809add3c5ff098b54c6278fbd8 | 826b1cd464052ab129077820b27dcb7335ba597d008fa65ea49d942ec26f11ef | 1 | 3006 | solo global · quedarse | Solape: hub `computer-use` ya cubre Android (`references/android/`) |
| android-modding | android-modding | 68d95a2f0755d84d129c8753cecf3e7cbafdf5c20b2a25e7da5e548a79cab2a1 | 8c4a3f81ffa523b11b65745048e5a711e8e847d81f7daec0a4a65797ba6adde9 | 1 | 3371 | divergente · quedarse | Tabla B: diff +11/−14; hub posterior (mtime y commit) |
| animation-vocabulary | animation-vocabulary | d718b48fe3c7898804d588f050a2e266d82c9f5ef51da256c8cb8b5951527757 | 4cf6c6dbb6860c94a4bc9d4fb9cf32083bd35a779557c0d3f9a50fce2d074c09 | 1 | 13128 | solo global · quedarse | Solape: hub `web-motion` ya incluye nombrar animaciones |
| animejs-integration | animejs-integration | a1ccf53662c4b56aff59c655526aa9e59cd0f6e668212a188193a25f626e7e10 | 02ca0369d4ef800ecc59307ddcf422bd23f3ebaff04ab0918b02409e9ea54121 | 1 | 2017 | solo global · quedarse | Solape: hub `web-motion` enumera Anime.js |
| apple-design | apple-design | 11840b24a11d7f94f39c6aaab074750ae4e4de4ef54ee4b1dd97e16ebd485e61 | d189bea37d13417212cac3c49ed6de4e8880c7b875b2e40ceb82f2321e875f68 | 2 | 22874 | solo global · migrar (candidata) | Sin equivalente en hub (`frontend-design` no cubre springs/gestures); portable, 2 ficheros |
| autonomous-vibe | autonomous-vibe | 7df9d45060dd61060abed3738bf93dfe6b30c8ba7988d16e8a194a8a721fe953 | 9630b55f18671ce13d306505573883f62495855828923372ad5e0ff743e84759 | 1 | 4302 | solo global · quedarse | Solape: hub `autonomous-workflow` (mismo bucle inspect→confirm) |
| claude-code | claude-code | f8211af30750ebf7aa51ab6ff9b4aafdb84f73681cee3b12f994846320a38d29 | 45f1d10bb951a0bb2b8d06e4dc1aad3c8090f58b5b2ef712d3391a2d3fd58654 | 2 | 5906 | solo global · quedarse | Solape: hub `cli-delegation` (delegar en Claude Code CLI) |
| code-review-checklist | code-review-checklist | fdc10617fb44f1aa923d318396b5719e46d31d8f243e1c696ae2d23f883b3406 | b36d9e93ffa5839dae81f5c8998368d28790ea93dad84216f719fe3b4068299e | 1 | 4408 | solo global · quedarse | Solape: hub `code-review` (checklist exhaustivo pre-merge) |
| computer-use | computer-use | 47bcc8801877c1e347c375c32df43aaaa8cccfee36ce17d094f04b4feb500a86 | d8138e4966c4366574c6eb4ec710a8c210c44185b202a436014d9ebb55922e0b | 4 | 15738 | divergente · quedarse | Tabla B: hub reestructura en `references/`; hub posterior |
| council | council | 028f4318df76e8a08f0d8eecc96ab0ed0e59b32c6cba7fd6c9891b0b897ceb66 | fa62b30d4dcd9c0adf939b0583bd87b2359b1f2fb13180bca49d25a58ab9ff76 | 1 | 2570 | solo global · quedarse | Local por diseño: su frontmatter fija los modelos OpenRouter free de la instalación local del council |
| debug-loop | debug-loop | 622d3de3393fb0cb988281276c7271ebff5c1d30657aafb635f50daa7145cbd7 | b93732e696ec9ceb05f79251d9fd3daddf3c84e095efb56a5b80b9f7ad4c11a4 | 2 | 3239 | divergente · quedarse | Tabla B: hub `SKILL.md` corto + `references/`; hub posterior |
| doc-writer | doc-writer | d11d655fbad3ae6a9213e87e9a2ac776b26a52e30cae4edaaa7a62fb2293d920 | ecc83933d18f8515da009ad09f77ca53bc2d01144f15f30d80e47a49514f5e10 | 2 | 2902 | solo global · quedarse | Solape: hub `documentation` |
| firecrawl | firecrawl | c3ebb408e3247326e8c3b356e76c3bb71511b41e1fea8caca594f0e417b7218b | 860aaafc2dbf9ed151d396cf643a41e4016e1056f0a6f70b4f7c02ab2f1eacfc | 1 | 2663 | solo global · quedarse | Solape: hub `web-research` (scraping/anti-bot) cubre el caso de uso |
| gda | gda | 0ec6bf1586b89b889f8247a0bbc72a4f1569c2e9a394fd169ccafd82b6bd709c | e5529ba98f4bd3382f0b03593265dbd136115a985925ee15550da29d1c15464d | 1 | 47946 | divergente · quedarse | Tabla B: global monolítica 542 lin vs hub 323 + `references/live-operations.md`; hub posterior |
| git | git | 265a8438b98c668523b805d63d6e7cc0a3b997a0dce9b409cd2dd57c23b50c78 | 2ecd955cd94343e71dcd978a6f188452619b0150e2efa5fce04e58f3803ba680 | 2 | 4338 | divergente · quedarse | Tabla B: hub `SKILL.md` corto + 3 `references/`; hub posterior |
| grill-me | grill-me | 5fb60db06a1b049d165a4b6caa9134cc43f59c10a339d4bdde9ee2d0ab8ec4a8 | 2ab589fe4093cca2c5b7ad187940aa017ea9274ec689538ff72015c169524074 | 1 | 2289 | solo global · quedarse | Solape: hub `decision-support` (entrevista implacable) |
| gsap-integration | gsap-integration | f9081ec0c1c1f77aedcf5dd42e233af9c800089890396d6670e2f273ed654662 | 6fcc2f4dfced7e50fd2fea218382a5074ab235d512693ee5b3eb8f7598b3df60 | 1 | 2631 | solo global · quedarse | Solape: hub `web-motion` enumera GSAP |
| impeccable | impeccable | cd883a93b5ae203ce75d563f977ca6c5f17a7c0869ad5bbef9eca7e66993c013 | 390f37b1d616aa3769769488a5117462acd84c9e36baed96bbf3f622b7f9c730 | 1 | 11165 | solo global · quedarse | Solape: hub `frontend-design` (mismo alcance: diseñar/revisar interfaces) |
| istar-code-format | istar-code-format | 347234c1d8ccfbb961e3310da281751ce42aac68fea93e1fc2e18cf70796f464 | 28cf6ee0c21f75890fe98e355c6d97ae3cee0a6b8a7a1e1b3e726a2c5186cf99 | 2 | 5505 | divergente · quedarse | Tabla B: diff +49/−55 y hub con `references/` house+portable; hub posterior |
| istar-ops | Istar Ops | 3f07c0714dcb58a71696ebeaa625acc17b5e079e2b65a87739a5bdb0accbd958 | 4c2ca31c9ae7128bea3ad87665a10af85a81b288f76550d051e7543c747a0155 | 1 | 6736 | divergente · quedarse | Tabla B: además el `name:` global es `Istar Ops` ≠ hub `istar-ops`; hub posterior |
| kokonutui-components | kokonutui-components | 17b2586a911db6ef02cf49a31d4f8c110376a171bdb2c71ecfa1c0ccebdb9b14 | 085d7cd1c21e879e10c1afd23a0c1434a84f561f1bf7ff45004941b18a912d7d | 1 | 2230 | solo global · quedarse | Solape: hub `ui-components` enumera KokonutUI |
| latex-academic | latex-academic | 1041ea5cf49bea579fbc7e0506ab55f99684847a18bc5fcafecca1dd5f5a0785 | 8ddf8839474fa3c50754e0b633e5db642a029f2e50ac5c4790cc6c0dfe826921 | 2 | 5733 | divergente · quedarse | Tabla B: deriva mínima +0/−1; hub posterior |
| lenis-smooth-scroll | lenis-smooth-scroll | 7251275a4a0f72a3dc7bfddea83dac9a6d41ade375e5a7eedbf2c85d3ee4a099 | b696af3e58f559db1310507a925bb55be9808e4d7f6f3330c36f446ff5b1f487 | 1 | 2039 | solo global · quedarse | Solape: hub `web-motion` enumera Lenis |
| mcp-curator | mcp-curator | a867071a8b0234b10eada43c75722d5aa49fc8171c40237fb7777225b27daabc | f8c8fee43f84de244f3a280f36417bb90fe287949ad56fed5a635cc852d03190 | 1 | 7248 | solo global · quedarse | Solape: hub `mcp` (descubrir/evaluar/configurar MCP) |
| memory-maintenance | memory-maintenance | 065f1963bb445b4062d22b07550f4f71bcf5daf4f8e78d962b304ad446fa41f6 | 3b53d6d67b3f75ce87768b7df863270242e752cc0f63e3603128508e71299795 | 2 | 2316 | solo global · quedarse | Solape: hub `context-management` (mantenimiento de memoria) |
| migration | migration | 94e24e0444fd0eef606df9f9596006c23c66a9d5118582fd57c4eba22f2992f2 | a49ecfe09cca2b21bc0c66bd1b9c16769cdf616f89d2d3c8fabc321f982278f5 | 1 | 4241 | solo global · quedarse | Solape: hub `project-lifecycle` (migraciones) |
| motion-react-animations | motion-react-animations | 1f0e416de0dacf46c465e33c22128e6a7997e6a817fdd7f8aa42a5a8e25901b9 | a1fbf8a6b15586efc0135ac8dea3d55bdaaf9368d8d0c4a22c157d10dc39b3fb | 2 | 2487 | solo global · quedarse | Solape: hub `web-motion` enumera Motion/Framer |
| omniroute-optimizer | omniroute-optimizer | 13f66d9c07f6d75c70a2297a3fd19f1a2cf601911d98ca735120f54762794c19 | fb2b9e7e8055645e3ddfcb7b6e0bb3641ba5c8b82efdbb4a4b5a1e0f04644f0d | 1 | 5189 | solo global · quedarse | Local por diseño: optimiza el routing de OmniRoute de esta máquina |
| opencode-cli | opencode-cli | 27aea076b21fc3d76c3301e84258eae6c3337bf586da681ba2f0d89d19380ca8 | 10b0fd0a41a47dd4aa7f2861ce1de6cf92d7aa4b2feb824d174627d24ae84981 | 1 | 12297 | solo global · quedarse | Solape: hub `cli-delegation` (su frontmatter delega en OpenCode CLI multi-paso) |
| opencode-skill-creator | opencode-skill-creator | ff3ce94cd1b67ff56ab5df27906674def581c3f49b2f4ccefa6dc6e50218f4fe | 789559b2842d9444370da66e489a3e0fc460368b0ce6859844268b3d7b26d65c | 9 | 111415 | solo global · quedarse | Solape: hub `skill-authoring` (crear/validar/optimizar skills) |
| performance-audit | performance-audit | c1db5daded57e57e608c0f7add23c787441a8fc61c796d9b6a40f010cb17ebfe | e05b8d5d1720cd68551f2f902213ca0dec91ecc0fdd2f948d491356715ea641d | 1 | 3016 | solo global · quedarse | Solape: hub `performance` |
| powershell-best-practices | powershell-best-practices | 92a8c61865383abe4fbb0eb3727fa6b53427c26cb623827bc702a5d6cef075f3 | f00415d955f5be632af2cd2237991ebeb079a86e1565f63a79170bb0bb9f0288 | 2 | 3414 | solo global · quedarse | Solape: hub `shell` (scripts PowerShell robustos) |
| project-bootstrap | project-bootstrap | 3b0aff9ae3e0d37d0c2e40f1b6e46733d0b30eee708f15c32e3b819ef29e9d38 | 1c07ea5fd4666ec90b7468a25a7123467cdcf44fabadd20ef754b4e3f8d7287d | 2 | 2875 | solo global · quedarse | Solape: hub `project-lifecycle` (bootstrap) |
| prompt-engineering | prompt-engineering | 78594b0b56dff623f5ee580af7a78e8ae07270ab828482c4536effda60c090ca | dfcd575b35a84d24ceb4d5efe785a65a415d530b4192a17e4b6b45dfc397b370 | 2 | 3708 | divergente · quedarse | Tabla B: deriva mínima +1/−2; hub posterior |
| quick-fix | quick-fix | 8d24951a10d09f6c2aa82f711090dc1969b39291d77f9edc270c30d7e24afb85 | 3bdc5b2b5a4d7d3a72241daab08e5a880370c1e851e6f0888012f21457749749 | 1 | 1990 | solo global · quedarse | Solape: hub `debug-loop` ya incluye fast lane de fixes mecánicos |
| rive-integration | rive-integration | 53835168477e6fd831b2b164b90df20fd05157a0bc23480e39c8ede7cdfd0e53 | ef202f99a67bff64870eab35e84c20a149725446d44f9720833dcfc268b4c462 | 1 | 3334 | solo global · quedarse | Solape: hub `web-motion` enumera Rive |
| shadcn | shadcn | 610fb4e400c5fc7f323545ff6518d94de5b72ea726d1219b292a800d1d31cdf1 | f463c97684d87735f9fb0e8fab0f18418c39278ba9b59d073d6bcc511d55ccf4 | 1 | 19420 | solo global · quedarse | Solape: hub `ui-components` enumera shadcn/ui como fuente |
| shell-helper | shell-helper | b630eda4b083c6aa2d03dea7714a410df94aed8b6e8962af93d8e36f2cd0259a | 1d194e6ce063cce3e5f2098aa4f0d5b5d297557b28c0f8e2e926f786c5b83558 | 1 | 3221 | solo global · quedarse | Solape: hub `shell` |
| skiper-ui | skiper-ui | cc20e68fdfb54ee8d3262715cd43f5ab8a751923310e08f91f9c657404650ab1 | 0d6849330cfc5e01a825eb894b01cc6888aeb210e3a624cde0f3d47e468c0e1e | 1 | 2843 | solo global · quedarse | Solape: hub `ui-components` enumera Skiper UI |
| slurm-hpc | slurm-hpc | 47ffab3c26bbc41258269468df24d522e32d3055ed47e20fca625508f57f8b00 | 6f33909004d9196c3b929735c38a6ee15fa758dd3d8036099ce3675cd435114f | 1 | 5803 | divergente · quedarse | Tabla B: deriva mínima +0/−1; hub posterior |
| spline-integration | spline-integration | 58496c1afebb95c948f0700ce3b498b4bf353b33eb1d89e46fe0d72df493f179 | 391cccd46956d81f044ad9647f19b174cc5d34dbefe04d9c6461789122448db0 | 1 | 5853 | solo global · quedarse | Solape: hub `web-motion` enumera Spline |
| system-admin | system-admin | f7aa42dc5023808eb717754c0721a6f21628c5106beb6d9f1e51e45e3e4548a3 | 99c897cfd3886e344b3c2418688d4657632d61f3e13e52148f17baad5904fd1c | 1 | 3754 | divergente · quedarse | Tabla B: hub `SKILL.md` corto + 2 `references/`; hub posterior |
| token-optimizer | token-optimizer | 4d14c1ef55fc3f1e605a4066845438477ef30a77ace6bb70ee858123366d21cb | ca77db3896949d7f06243d3ca06b5ec8aa0093c976f7673966fd25d79dd99d80 | 1 | 5665 | solo global · quedarse | Solape: hub `context-management` (presupuestos de tokens); además práctica local de sesión |
| ui-ux-pro-max | ui-ux-pro-max | 7efe992af244592af0c436f4da888be079d9df5b1d2817d6e4e8486f9bc4c28e | 93aa3ddf4553c40d09726821f04cda517db34d9359752a95591721655f483372 | 68 | 3539380 | solo global · migrar (candidata) | Dataset/buscador sin equivalente en hub; ojo: 68 ficheros / ~3,5 MB — decidir antes de copiar |
| vercel-react-best-practices | vercel-react-best-practices | 71ed7794962fa6e803ee83030517b5b93a9f70fbfeb431ec4535c5480a8d8355 | 68b1b267a415dfb43488770588ca7a3b689d90b48f75c93efa1087568a909451 | 2 | 7393 | solo global · quedarse | Solape: hub `performance` (rendering React/Next) |
| wide-research | wide-research | 9e04f61d75d43e446345c14e8d8cf2b5d9ff53180b1e470f9ec4111fe3d282e2 | 835cb003002164d1846f8147fd4323cd633b71b3494292428ccff9bee5b70776 | 1 | 1951 | solo global · quedarse | Solape: hub `web-research` |
| windows-maintenance | windows-maintenance | 567df26d66640750772e1c90ce89e9c05093b9d78c2c71d23d5fdc1e2b9213e2 | 23dd28d07873fd6e2b88e201c7f64a018852bfb08c048cfea289e1bf248cfd3a | 2 | 2020 | solo global · quedarse | Local por diseño: mantenimiento de esta máquina Windows |

## Tabla B — deriva de las 11 solapadas (todas: divergente · quedarse, canónica = hub)

Dirección en las 11: el `SKILL.md` del hub tiene `mtime` de dic-2026 y su último commit es `2026-12-09` (comprobado con `git log -1` por skill; `git status` limpio en esas rutas), posterior a las copias globales (sep–nov 2026). Sin campo de versión en ningún frontmatter. La global es la copia instalada vieja; en 7 de las 11 el hub además reestructura el contenido fuera del `SKILL.md` (carpeta `references/`), por eso su `SKILL.md` es más corto pese a ser posterior.

| Skill | Diff `SKILL.md` global vs hub (+/−) | Líneas hub / global | Ficheros comunes que difieren | Solo-global | Solo-hub | Bytes hub / global | mtime hub / global |
|---|---|---|---|---|---|---|---|
| android-modding | +11/−14 | 56 / 53 | `SKILL.md` | 0 | 0 | 3831 / 3371 | 2026-12-09 / 2026-10-28 |
| computer-use | +119/−24 | 38 / 133 | `SKILL.md` | 3 (`scripts/cu-*.ps1` en raíz) | 6 (`references/android|desktop/…`) | 20190 / 15738 | 2026-12-01 / 2026-10-28 |
| debug-loop | +77/−25 | 39 / 91 | `SKILL.md`, `desktop.ini` | 0 | 3 (`references/…`) | 7137 / 3239 | 2026-12-01 / 2026-10-28 |
| gda | +222/−3 | 323 / 542 | `SKILL.md` | 0 | 1 (`references/live-operations.md`) | 48301 / 47946 | 2026-12-05 / 2026-09-12 |
| git | +127/−22 | 37 / 142 | `SKILL.md` | 0 | 4 (`references/commits|operations|workflow/…`) | 13981 / 4338 | 2026-12-01 / 2026-10-28 |
| istar-code-format | +49/−55 | 68 / 62 | `SKILL.md`, `desktop.ini` | 0 | 3 (`references/house|portable/…`) | 11045 / 5505 | 2026-12-10 / 2026-10-02 |
| istar-ops | +133/−21 | 32 / 144 | `SKILL.md` | 0 | 2 (`references/agent-roles|istar-ops/…`) | 7491 / 6736 | 2026-12-01 / 2026-11-26 |
| latex-academic | +0/−1 | 129 / 128 | `SKILL.md` | 0 | 0 | 5735 / 5733 | 2026-12-01 / 2026-10-28 |
| prompt-engineering | +1/−2 | 125 / 124 | `SKILL.md` | 0 | 0 | 3769 / 3708 | 2026-12-01 / 2026-10-28 |
| slurm-hpc | +0/−1 | 132 / 131 | `SKILL.md` | 0 | 0 | 5805 / 5803 | 2026-12-01 / 2026-10-28 |
| system-admin | +110/−25 | 39 / 124 | `SKILL.md` | 0 | 2 (`references/admin|maintenance/…`) | 5849 / 3754 | 2026-12-01 / 2026-10-28 |

Nota: `gda` es el caso de mayor diff de `SKILL.md` (+222 líneas solo en la global), pero el total de bytes es casi idéntico (hub 48301 vs global 47946) porque el hub mueve parte a `references/live-operations.md`, y el hub es posterior en mtime y commit — por eso se clasifica `quedarse` y no `migrar`. `latex-academic`, `slurm-hpc` y `prompt-engineering` difieren en 1–3 líneas con el mismo árbol de ficheros.

## Solo hub (sin deriva: hueco de instalación, 26)

Skills del hub sin copia en el directorio global (no son deriva; simplemente no están instaladas globalmente): `antislop`, `antislop-human`, `antislop-pixel`, `autonomous-workflow`, `claude-api`, `cli-delegation`, `code-review`, `context-management`, `decision-support`, `design-system`, `documentation`, `frontend-design`, `istarformat`, `mcp`, `office`, `performance`, `project-lifecycle`, `security`, `shell`, `skill-authoring`, `tui-testing`, `ui-components`, `visual-artifacts`, `web-motion`, `web-research`, `webapp-testing`.

## Reproducción (conteos)

```powershell
(Get-ChildItem -Directory "$env:USERPROFILE\.config\opencode\skills").Count   # 48
(Get-ChildItem -Directory "S:\Proyectos\Istar AI Utils\Skills").Count        # 39
```

Si el directorio global cambia (nuevas skills, actualizaciones), esta tabla caduca: recalcular hashes con el método de arriba antes de citarla. Las dos candidatas `migrar` (`apple-design`, `ui-ux-pro-max`) requieren, antes de copiar nada, revisar el cuerpo completo buscando rutas locales o dependencias de máquina — fuera del alcance de este inventario por metadatos.

## Revisión de las candidatas `migrar` (2026-12-16) — resuelta sin migración top-level

Ambas ya estaban **consolidadas en el hub** bajo `Skills/frontend-design` (regla «one skill per job», `Skills/README.md:23`), así que no se añadió ninguna skill top-level (el set sigue en 37):
- `apple-design`: `SKILL.md` byte-idéntica al reference del hub (`SHA-256 11840B24A11D7F94…`, mismo tamaño 22.715 B) → descartada la copia; el hub ya la tiene.
- `ui-ux-pro-max`: **67/68 ficheros idénticos** a `Skills/frontend-design/references/ui-ux-data/` (scripts Python, dataset CSV/JSON y tests incluidos). Único delta: su `SKILL.md` citaba la ubicación pre-archivo `IstarFormat\Skills\ui-ux-pro-max\` en 17 líneas → normalizadas a `scripts/search.py` relativo en el reference del hub (smoke `search.py --domain color` OK). No se importó la copia global.

Salud de la copia consolidada (2026-12-16): suite de `references/ui-ux-data/scripts/tests` ejecutada → 130 passed + 7.923 subtests. Eliminados 2 tests huérfanos que no podían ni colectar (`test_catalog_refresh.py`, `test_relevance_evaluator.py`: referencian `refresh-google-fonts.py`/`refresh-icon-catalog.py`/`evaluate-relevance.py`, scripts que no existen en ninguna copia). Carga de XSD de office verificada por el camino real de producción (`_get_schema_path` → `_load_schema`, `wml.xsd` OK ×3): el `schemaLocation` remoto de xml.xsd no rompe la validación, sin fix necesario.
