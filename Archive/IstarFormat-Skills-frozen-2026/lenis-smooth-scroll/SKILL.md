---
name: lenis-smooth-scroll
description: 'Evaluate and integrate optional Lenis smooth scroll in web projects, including vanilla and React setup, anchors, nested scroll, and reduced-motion support.'
metadata:
  opencode/autoinvoke: false
---

# Lenis Smooth Scroll

Librería opcional de scroll suave. El scroll nativo es suficiente si cumple la
experiencia; comprueba las dependencias del proyecto antes de añadir Lenis.
Documentación oficial: https://github.com/darkroomengineering/lenis

## Setup rápido

```js
// Vanilla — incluye raf automático y anchors interpolados
import Lenis from 'lenis';
import 'lenis/dist/lenis.css';

const lenis = new Lenis({ autoRaf: true, anchors: true });
// Al desmontar: lenis.destroy();
```

```jsx
// React
import { ReactLenis } from 'lenis/react';
import 'lenis/dist/lenis.css';
<ReactLenis root />
```

Importa el CSS recomendado por Lenis como arriba; consulta la documentación
oficial para instalaciones sin bundler y sincronización con otros motores.

## Recursos y alcance

- Las referencias `portal/demos/` pertenecen a IstarClaw, no a este repositorio.
  Comprueba el checkout y su manifiesto antes de reutilizar archivos o asumir
  que ya está instalado.

## Opciones clave

| Opción | Uso |
|--------|-----|
| `autoRaf` | true = maneja su propio requestAnimationFrame |
| `anchors` | true u objeto `{offset, onComplete}` para links #hash |
| `wrapper` / `content` | scrollear un contenedor específico, no window |
| `allowNestedScroll` | no romper modales/tablas con scroll interno |
| `duration` + `easing` | afinar la curva del scroll |

## Decisiones por defecto en proyectos Istar

1. Usa scroll nativo por defecto; añade Lenis solo si aporta al diseño y funciona con el contenido y dispositivos objetivo.
2. Prueba grids y modales con scroll interno; usa `allowNestedScroll` o los atributos de exclusión de Lenis cuando corresponda.
3. Si se usa con Rive u otro motor, sincroniza solo cuando la experiencia lo requiera y evita controladores de scroll en conflicto.
4. Respeta `prefers-reduced-motion`: usa scroll nativo sin suavizado para quien lo solicite. Reacciona a cambios de preferencia, destruye la instancia activa o desmonta `ReactLenis`, y comprueba anclas y scroll anidado en ambos modos.
5. Evita combinar suavizado CSS y Lenis sobre el mismo scroll.
