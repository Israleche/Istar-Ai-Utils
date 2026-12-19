import { playTick } from './sound.js';

const main = document.getElementById('workspace');
const root = document.documentElement;
const announcement = document.getElementById('announcement');
const appearance = document.getElementById('appearance');
const theme = document.getElementById('theme');
const motion = document.getElementById('reduced-motion');
const glass = document.getElementById('reduced-glass');
const sound = document.getElementById('sound');
const accent = document.getElementById('accent');
const themeColor = document.querySelector('meta[name="theme-color"]');
const themeColors = { dark: '#101112', light: '#f3f2e9', oled: '#000000' };
const systemMotion = matchMedia('(prefers-reduced-motion: reduce)');
const systemGlass = matchMedia('(prefers-reduced-transparency: reduce)');
const storageKey = 'istar-design-lab-appearance';
const stylesheets = new Map();

function loadStyles(file) {
    if (stylesheets.has(file)) return stylesheets.get(file);
    const link = document.createElement('link');
    link.rel = 'stylesheet';
    link.href = file;
    const ready = new Promise((resolve, reject) => {
        link.addEventListener('load', resolve, { once: true });
        link.addEventListener('error', () => {
            stylesheets.delete(file);
            link.remove();
            reject(new Error(`Could not load ${file}`));
        }, { once: true });
    });
    stylesheets.set(file, ready);
    document.head.append(link);
    return ready;
}

async function product(name) {
    const [module] = await Promise.all([import('./products.js'), loadStyles('./products.css')]);
    return module[name];
}

async function lab(name) {
    const [module] = await Promise.all([import('./labs.js'), loadStyles('./labs.css')]);
    return module[name];
}

const routes = {
    inicio: ['Presentación', () => import('./creative.js').then(module => module.mountHome)],
    claw: ['IstarClaw', () => product('mountClaw')],
    cloud: ['IstarCloud', () => product('mountCloud')],
    componentes: ['Componentes', () => lab('mountComponents')],
    movimiento: ['Movimiento', () => lab('mountMotion')],
    materiales: ['Materiales', () => lab('mountMaterials')],
    creativo: ['Creativo', () => import('./creative.js').then(module => module.mountCreative)]
};

function readSettings() {
    try {
        const saved = JSON.parse(localStorage.getItem(storageKey) || '{}');
        return {
            theme: ['dark', 'light', 'oled'].includes(saved?.theme) ? saved.theme : 'dark',
            motion: saved?.motion === true,
            glass: saved?.glass === true,
            sound: saved?.sound === true,
            accent: ['sage', 'lavender', 'butter', 'rose'].includes(saved?.accent) ? saved.accent : 'sage'
        };
    } catch {
        return { theme: 'dark', motion: false, glass: false, sound: false, accent: 'sage' };
    }
}

let settings = readSettings();
let navigations = 0;
let dispose = null;
let current = null;
let currentHash = null;
let entry = null;
const context = {
    motionAllowed: () => root.dataset.motion === 'full',
    announce(text) { announcement.textContent = text; }
};

function renderAppearance() {
    root.dataset.theme = settings.theme;
    if (themeColor) themeColor.content = themeColors[settings.theme] || themeColors.dark;
    root.dataset.motion = settings.motion || systemMotion.matches ? 'reduced' : 'full';
    root.dataset.glass = settings.glass || systemGlass.matches ? 'solid' : 'clear';
    theme.value = settings.theme;
    motion.checked = root.dataset.motion === 'reduced';
    glass.checked = root.dataset.glass === 'solid';
    sound.checked = settings.sound;
    accent.value = settings.accent;
    if (settings.accent === 'sage') delete root.dataset.accent;
    else root.dataset.accent = settings.accent;
    motion.disabled = systemMotion.matches;
    glass.disabled = systemGlass.matches;
    if (!context.motionAllowed()) entry?.cancel();
    document.dispatchEvent(new Event('istar:appearance'));
}

function saveAppearance() {
    settings = { theme: theme.value, motion: systemMotion.matches ? settings.motion : motion.checked, glass: systemGlass.matches ? settings.glass : glass.checked, sound: sound.checked, accent: accent.value };
    try {
        localStorage.setItem(storageKey, JSON.stringify(settings));
    } catch {
        // Session controls still work when browser storage is unavailable.
    }
    renderAppearance();
}

