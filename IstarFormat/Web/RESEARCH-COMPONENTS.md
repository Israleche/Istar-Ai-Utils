---
title: Component and Motion Reference Research
description: Official sources, integration boundaries, and reuse conditions for ten web UI references.
---

# Component and Motion Reference Research

Use this reference to choose a source for a particular interface pattern, then
inspect the specific component and its dependencies before adopting it. This is
research, not a grant of rights or a substitute for the applicable license.

Research date: 2026-11-26. Upstream documentation and terms can change. Links
point to upstream pages rather than a pinned release; check them again when
using an item.

## Scope and evidence

- Official documentation, repositories, and license pages are linked below.
  Component descriptions refer to documented capabilities, not a local audit
  of every implementation or version.
- Automated fetching of several sites timed out in this session. No live browser
  DOM, responsive layout, accessibility tree, or animation performance was
  inspected. Therefore no specific HTML tags, CSS layout algorithm, keyboard
  behavior, or browser-support matrix is asserted for the demos.
- No automatic scraping of 21st.dev was performed. Its terms restrict automated
  collection without written consent. Do not infer permission to crawl from
  the presence of publicly visible pages.
- No upstream code or assets are reproduced here. Licenses for site code,
  individual components, imagery, fonts, dependencies, previews, and paid
  products can differ. Verify each separately before copying or distributing.

## Selection map