function revealActiveRoute() {
    const rail = document.querySelector('.lab-rail nav');
    const activeLink = rail?.querySelector('[aria-current="page"]');
    if (!rail || !activeLink || rail.scrollWidth <= rail.clientWidth) return;
    const bounds = rail.getBoundingClientRect();
    const activeBounds = activeLink.getBoundingClientRect();
    // Leave a 16px inset so the active chip never sits flush against the
    // scrollport edge (which used to amputate the previous chip mid-word).
    const offset = activeBounds.left < bounds.left + 16 ? activeBounds.left - bounds.left - 16
        : activeBounds.right > bounds.right - 16 ? activeBounds.right - bounds.right + 16 : 0;
    if (offset) rail.scrollBy({ left: offset, behavior: 'auto' });
}

async function navigate() {
    const hash = location.hash.slice(1);
    if (hash === 'workspace' && current) {
        navigations++;
        main.removeAttribute('aria-busy');
        return;
    }
    const [routeName, query = ''] = hash.split('?');
    const name = Object.hasOwn(routes, routeName) ? routeName : 'inicio';
    const params = new URLSearchParams(query);
    if (hash === currentHash) {
        navigations++;
        main.removeAttribute('aria-busy');
        return;
    }
    const revision = ++navigations;
    const [title, load] = routes[name];
    main.setAttribute('aria-busy', 'true');
    let previousIntact = true;
    const mountCleanups = [];
    const cleanupMount = () => {
        while (mountCleanups.length) {
            try { mountCleanups.pop()(); } catch (error) { console.error('Error al liberar recursos de la superficie', error); }
        }
    };
    try {
        const mount = await load();
        if (revision !== navigations) return;
        const hadView = Boolean(current);
        const previousDispose = dispose;
        dispose = null;
        previousIntact = false;
        if (typeof previousDispose === 'function') previousDispose();
        entry?.cancel();
        main.replaceChildren();
        const view = document.createElement('div');
        if (name !== 'inicio') view.className = 'surface-page';
        main.append(view);
        const mountedDispose = mount(view, { ...context, routeParams: params, onCleanup: callback => mountCleanups.push(callback) });
        dispose = () => {
            try { if (typeof mountedDispose === 'function') mountedDispose(); }
            finally { cleanupMount(); }
        };
        current = name;
        currentHash = hash;
        document.title = `${title} · Istar Design Lab`;

        for (const link of document.querySelectorAll('[data-route]')) {
            if (link.dataset.route === name) link.setAttribute('aria-current', 'page');
            else link.removeAttribute('aria-current');
        }
        revealActiveRoute();
        window.scrollTo(0, 0);
        if (hadView) {
            // Programmatic focus only: mark the target so CSS suppresses the
            // focus outline for this focus (a `:focus-visible` check alone is
            // unreliable here — focus after pointer interaction on the nav
            // link can still compute as :focus-visible and ring the whole
            // heading block). The mark is removed on blur; keyboard focus
            // elsewhere keeps its ring.
            const focusTarget = view.querySelector('h1') || main;
            if (focusTarget !== main) focusTarget.tabIndex = -1;
            focusTarget.dataset.programmaticFocus = 'true';
            focusTarget.addEventListener('blur', () => { delete focusTarget.dataset.programmaticFocus; }, { once: true });
            focusTarget.focus({ preventScroll: true });
        }
        if (hadView && context.motionAllowed() && view.animate) {
            entry = view.animate([
                { transform: 'translateY(9px)', opacity: .65 },
                { transform: 'translateY(0)', opacity: 1 }
            ], { duration: 320, easing: 'cubic-bezier(.22,.84,.29,1)' });
        }
        context.announce(title);
        if (hadView && settings.sound) playTick('open');
    } catch (error) {
        if (revision !== navigations) return;
        console.error(error);
        if (!previousIntact && typeof dispose === 'function') {
            const failedDispose = dispose;
            dispose = null;
            try { failedDispose(); } catch (cleanupError) { console.error('Error al liberar la superficie', cleanupError); }
        } else {
            cleanupMount();
        }
        main.querySelector('.route-error')?.remove();
        if (previousIntact && current) {
            history.replaceState(history.state, '', currentHash ? `#${currentHash}` : location.pathname + location.search);
        } else {
            current = null;
            currentHash = null;
            main.replaceChildren();
            for (const link of document.querySelectorAll('[data-route]')) link.removeAttribute('aria-current');
        }
        const notice = document.createElement('p');
        notice.className = 'route-error';
        notice.textContent = 'No se pudo abrir esta superficie. Recarga la página para volver a intentarlo.';
        main.append(notice);
        context.announce(notice.textContent);
    } finally {
        if (revision === navigations) main.removeAttribute('aria-busy');
    }
}

document.getElementById('appearance-open').addEventListener('click', () => appearance.showModal());
document.addEventListener('keydown', event => {
    if (event.key !== ',' || !(event.ctrlKey || event.metaKey) || event.defaultPrevented || event.repeat) return;
    if (event.target instanceof Element && event.target.closest('input, textarea, select, [contenteditable]:not([contenteditable="false"])')) return;
    event.preventDefault();
    appearance.showModal();
});
const palette = document.getElementById('command-palette');
const paletteFilter = document.getElementById('palette-filter');
const paletteLinks = [...palette.querySelectorAll('.palette-list a')];
let paletteActive = null;
function visiblePaletteLinks() {
    return paletteLinks.filter(link => !link.parentElement.hidden);
}
function setPaletteActive(link) {
    paletteActive = link ?? null;
    for (const item of paletteLinks) item.classList.toggle('is-active', item === paletteActive);
}
function resetPaletteActive() {
    setPaletteActive(visiblePaletteLinks()[0] ?? null);
}
function openPalette() {
    paletteFilter.value = '';
    for (const link of paletteLinks) link.parentElement.hidden = false;
    resetPaletteActive();
    if (!palette.open) palette.showModal();
    paletteFilter.focus();
}
document.getElementById('palette-open').addEventListener('click', openPalette);
document.addEventListener('keydown', event => {
    if (event.key.toLowerCase() !== 'k' || !(event.ctrlKey || event.metaKey) || event.defaultPrevented || event.repeat) return;
    if (event.target instanceof Element && event.target.closest('input, textarea, select, [contenteditable]:not([contenteditable="false"])')) return;
    event.preventDefault();
    if (palette.open) palette.close();
    else openPalette();
});
paletteFilter.addEventListener('input', () => {
    const needle = paletteFilter.value.trim().toLocaleLowerCase('es');
    for (const link of paletteLinks) link.parentElement.hidden = Boolean(needle) && !link.textContent.toLocaleLowerCase('es').includes(needle);
    resetPaletteActive();
});
paletteFilter.addEventListener('keydown', event => {
    if (event.key !== 'ArrowDown' && event.key !== 'ArrowUp' && event.key !== 'Enter') return;
    const visible = visiblePaletteLinks();
    if (!visible.length) return;
    const currentIndex = Math.max(0, visible.indexOf(paletteActive));
    if (event.key === 'Enter') {
        event.preventDefault();
        visible[currentIndex].click();
        return;
    }
    event.preventDefault();
    const delta = event.key === 'ArrowDown' ? 1 : -1;
    setPaletteActive(visible[(currentIndex + delta + visible.length) % visible.length]);
});
for (const link of paletteLinks) {
    link.addEventListener('click', () => palette.close());
    link.addEventListener('pointerenter', () => setPaletteActive(link));
    link.addEventListener('focus', () => setPaletteActive(link));
}
document.querySelector('.skip-link').addEventListener('click', event => {
    event.preventDefault();
    main.scrollIntoView({ block: 'start' });
    main.focus({ preventScroll: true });
});
appearance.addEventListener('change', saveAppearance);
systemMotion.addEventListener('change', renderAppearance);
systemGlass.addEventListener('change', renderAppearance);
window.addEventListener('hashchange', navigate);
// Perf: resize fires continuously while dragging a window edge; revealActiveRoute
// reads scroll sizes + rects, so run it at most once per frame.
let railRevealFrame = 0;
window.addEventListener('resize', () => {
    if (railRevealFrame) return;
    railRevealFrame = requestAnimationFrame(() => { railRevealFrame = 0; revealActiveRoute(); });
});
document.addEventListener('click', event => {
    if (!settings.sound || !event.target.closest('button, a')) return;
    playTick();
});
renderAppearance();
navigate();