| Need | Start with | Integration boundary |
|---|---|---|
| Browse community-contributed components | [21st.dev](https://21st.dev/) | Marketplace terms and item-specific rights |
| Animated text, backgrounds, or effects | [React Bits](https://reactbits.dev/get-started/introduction) | React source variants; Commons Clause |
| Decorative product and marketing UI | [Aceternity UI](https://ui.aceternity.com/) or [Magic UI](https://magicui.design/) | Editable React source; free and paid terms differ |
| Creative interaction techniques and demos | [Codrops](https://tympanus.net/codrops/demos) | Each demo and its assets must be checked |
| Application UI foundations | [shadcn/ui](https://ui.shadcn.com/docs) | Copied source, project configuration, chosen primitive |
| Animation engine | [Motion](https://motion.dev/docs/react) | Package and framework-specific entry points |
| Animated component registries | [Skiper UI](https://skiper-ui.com/docs/quick-start), [Motion Primitives](https://motion-primitives.com/docs), [Animate UI](https://github.com/imskyleen/animate-ui) | React integration, dependency versions, differing licenses |

## 1. 21st.dev

**Use for:** discovering community components and their original component
pages. The marketplace describes React, TypeScript, Tailwind CSS and
shadcn-compatible registry workflows; check the individual item for its actual
source and dependencies. An item is a starting point, not evidence that all
items share the same implementation or license.

**Access and reuse:** [marketplace terms](https://docs.21st.dev/terms) restrict
automated collection without written consent and AI training on marketplace
content without consent. They distinguish component content, previews, and
metadata; redistribution of components requires a visible link to the original
page. Check the individual author's license and rights as well. The
[FAQ](https://help.21st.dev/faq) and item page are the starting points for
access and use. Do not assume paid, login-gated, or third-party content is
available for copying.

**Example route:** open the [marketplace](https://21st.dev/) in a browser,
select an item, and inspect its author, dependencies, source, and license there.
No specific item's DOM or component license was verified for this report.

## 2. React Bits

**Use for:** animated React elements, text, and backgrounds. The
[introduction](https://reactbits.dev/get-started/introduction) and
[installation guide](https://reactbits.dev/get-started/installation) describe
copyable components with JavaScript or TypeScript and CSS or Tailwind variants.
Dependencies are component-specific. A React project and the relevant styling
setup are required; this is not a drop-in vanilla HTML library.

**Example:** [SplitText in the project repository](https://github.com/DavidHDev/react-bits)
is available in multiple variants. In an existing configured React project,
from its root, the upstream README documents the following registry command;
review the files and dependencies it adds. This command was not executed here.

```bash
npx shadcn@latest add @react-bits/SplitText-TS-TW
```

**License:** [MIT with Commons Clause](https://github.com/DavidHDev/react-bits/blob/main/LICENSE.md),
not unrestricted MIT. The stated terms permit commercial applications and
client work but restrict selling or redistributing the components themselves.
Retain the required notices and inspect the actual terms for the intended use.
Pro content has separate conditions; do not apply the free repository's terms
to it.

## 3. Aceternity UI

**Use for:** copyable React interface components and visual effects. The
[technical reference](https://ui.aceternity.com/llms-full.txt) describes
React/Next.js, Tailwind, Motion, and shadcn CLI workflows. Select a component
in the [catalog](https://ui.aceternity.com/) and use its own installation and
dependency instructions; compatibility with a different stack requires a
component-by-component assessment.

**License:** the [item license](https://ui.aceternity.com/licence) permits
personal and client end products, including commercial distribution, but
restricts source-item redistribution and marketplace themes or templates.
It is labeled Pro while describing items purchased or downloaded. The
[website terms](https://ui.aceternity.com/terms) use broader restrictions on
copying. Confirm which terms apply to a particular free or paid item and
resolve any ambiguity with the publisher; third-party materials may differ.

## 4. Magic UI

**Use for:** editable React components and motion-oriented presentation
patterns. The [catalog](https://magicui.design/) describes React, TypeScript,
Tailwind CSS, and Motion; use the selected component's documentation to find
its exact installation path and dependencies rather than assuming a universal
package or command.

**License:** the [free repository's MIT license](https://github.com/magicuidesign/magicui/blob/main/LICENSE.md)
requires preservation of copyright and permission notices. The
[Pro license](https://pro.magicui.design/license) is separate and restricts
sharing or transfer, including modified products; it also specifies liquidated
damages for unauthorized redistribution. Check the current terms and the
specific item before using or redistributing it.

## 5. Codrops

**Use for:** learning creative web techniques from articles, demos, and their
associated source repositories. A demo may use different technologies from
another; inspect its own description and source before choosing a dependency
or reproducing an effect. For an example with separately licensed assets, see
the [RecordPlayer repository](https://github.com/codrops/RecordPlayer).

**License:** the [licensing page](https://tympanus.net/codrops/licensing) says
downloadable demos default to MIT **unless otherwise specified**. Design
freebies have different restrictions, including restrictions on redistributing
or selling the item or edited versions. An article is not automatically
licensed like a demo; full republication is discouraged. Check the demo's
license, assets, and third-party dependencies individually. The broad MIT
description on the [demos index](https://tympanus.net/codrops/demos) should
not be read as overriding those exceptions.

## 6. shadcn/ui

**Use for:** a project-owned component foundation. The
[documentation](https://ui.shadcn.com/docs) describes source distribution:
components are added to the application and can be edited there rather than
being consumed only as an opaque component package. Styles use Tailwind;
variants can use Base UI or Radix primitives. Follow the relevant framework
and [installation guide](https://ui.shadcn.com/docs/installation) for aliases,
styles, and CLI configuration.

**Example route:** choose a component from the documentation, review the
selected primitive and its generated files, then apply the documented
installation for the existing project. Do not assume a registry component
uses the same primitive, version, accessibility properties, or license as
every other component.

**License:** the [repository is MIT](https://github.com/shadcn-ui/ui/blob/main/LICENSE.md);
preserve the required notices. Independently verify third-party registries,
dependencies, and any assets they add.

## 7. Motion

**Use for:** animation behavior rather than a component catalog. The
[documentation](https://motion.dev/llms.txt) covers JavaScript, React, and
Vue, with framework-specific APIs. For React the
[installation guide](https://motion.dev/docs/react-installation) uses the
`motion` package and the `motion/react` entry point; the
[motion component guide](https://motion.dev/docs/react-motion-component)
separately documents `motion/react-client` for React Server Components.
Check the exact API and framework version before integration.

**License:** the [free library is MIT](https://github.com/motiondivision/motion/blob/main/LICENSE.md),
with the usual notice requirement. [Motion+](https://motion.dev/plus) is a
separate premium offering: its FAQ distinguishes MIT APIs and examples from
restricted assets such as FX. Its [terms](https://motion.dev/terms) also
address premium redistribution. Check the particular asset and whether a
Builder's Licence applies before distributing source or reselling capabilities.

## 8. Skiper UI

**Use for:** React component patterns distributed through a shadcn registry or
manual source copying. The [quick start](https://skiper-ui.com/docs/quick-start)
lists `framer-motion`, `clsx`, `lucide-react`, and `tailwind-merge` in its
manual setup. Inspect each component for additional dependencies and its
actual Motion package version. Pro access is separate.

**License:** the same quick start permits personal and commercial use and
modification, and states that free use requires attribution while Pro does
not. The cited guide does not identify a standard license or specify attribution
placement and complete redistribution terms. Ask the publisher before a use
that depends on those details.

## 9. Motion Primitives

**Use for:** reusable animated React building blocks using Motion and Tailwind
CSS. The [documentation](https://motion-primitives.com/docs) and
[installation source](https://github.com/ibelick/motion-primitives/blob/main/app/docs/installation/page.mdx)
describe CLI and manual approaches. Select a documented component and inspect
its source, dependencies, and project setup; it is not a framework-independent
HTML drop-in.

**License:** the [repository license](https://github.com/ibelick/motion-primitives/blob/main/LICENCE.md)
is MIT. Preserve the applicable notice, and separately check dependencies and
assets.

## 10. Animate UI

**Use for:** animated React primitives and components. The
[repository](https://github.com/imskyleen/animate-ui) describes Motion-based
components using Radix UI, Base UI, and React Aria, and a CLI workflow for
animating installed shadcn components. Check the chosen component's primitive,
dependencies, and installation instructions rather than assuming all three
primitive systems are interchangeable.

**License:** [MIT with a Commons Clause condition](https://github.com/animate-ui/animate-ui/blob/main/LICENSE.md),
not plain MIT. Its terms permit commercial application use but restrict
selling or redistributing the components themselves in original form, alone
or in bundles. Preserve notices and seek clarification for redistribution of
modified components.

## Adoption checklist

1. Record the specific component URL, author, version or commit, retrieval
   date, and license text. Distinguish the catalog's terms from the item's.
2. Identify required framework, primitives, CSS setup, dependencies, and any
   client/server boundary. Install only after checking the target project.
3. Check rights for code, fonts, images, icons, and paid items separately.
   Keep required notices and attribution; do not copy when permission is unclear.
4. Inspect the rendered DOM and test keyboard access, focus, reduced motion,
   contrast, responsiveness, and performance in the target application.
   A visual preview or the name of a primitive is not proof of compliance.
5. Record any publisher clarification and recheck terms before redistribution.

No installation, browser smoke test, accessibility audit, or legal review was
performed for this research.
