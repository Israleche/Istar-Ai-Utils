const NS = 'http://www.w3.org/2000/svg';
const icon = name => `<svg class="lab-icon" aria-hidden="true"><use href="#istar-${name}"/></svg>`;
let motionEngine;
function loadMotionEngine() {
    if (!motionEngine) {
        const load = src => new Promise((resolve, reject) => {
            const script = document.createElement('script');
            script.src = src;
            script.onload = resolve;
            script.onerror = () => { script.remove(); reject(new Error(`Could not load ${src}`)); };
            document.head.append(script);
        });
        motionEngine = (window.gsap ? Promise.resolve() : load('./gsap.min.js'))
            .then(() => window.ScrollTrigger ? undefined : load('./ScrollTrigger.min.js'))
            .catch(error => { motionEngine = null; throw error; });
    }
    return motionEngine;
}
const directions = {
    meridiano: 'Meridiano',
    archivo: 'Archivo',
    umbral: 'Umbral'
};

function atlasField(host, motionAllowed, { interactive = false, rows = null, onAim = null } = {}) {
    const compact = window.matchMedia?.('(max-width: 700px)').matches;
    const rowCount = Math.max(2, rows ?? (compact ? 17 : 26));
    const columnCount = compact ? 25 : 37;
    // Canvas 2D strokes repaint far cheaper than mutating 26 SVG path
    // attributes per frame (each mutation invalidates SVG layout/paint over
    // the whole field). Same profiles/math as the previous SVG version;
    // only the rasterizer changes.
    const canvas = document.createElement('canvas');
    canvas.setAttribute('aria-hidden', 'true');
    host.append(canvas);
    const ctx = canvas.getContext('2d');
    const columns = Array.from({ length: columnCount }, (_, index) => {
        const ratio = index / (columnCount - 1);
        return { ratio, x: 45 + 628 * ratio };
    });
    const lines = Array.from({ length: rowCount }, (_, row) => {
        const fraction = row / (rowCount - 1);
        const baseline = 94 + fraction * 260;
        const bias = (fraction - .5) * 52;
        const profile = columns.map(({ ratio }) => {
            const wave = Math.sin(ratio * 6.2 + fraction * 2.1) * (18 + 34 * fraction);
            const rise = 53 * (ratio - .55) ** 2 - 24 * ratio;
            return baseline + wave + rise;
        });
        return { profile, baseline, bias, opacity: .18 + Math.sin(fraction * Math.PI) * .54 };
    });

    const point = { x: 405, y: 224 };
    const target = { ...point };
    let tension = 1;
    let frame = 0;
    let pointerFrame = 0;
    let pendingPoint = null;
    let last = 0;
    let disposed = false;
    const spread = new Float32Array(columns.length);
    let drawnX = NaN;
    let drawnY = NaN;
    let accent = '#c1e3ae';
    let lineColor = '#454b4c';
    let axisAlpha = 1;
    let cachedRect = null;
    let rectDirty = true;

    function readColors() {
        const styles = getComputedStyle(host);
        // Field colors come from CSS custom properties so scenes can restate
        // them (the hero specimen draws --on-accent on the accent surface).
        accent = styles.getPropertyValue('--field-color').trim() || styles.getPropertyValue('--accent').trim() || accent;
        lineColor = styles.getPropertyValue('--field-axis-color').trim() || styles.getPropertyValue('--line').trim() || lineColor;
        const parsedAxisAlpha = Number.parseFloat(styles.getPropertyValue('--field-axis-alpha'));
        axisAlpha = Number.isFinite(parsedAxisAlpha) ? parsedAxisAlpha : 1;
    }
    function getCachedRect() {
        if (rectDirty || !cachedRect) {
            cachedRect = canvas.getBoundingClientRect();
            rectDirty = false;
        }
        return cachedRect;
    }
    function resizeCanvas() {
        const rect = host.getBoundingClientRect();
        const dpr = Math.min(window.devicePixelRatio || 1, 1.75);
        const width = Math.max(1, Math.round(rect.width * dpr));
        const height = Math.max(1, Math.round(rect.height * dpr));
        if (canvas.width !== width || canvas.height !== height) {
            canvas.width = width;
            canvas.height = height;
        }
        rectDirty = true;
        draw(true);
    }
    function draw(force = false) {
        if (!ctx || disposed) return;
        // No distance-based skipping at visible scales: at slow pointer
        // speeds it turned the easing into steps (tirones). Canvas strokes
        // are cheap enough to redraw nearly every tick; only sub-half-pixel
        // settle tails (<0.25 units ≈ <0.4px on screen) skip, and settled
        // snaps/tension changes always render (force=true).
        if (!force && Math.abs(point.x - drawnX) < .25 && Math.abs(point.y - drawnY) < .25) return;
        drawnX = point.x;
        drawnY = point.y;
        const width = canvas.width;
        const height = canvas.height;
        if (!width || !height) return;
        const scale = Math.min(width / 720, height / 460);
        if (!scale) return;
        ctx.setTransform(1, 0, 0, 1, 0, 0);
        ctx.clearRect(0, 0, width, height);
        ctx.translate((width - 720 * scale) / 2, (height - 460 * scale) / 2);
        ctx.scale(scale, scale);
        ctx.save();
        ctx.strokeStyle = lineColor;
        ctx.globalAlpha = axisAlpha;
        ctx.lineWidth = .95;
        ctx.setLineDash([3, 6]);
        ctx.beginPath();
        ctx.moveTo(50, 230);
        ctx.lineTo(675, 230);
        ctx.moveTo(405, 30);
        ctx.lineTo(405, 422);
        ctx.stroke();
        ctx.restore();
        for (let i = 0; i < columns.length; i++) {
            const distance = (columns[i].x - point.x) / 146;
            spread[i] = Math.exp(-(distance ** 2));
        }
        ctx.strokeStyle = accent;
        ctx.lineWidth = interactive ? 1.2 : 1.25;
        ctx.setLineDash([]);
        for (const { profile, baseline, bias, opacity } of lines) {
            const amplitude = ((point.y - baseline) * .47 + bias) * tension;
            ctx.globalAlpha = interactive ? .55 : opacity;
            ctx.beginPath();
            for (let i = 0; i < columns.length; i++) {
                const y = profile[i] + spread[i] * amplitude;
                if (i === 0) ctx.moveTo(columns[i].x, y);
                else ctx.lineTo(columns[i].x, y);
            }
            ctx.stroke();
        }
        ctx.globalAlpha = 1;
        ctx.fillStyle = accent;
        ctx.beginPath();
        ctx.moveTo(point.x, point.y - 10);
        ctx.lineTo(point.x + 3, point.y - 3);
        ctx.lineTo(point.x + 10, point.y);
        ctx.lineTo(point.x + 3, point.y + 3);
        ctx.lineTo(point.x, point.y + 10);
        ctx.lineTo(point.x - 3, point.y + 3);
        ctx.lineTo(point.x - 10, point.y);
        ctx.lineTo(point.x - 3, point.y - 3);
        ctx.closePath();
        ctx.fill();
    }

    function tick(now) {
        const dt = Math.min(100, now - last);
        last = now;
        const factor = 1 - Math.exp(-dt / 90);
        point.x += (target.x - point.x) * factor;
        point.y += (target.y - point.y) * factor;
        let settled = false;
        if (!motionAllowed() || Math.hypot(target.x - point.x, target.y - point.y) < .45) {
            Object.assign(point, target);
            frame = 0;
            settled = true;
        } else {
            frame = requestAnimationFrame(tick);
        }
        // The settled snap must render exactly at the target: force the draw so
        // marker/field never sit up to ~1 unit away from the synced sliders.
        draw(settled);
    }

    function aim(x, y) {
        target.x = x;
        target.y = y;
        onAim?.(x, y);
        if (!motionAllowed()) {
            cancelAnimationFrame(frame);
            frame = 0;
            Object.assign(point, target);
            draw(true);
        } else if (!frame) {
            last = performance.now();
            frame = requestAnimationFrame(tick);
        }
    }

    function aimAtClient(clientX, clientY) {
        const rect = getCachedRect();
        if (!rect.width || !rect.height) return;
        const scale = Math.min(rect.width / 720, rect.height / 460);
        if (!scale) return;
        const offsetX = rect.left + (rect.width - 720 * scale) / 2;
        const offsetY = rect.top + (rect.height - 460 * scale) / 2;
        aim(Math.max(110, Math.min(620, (clientX - offsetX) / scale)), Math.max(105, Math.min(340, (clientY - offsetY) / scale)));
    }

    const handlePointerMove = event => {
        if (event.pointerType === 'touch') return;
        if (!pendingPoint) pendingPoint = { x: 0, y: 0 };
        pendingPoint.x = event.clientX;
        pendingPoint.y = event.clientY;
        if (!pointerFrame) {
            pointerFrame = requestAnimationFrame(() => {
                pointerFrame = 0;
                const pointToAim = pendingPoint;
                pendingPoint = null;
                if (pointToAim) aimAtClient(pointToAim.x, pointToAim.y);
            });
        }
    };
    const handlePointerLeave = () => {
        cancelAnimationFrame(pointerFrame);
        pointerFrame = 0;
        pendingPoint = null;
        aim(405, 224);
    };
    if (interactive) {
        canvas.addEventListener('pointermove', handlePointerMove);
        canvas.addEventListener('pointerleave', handlePointerLeave);
    }
    const markRectDirty = () => { rectDirty = true; };
    const refreshColors = () => { readColors(); draw(true); };
    const resizeObserver = typeof ResizeObserver === 'function' ? new ResizeObserver(() => resizeCanvas()) : null;
    resizeObserver?.observe(host);
    window.addEventListener('resize', markRectDirty, { passive: true });
    window.addEventListener('scroll', markRectDirty, { passive: true });
    document.addEventListener('istar:appearance', refreshColors);
    readColors();
    resizeCanvas();
    return {
        available: Boolean(ctx),
        aim,
        aimAtClient,
        changeTension(value) { tension = value; draw(true); },
        dispose() {
            if (disposed) return;
            disposed = true;
            cancelAnimationFrame(frame);
            cancelAnimationFrame(pointerFrame);
            resizeObserver?.disconnect();
            window.removeEventListener('resize', markRectDirty);
            window.removeEventListener('scroll', markRectDirty);
            document.removeEventListener('istar:appearance', refreshColors);
            canvas.removeEventListener('pointermove', handlePointerMove);
            canvas.removeEventListener('pointerleave', handlePointerLeave);
        }
    };
}

export function mountHome(host, context) {
    host.innerHTML = `
        <section class="atlas" aria-labelledby="home-title">
            <div class="atlas-edition"><span>ISTAR / DESIGN LAB</span><span>IDENTIDAD EN EXPLORACIÓN · 01—07</span><span>CLAW · CLOUD · CATÁLOGO</span><span>7 SUPERFICIES · 3 DIRECCIONES</span></div>
            <div class="atlas-art-frame" aria-hidden="true">
                <div class="atlas-art-meta"><span>CAMPO DE RESPUESTA</span><span>FIG. 01</span></div>
                <span class="atlas-art-word">pulso</span>
                <div class="atlas-art"></div><div class="atlas-pill"><span>Sistema<br>vivo</span><span class="atlas-pill-icon">${icon('orbit')}</span></div>
                <div class="atlas-art-caption"><span>FORMA / MOVIMIENTO / CONTEXTO</span><span>↗</span></div>
            </div>
            <header class="atlas-head">
                <h1 id="home-title">Diseñar <br>para <em>responder.</em></h1>
                <p>Una misma identidad para conversar con un agente, operar infraestructura y explorar nuevas formas de interacción.</p>
                <p class="atlas-gloss"><span>[ istar ], sustantivo</span><span>1. Una identidad que responde.</span><span>2. Un sistema, muchas formas.</span></p>
            </header>
            <div class="atlas-index-label"><span>EXPLORAR EL SISTEMA</span><span>SELECCIONA UNA DIRECCIÓN ↓</span></div>
            <div class="atlas-options" aria-label="Entradas al laboratorio">
                <a class="atlas-line" href="#claw" data-coordinate="285,212"><strong>IstarClaw</strong><span>Conversar con agentes</span>${icon('arrow')}</a>
                <a class="atlas-line" href="#cloud" data-coordinate="424,174"><strong>IstarCloud</strong><span>Operar infraestructura</span>${icon('arrow')}</a>
                <a class="atlas-line" href="#creativo" data-coordinate="533,260"><strong>Dirección artística</strong><span>Comparar tres experimentos</span>${icon('arrow')}</a>
            </div>
        </section>
        <div class="atlas-notes">
            <span class="atlas-plus" aria-hidden="true">+</span>
            <p>Istar Design Lab · Propuesta de identidad</p>
            <span class="atlas-scroll-cue">Desliza para explorar ↓</span>
            <span class="atlas-plus" aria-hidden="true">+</span>
        </div>
        <section class="story-intro story-section" aria-labelledby="story-title">
            <div class="story-index"><span>01 / UNA IDENTIDAD, MUCHAS FORMAS</span><span>ISTAR — SISTEMA VIVO</span></div>
            <div class="story-heading"><h2 id="story-title">Lo complejo puede sentirse <em>natural.</em></h2><p>Una familia de experiencias conectadas por la claridad, el detalle y el movimiento. Cada producto tiene su propio carácter; todos hablan el mismo lenguaje.</p></div>
            <div class="story-signal" aria-hidden="true"><svg viewBox="0 0 1000 200" preserveAspectRatio="none"><path d="M0 100 H165 C235 100 240 30 315 30 S400 170 475 170 S555 58 620 58 S715 100 1000 100"/><path class="signal-accent" d="M0 100 H165 C235 100 240 30 315 30 S400 170 475 170 S555 58 620 58 S715 100 1000 100"/></svg><span>INTERACCIÓN / CONTINUIDAD / RESPUESTA</span></div>
        </section>
        <div class="story-marquee" aria-hidden="true"><div class="story-marquee-track"><span>Diseñar para responder · </span><span>Diseñar para responder · </span><span>Diseñar para responder · </span><span>Diseñar para responder · </span></div></div>
        <section class="story-interaction story-section" aria-labelledby="interaction-title">
            <div class="story-index"><span>EN PRÁCTICA / ISTARCLOUD</span><span>UNA DECISIÓN INFORMADA</span></div>
            <div class="interaction-layout">
                <div class="interaction-copy"><p class="interaction-kicker">UNA SEÑAL, TRES MOMENTOS</p><h2 id="interaction-title">Entender antes<br><em>de actuar.</em></h2><p>Un servicio muestra latencia elevada. Revisa la señal, compárala y decide el siguiente paso en una simulación local.</p>
                    <div class="interaction-choices" role="group" aria-label="Etapas de la revisión">
                        <button type="button" aria-pressed="true" data-intent="explore"><span>01</span> Revisar la señal ${icon('arrow')}</button>
                        <button type="button" aria-pressed="false" data-intent="focus"><span>02</span> Comparar el contexto ${icon('arrow')}</button>
                        <button type="button" aria-pressed="false" data-intent="create"><span>03</span> Elegir el siguiente paso ${icon('arrow')}</button>
                    </div>
                    <a class="story-cta intent-open-cloud" href="#cloud?service=index">Ver Índice en el panel simulado ${icon('arrow')}</a>
                </div>
                <div class="intent-stage" data-current-intent="explore">
                    <div class="intent-stage-meta"><span>ISTARCLOUD / REVISIÓN</span><span>DATOS SIMULADOS</span></div>
                    <svg class="intent-flow" viewBox="0 0 600 420" aria-hidden="true" preserveAspectRatio="xMidYMid meet"><defs><linearGradient id="intent-gradient" x1="0" x2="1" y1="0" y2="1"><stop stop-color="var(--accent)" stop-opacity=".04"/><stop offset=".55" stop-color="var(--accent)" stop-opacity=".8"/><stop offset="1" stop-color="var(--accent)" stop-opacity=".08"/></linearGradient></defs><path class="intent-path intent-path-back" d="M-30 300 C130 340 165 90 320 135 S455 270 630 78"/><path class="intent-path intent-path-front" d="M-30 300 C130 340 165 90 320 135 S455 270 630 78"/><circle class="intent-point" cx="320" cy="135" r="5"/></svg>
                    <div class="intent-glass"><span class="intent-label">01 / SEÑAL</span><strong class="intent-title">Una región más lenta.</strong><span class="intent-description">Índice en Europa registra 186 ms de latencia en esta muestra.</span><dl class="intent-evidence"><div><dt>Servicio</dt><dd class="intent-service">Índice / Europa</dd></div><div><dt>Señal</dt><dd class="intent-reading">186 ms</dd></div></dl><div class="intent-progress" aria-hidden="true"><i></i><i></i><i></i></div></div>
                    <p class="intent-footnote">Responde a tu elección · Sin conexiones externas</p>
                </div>
            </div>
        </section>
        <section class="story-products story-section" aria-labelledby="products-title">
            <div class="story-index"><span>02 / ECOSISTEMA</span><span>DISEÑADO PARA EL CONTEXTO</span></div>
            <div class="story-section-head"><h2 id="products-title">Distintos propósitos.<br><em>Una misma intención.</em></h2><p>El sistema se adapta a la tarea: más expresivo al descubrir, más tranquilo cuando necesitas concentrarte.</p></div>
            <div class="story-product-grid">
                <a class="story-product story-claw" href="#claw"><div class="story-product-top"><span>01 / INTELIGENCIA</span>${icon('arrow')}</div><div class="story-visual story-conversation" aria-hidden="true"><div class="story-conversation-window"><div class="story-conversation-bar"><span>${icon('mark')} ISTARCLAW / CONVERSACIÓN</span><span>SIMULACIÓN</span></div><div class="story-message"><small>TÚ</small><span>¿Por dónde empezamos?</span></div><div class="story-reply"><svg class="lab-icon"><use href="#istar-mark"/></svg><div><small>LUMEN</small><span>Primero, hagamos espacio para las ideas.</span><b>Explorar juntos ${icon('arrow')}</b></div></div><div class="story-message story-message-second"><small>TÚ</small><span>Que quepa en una semana.</span></div><div class="story-context"><span>Atlas · Planificación</span><span>Sin conexiones</span><span>Simulado</span></div></div></div><div><h3>IstarClaw</h3><p>Una conversación que deja espacio para pensar.</p><span class="story-link">Explorar la aplicación ${icon('arrow')}</span></div></a>
                <a class="story-product story-cloud" href="#cloud"><div class="story-product-top"><span>02 / INFRAESTRUCTURA</span>${icon('arrow')}</div><div class="story-visual story-telemetry" aria-hidden="true"><div class="story-metric"><small>ESTADO DEL SISTEMA</small><strong>En equilibrio <b>${icon('arrow')}</b></strong><svg viewBox="0 0 360 90" preserveAspectRatio="none"><path pathLength="100" d="M0 70 C35 65 35 52 68 57 S115 32 145 43 S180 21 215 30 S270 16 300 24 S330 12 360 14"/></svg><div class="story-metric-row"><span>Operativos<b>4 / 6</b></span><span>Latencia<b>89 ms</b></span><span>Degradado<b>Índice</b></span></div></div></div><div><h3>IstarCloud</h3><p>Visibilidad para actuar con confianza.</p><span class="story-link">Explorar el panel ${icon('arrow')}</span></div></a>
            </div>
        </section>
        <section class="story-material story-section" aria-labelledby="material-title"><div class="story-index"><span>03 / MATERIAL Y MOVIMIENTO</span><span>LOS DETALLES IMPORTAN</span></div><div class="story-material-layout"><div><h2 id="material-title">La tecnología también puede ser <em>tangible.</em></h2><p>Superficies que dejan respirar el contenido, transiciones que orientan y luz que responde al contexto. El efecto siempre está al servicio de la experiencia.</p><a class="story-cta" href="#materiales">Explorar materiales ${icon('arrow')}</a></div><div class="story-glass-scene" aria-hidden="true"><span class="story-scene-corner corner-tl">Material / Luz y superficie</span><span class="story-scene-corner corner-br">Vista en vivo</span><div class="story-ring"></div><div class="story-ring ring-b"></div><span class="story-scroll-badge">MAT · 01</span><div class="story-glass-card card-back"><svg class="lab-icon"><use href="#istar-mark"/></svg><span>Superficie mate</span><small>Material / 02</small></div><div class="story-glass-card card-front"><svg class="lab-icon"><use href="#istar-mark"/></svg><span>Una capa de claridad</span><small>Material / 01 · Vidrio líquido</small><div class="story-glass-meta"><span>Refracción 24 px</span><span>Borde 30 px</span><span>Foco 1.5 n</span></div></div></div></div></section>
        <div class="story-giant-wrap" aria-hidden="true"><div class="story-giant">ISTAR</div></div>
        <div class="story-footer-strip" aria-hidden="true"><span>Presentación</span><span>IstarClaw</span><span>IstarCloud</span><span>Componentes</span><span>Movimiento</span><span>Materiales</span><span>Creativo</span></div>
        <footer class="story-footer"><div><svg class="lab-icon"><use href="#istar-mark"/></svg><h2>Hecho <span class="footer-note">con intención</span><br><span class="footer-indent">para <em>sentirse</em></span><br><span class="footer-indent footer-indent-2"><em>bien.</em></span></h2></div><div><p>Una identidad en evolución para experiencias que se sienten Istar.</p><a href="#componentes" class="story-cta">Abrir catálogo ${icon('arrow')}</a><a href="#movimiento" class="story-cta">Ver movimiento ${icon('arrow')}</a></div><small>ISTAR DESIGN LAB / EXPLORACIÓN VISUAL</small></footer>`;
    const field = atlasField(host.querySelector('.atlas-art'), context.motionAllowed);
    context.onCleanup?.(() => field.dispose());
    const hero = host.querySelector('.atlas');
    function restoreField() {
        const focused = hero.querySelector('.atlas-line:focus');
        field.aim(...(focused ? focused.dataset.coordinate.split(',').map(Number) : [405, 224]));
    }
    let heroPointerFrame = 0;
    let heroPointer = null;
    // Perf: ':focus-visible' state is sampled on focus and re-sampled on
    // keydown/pointerdown at hero level (a UA can reclassify modality while
    // focus is retained) instead of running a querySelector on every
    // pointermove event before the rAF throttle.
    let heroLinkFocusVisible = false;
    const resampleHeroFocusVisible = () => {
        const focused = hero.querySelector('.atlas-line:focus');
        heroLinkFocusVisible = Boolean(focused && focused.matches(':focus-visible'));
    };
    hero.addEventListener('keydown', resampleHeroFocusVisible);
    hero.addEventListener('pointerdown', resampleHeroFocusVisible);
    hero.addEventListener('pointermove', event => {
        if (!context.motionAllowed() || event.pointerType === 'touch' || event.target.closest('.atlas-line') || heroLinkFocusVisible) return;
        if (!heroPointer) heroPointer = { x: 0, y: 0 };
        heroPointer.x = event.clientX;
        heroPointer.y = event.clientY;
        if (!heroPointerFrame) {
            heroPointerFrame = requestAnimationFrame(() => {
                heroPointerFrame = 0;
                const pointToAim = heroPointer;
                heroPointer = null;
                if (pointToAim) field.aimAtClient(pointToAim.x, pointToAim.y);
            });
        }
    });
    hero.addEventListener('pointerleave', () => {
        cancelAnimationFrame(heroPointerFrame);
        heroPointerFrame = 0;
        heroPointer = null;
        restoreField();
    });
    for (const link of host.querySelectorAll('[data-coordinate]')) {
        const coordinates = link.dataset.coordinate.split(',').map(Number);
        link.addEventListener('focus', () => { heroLinkFocusVisible = link.matches(':focus-visible'); cancelAnimationFrame(heroPointerFrame); heroPointerFrame = 0; heroPointer = null; field.aim(...coordinates); });
        link.addEventListener('pointerenter', () => { cancelAnimationFrame(heroPointerFrame); heroPointerFrame = 0; heroPointer = null; field.aim(...coordinates); });
        link.addEventListener('blur', () => { heroLinkFocusVisible = false; field.aim(405, 224); });
        link.addEventListener('pointerleave', restoreField);
    }
    const intents = {
        explore: { label: '01 / SEÑAL', title: 'Una región más lenta.', description: 'Índice en Europa registra 186 ms de latencia en esta muestra.', service: 'Índice / Europa', reading: '186 ms', path: 'M-30 300 C130 340 165 90 320 135 S455 270 630 78', x: 320, y: 135 },
        focus: { label: '02 / CONTEXTO', title: 'Compara sin suponer.', description: 'La pasarela de México es otro servicio: su latencia aporta contexto, no identifica la causa.', service: 'Europa / México', reading: '186 / 43 ms', path: 'M-30 145 C130 145 195 235 310 235 S455 145 630 145', x: 310, y: 235 },
        create: { label: '03 / DECISIÓN', title: 'Revisar antes de actuar.', description: 'Consulta el detalle y el historial. Esta demostración no modifica infraestructura.', service: 'Índice / Europa', reading: 'Revisión sugerida', path: 'M-30 320 C140 320 130 250 260 250 S405 85 630 85', x: 260, y: 250 }
    };
    const intentStage = host.querySelector('.intent-stage');
    const intentPaths = intentStage.querySelectorAll('.intent-path');
    const intentPoint = intentStage.querySelector('.intent-point');
    let intentAnimation;
    function selectIntent(button) {
        const intent = intents[button.dataset.intent];
        if (!intent || intentStage.dataset.currentIntent === button.dataset.intent) return;
        intentStage.dataset.currentIntent = button.dataset.intent;
        for (const choice of host.querySelectorAll('[data-intent]')) choice.setAttribute('aria-pressed', String(choice === button));
        intentStage.querySelector('.intent-label').textContent = intent.label;
        intentStage.querySelector('.intent-title').textContent = intent.title;
        intentStage.querySelector('.intent-description').textContent = intent.description;
        intentStage.querySelector('.intent-service').textContent = intent.service;
        intentStage.querySelector('.intent-reading').textContent = intent.reading;
        intentAnimation?.kill();
        if (context.motionAllowed() && window.gsap) {
            intentAnimation = window.gsap.timeline({ defaults: { duration: .8, ease: 'power3.inOut' } })
                .to(intentPaths, { attr: { d: intent.path } }, 0)
                .to(intentPoint, { attr: { cx: intent.x, cy: intent.y } }, 0)
                .fromTo(intentStage.querySelector('.intent-glass'), { y: 10 }, { y: 0, duration: .5 }, 0);
        } else {
            for (const path of intentPaths) path.setAttribute('d', intent.path);
            intentPoint.setAttribute('cx', intent.x);
            intentPoint.setAttribute('cy', intent.y);
        }
        context.announce(`${intent.title} ${intent.description} Servicio: ${intent.service}. Señal: ${intent.reading}.`);
    }
    for (const button of host.querySelectorAll('[data-intent]')) button.addEventListener('click', () => selectIntent(button));
    let alive = true;
    let animationContext;
    let motionRevision = 0;
    let lastMotion = context.motionAllowed();
    // Reveal fallback: GSAP `from` tweens hide their targets until the
    // ScrollTrigger plays; on a fast scroll (or a missed trigger) that left
    // sections at opacity 0. An observer (generous rootMargin) plus bounded
    // timeouts force the final visible state, so content is never stuck
    // invisible. With reduced motion setupMotion returns before any tween
    // is created and the content is visible directly.
    let revealObserver = null;
    const revealTimers = new Set();
    function clearRevealFallback() {
        revealObserver?.disconnect();
        revealObserver = null;
        for (const timer of revealTimers) clearTimeout(timer);
        revealTimers.clear();
    }
    function forceRevealVisible(targets) {
        if (!window.gsap || !targets?.length) return;
        window.gsap.killTweensOf(targets);
        window.gsap.set(targets, { clearProps: 'opacity,transform' });
    }
    function scheduleRevealForce(targets, delay) {
        if (!window.gsap) return;
        const timer = setTimeout(() => { revealTimers.delete(timer); forceRevealVisible(targets); }, delay);
        revealTimers.add(timer);
    }
    async function setupMotion() {
        const revision = ++motionRevision;
        animationContext?.revert();
        animationContext = null;
        clearRevealFallback();
        if (!context.motionAllowed()) return;
        try {
            await loadMotionEngine();
            if (!alive || revision !== motionRevision || !context.motionAllowed()) return;
            const { gsap, ScrollTrigger } = window;
            if (!gsap || !ScrollTrigger) return;
            gsap.registerPlugin(ScrollTrigger);
            animationContext = gsap.context(() => {
                const revealGroups = [];
                for (const section of host.querySelectorAll('.story-section')) {
                    const targets = [...section.querySelectorAll('.story-heading, .story-section-head, .story-visual, .story-glass-card, .story-signal')];
                    if (!targets.length) continue;
                    revealGroups.push({ section, targets });
                    // Short entrance only: <=.55s + small stagger, triggered
                    // early ('top 85%') so a section is already settling as it
                    // arrives instead of reading as empty for over a second.
                    gsap.from(targets, { y: 12, opacity: 0, duration: .55, stagger: .06, ease: 'power3.out', scrollTrigger: { trigger: section, start: 'top 85%', once: true } });
                }
                if (revealGroups.length && 'IntersectionObserver' in window) {
                    revealObserver = new IntersectionObserver(entries => {
                        for (const entry of entries) {
                            if (!entry.isIntersecting) continue;
                            const group = revealGroups.find(item => item.section === entry.target);
                            if (group) scheduleRevealForce(group.targets, 900);
                            revealObserver?.unobserve(entry.target);
                        }
                    }, { rootMargin: '240px 0px' });
                    for (const { section } of revealGroups) revealObserver.observe(section);
                }
                // Hard bound: 1.5s after setup every target reaches its final
                // visible state even if no trigger/observer ever fired.
                scheduleRevealForce(revealGroups.flatMap(group => group.targets), 1500);
                gsap.fromTo('.signal-accent', { strokeDashoffset: 1400 }, { strokeDashoffset: 0, ease: 'none', scrollTrigger: { trigger: '.story-intro', start: 'top 80%', end: 'bottom 45%', scrub: .8 } });
                gsap.fromTo('.story-reply > div', { y: 18 }, { y: 0, ease: 'none', scrollTrigger: { trigger: '.story-conversation', start: 'top 90%', end: 'center 55%', scrub: true } });
                gsap.fromTo('.story-metric path', { strokeDasharray: '100 100', strokeDashoffset: 100 }, { strokeDashoffset: 0, ease: 'none', scrollTrigger: { trigger: '.story-telemetry', start: 'top 90%', end: 'center 55%', scrub: true } });
                // Orbital rings stay static decoration: rotating them would fight their CSS centering on resize.
            }, host);
        } catch (error) {
            console.warn('Motion enhancement unavailable; content remains visible.', error);
        }
    }
    function updateMotionPreference() {
        const allowed = context.motionAllowed();
        if (allowed === lastMotion) return;
        lastMotion = allowed;
        if (!allowed && intentAnimation) {
            intentAnimation.progress(1).kill();
            intentAnimation = null;
        }
        setupMotion();
    }
    document.addEventListener('istar:appearance', updateMotionPreference);
    setupMotion();
    return () => { alive = false; document.removeEventListener('istar:appearance', updateMotionPreference); intentAnimation?.kill(); clearRevealFallback(); animationContext?.revert(); cancelAnimationFrame(heroPointerFrame); field.dispose(); };
}

function mountMeridian(stage, context) {
    stage.innerHTML = `
        <h2>Meridiano</h2>
        <p>Retícula mineral y líneas que ceden alrededor de un punto de atención. Es la dirección provisional de la presentación. Mueve el punto con el puntero o con los controles de posición.</p>
        <div class="meridian-art"></div>
        <div class="creative-range"><label for="field-force">Tensión del campo</label><input type="range" min="0" max="150" value="100" id="field-force"></div>
        <div class="creative-range"><label for="field-x">Posición horizontal</label><input type="range" min="110" max="620" value="405" id="field-x"></div>
        <div class="creative-range"><label for="field-y">Posición vertical</label><input type="range" min="105" max="340" value="224" id="field-y"></div>`;
    const horizontal = stage.querySelector('#field-x');
    const vertical = stage.querySelector('#field-y');
    const field = atlasField(stage.querySelector('.meridian-art'), context.motionAllowed, {
        interactive: true,
        rows: 19,
        onAim: (x, y) => {
            horizontal.value = String(Math.round(x));
            vertical.value = String(Math.round(y));
        }
    });
    context.onCleanup?.(field.dispose);
    if (!field.available) {
        const note = document.createElement('p');
        note.className = 'creative-note';
        note.setAttribute('role', 'status');
        note.textContent = 'El campo visual no está disponible en este navegador; los controles de posición siguen ajustando el punto de atención.';
        stage.append(note);
    }
    // Perf: changeTension redraws every path; coalesce dense slider input to
    // one redraw per frame (the latest tension wins).
    let forceFrame = 0;
    let pendingForce = null;
    stage.querySelector('#field-force').addEventListener('input', event => {
        pendingForce = event.target.valueAsNumber / 100;
        if (forceFrame) return;
        forceFrame = requestAnimationFrame(() => {
            forceFrame = 0;
            const value = pendingForce;
            pendingForce = null;
            if (value !== null) field.changeTension(value);
        });
    });
    const reposition = () => field.aim(horizontal.valueAsNumber, vertical.valueAsNumber);
    horizontal.addEventListener('input', reposition);
    vertical.addEventListener('input', reposition);
    return () => { cancelAnimationFrame(forceFrame); forceFrame = 0; field.dispose(); };
}

function mountArchive(stage, context) {
    stage.innerHTML = `
        <h2>Archivo</h2>
        <p>Una composición editorial de papel y tinta. Las frases cambian como páginas de un índice.</p>
        <div class="archive-sheet">
            <div class="archive-meta"><span>Índice / <b id="archive-number">01</b></span><span>Papel y tinta</span></div>
            <blockquote id="archive-text">La claridad deja espacio.</blockquote>
            <div class="archive-foot"><span>Istar Design Lab</span><span>Archivo / tres páginas</span></div>
        </div>
        <div class="archive-index" role="group" aria-label="Índice de frases">
            <button type="button" data-archive-page="0" aria-pressed="true"><span>01</span> Claridad</button>
            <button type="button" data-archive-page="1" aria-pressed="false"><span>02</span> Gesto</button>
            <button type="button" data-archive-page="2" aria-pressed="false"><span>03</span> Ritmo</button>
        </div>
        <div class="archive-pager"><button type="button" class="lab-button" id="archive-prev">${icon('arrow')} Frase anterior</button><button type="button" class="lab-button" id="archive-next">Siguiente frase ${icon('arrow')}</button></div>`;
    const text = stage.querySelector('#archive-text');
    const number = stage.querySelector('#archive-number');
    const phrases = ['La claridad deja espacio.', 'Todo gesto deja un rastro.', 'La atención marca el ritmo.'];
    const pages = stage.querySelectorAll('[data-archive-page]');
    let index = 0;
    let transition;
    function stopArchive() { if (!context.motionAllowed()) transition?.cancel(); }
    context.onCleanup?.(() => { transition?.cancel(); document.removeEventListener('istar:appearance', stopArchive); });
    document.addEventListener('istar:appearance', stopArchive);
    function showPage(next) {
        if (next === index) return;
        transition?.cancel();
        index = next;
        text.textContent = phrases[index];
        number.textContent = String(index + 1).padStart(2, '0');
        for (const page of pages) page.setAttribute('aria-pressed', String(Number(page.dataset.archivePage) === index));
        context.announce(phrases[index]);
        if (context.motionAllowed()) {
            transition = text.animate([
                { transform: 'translateY(40px)', clipPath: 'inset(0 0 100% 0)' },
                { transform: 'translateY(0)', clipPath: 'inset(0)' }
            ], { duration: 400, easing: 'cubic-bezier(.22,.84,.29,1)' });
        }
    }
    for (const page of pages) page.addEventListener('click', () => showPage(Number(page.dataset.archivePage)));
    stage.querySelector('#archive-next').addEventListener('click', () => showPage((index + 1) % phrases.length));
    stage.querySelector('#archive-prev').addEventListener('click', () => showPage((index - 1 + phrases.length) % phrases.length));
    return () => {
        transition?.cancel();
        document.removeEventListener('istar:appearance', stopArchive);
    };
}

function mountThreshold(stage, context) {
    stage.innerHTML = `
        <h2>Umbral</h2>
        <p>Desplaza la lente sobre la retícula con el puntero o los controles de posición. Ambos mantienen la misma posición; ajusta la refracción para comparar el efecto.</p>
        <div class="optic-window">
            <div class="optic-fallback" aria-hidden="true">${icon('mark')}</div>
            <canvas aria-hidden="true" hidden></canvas>
        </div>
        <p class="sr-only">Vista decorativa WebGL: una lente refracta un fondo procedural. Los controles de refracción y posición cambian la lente; el contenido de la página no depende de ella.</p>
        <fieldset class="optic-controls" disabled>
            <legend class="sr-only">Ajustes de la lente</legend>
            <label>Refracción<input type="range" min="0" max="100" value="60" id="optic-force"></label>
            <label>Posición horizontal<input type="range" min="-100" max="100" value="0" id="optic-x"></label>
            <label>Posición vertical<input type="range" min="-100" max="100" value="0" id="optic-y"></label>
        </fieldset>
        <p class="creative-note" role="status">Preparando el renderizador…</p>`;
    const controls = stage.querySelector('fieldset');
    const input = stage.querySelector('#optic-force');
    const horizontal = stage.querySelector('#optic-x');
    const vertical = stage.querySelector('#optic-y');
    const canvas = stage.querySelector('canvas');
    const status = stage.querySelector('.creative-note');
    let stopped = false;
    let renderer;
    let loadTimer;
    let loadStep = 0;
    const loadFrames = ['[----------]', '[+---------]', '[++--------]', '[++++------]', '[++++++----]', '[++++++++--]', '[+++++++++++]'];
    const stopLoading = () => {
        if (loadTimer) { clearInterval(loadTimer); loadTimer = 0; }
        status.setAttribute('aria-live', 'polite');
    };
    status.setAttribute('aria-live', 'off');
    loadTimer = window.setInterval(() => {
        if (stopped) return;
        // Reduced motion: keep the loading state static instead of cycling frames.
        status.textContent = context.motionAllowed()
            ? `Preparando el renderizador ${loadFrames[loadStep % loadFrames.length]}`
            : 'Preparando el renderizador…';
        loadStep += 1;
    }, 180);
    const updateStatus = () => {
        if (!renderer || canvas.hidden) return;
        status.textContent = context.motionAllowed()
            ? 'WebGL · Refracción de un fondo procedural.'
            : 'WebGL · Movimiento reducido: usa los controles de posición.';
    };
    const fallback = () => {
        stopLoading();
        canvas.hidden = true;
        controls.disabled = true;
        status.textContent = 'Vista vectorial · El renderizador WebGL no está disponible.';
    };
    function cleanupThreshold() {
        stopped = true;
        stopLoading();
        document.removeEventListener('istar:appearance', updateStatus);
        renderer?.dispose();
    }
    context.onCleanup?.(cleanupThreshold);
    const change = () => renderer?.setStrength(input.valueAsNumber / 100);
    import('./optics.js').then(({ createOptics }) => {
        if (stopped) return;
        stopLoading();
        renderer = createOptics(canvas, context.motionAllowed, fallback, (x, y) => {
            horizontal.value = String(x);
            vertical.value = String(y);
        });
        if (!renderer) {
            fallback();
            return;
        }
        canvas.hidden = false;
        controls.disabled = false;
        updateStatus();
        change();
    }).catch(fallback);
    input.addEventListener('input', change);
    function reposition() {
        renderer?.setPosition(horizontal.valueAsNumber / 100, vertical.valueAsNumber / 100);
    }
    horizontal.addEventListener('input', reposition);
    vertical.addEventListener('input', reposition);
    document.addEventListener('istar:appearance', updateStatus);
    return cleanupThreshold;
}

export function mountCreative(host, context) {
    host.innerHTML = `
        <div class="creative-gallery">
        <header class="creative-gallery-header"><p>ISTAR / GALERÍA DE ESTUDIOS · 04</p><h1 class="surface-title">Laboratorio <em>creativo.</em></h1>
        <p class="surface-intro">Tres formas de explorar una identidad: campo, lectura y luz. Elige una dirección y experimenta con ella.</p></header>
        <div class="creative-gallery-layout"><div class="creative-controls" role="group" aria-label="Direcciones artísticas">
            ${Object.entries(directions).map(([id, name], index) => `<button type="button" class="lab-button direction-card" data-direction="${id}" aria-label="${name}" aria-pressed="false"><span>0${index + 1} / DIRECCIÓN</span><strong>${name}</strong><small>${{ meridiano: 'Campo y atención', archivo: 'Papel y lectura', umbral: 'Luz y refracción' }[id]}</small></button>`).join('')}
        </div>
        <section class="creative-stage"></section></div>
        <section class="creative-guide" aria-labelledby="creative-guide-title"><p>NOTAS / PARA COMPARAR</p><h2 id="creative-guide-title">Tres preguntas,<br><em>una identidad abierta.</em></h2><div><p><strong>01 / Atención</strong> ¿Dónde se posa la mirada cuando cambia el campo?</p><p><strong>02 / Lectura</strong> ¿Qué aporta la escala al ritmo de una frase?</p><p><strong>03 / Materia</strong> ¿Qué cambia al mirar a través de una superficie?</p></div></section></div>`;
    const variants = { meridiano: mountMeridian, archivo: mountArchive, umbral: mountThreshold };
    const stage = host.querySelector('.creative-stage');
    const controls = [...host.querySelectorAll('[data-direction]')];
    let cleanup;
    let active;
    function select(id, { focusRetry = false } = {}) {
        if (id === active) return;
        cleanup?.();
        cleanup = undefined;
        stage.className = 'creative-stage';
        if (id === 'archivo') stage.classList.add('archive-stage');
        if (id === 'umbral') stage.classList.add('optic-stage');
        try {
            cleanup = variants[id](stage, context);
        } catch (error) {
            active = undefined;
            console.error(`No se pudo montar la dirección ${id}`, error);
            for (const button of controls) button.setAttribute('aria-pressed', 'false');
            stage.replaceChildren();
            const notice = document.createElement('p');
            notice.className = 'creative-note';
            notice.setAttribute('role', 'status');
            notice.textContent = `No se pudo montar la dirección ${directions[id]}`;
            const hint = document.createElement('p');
            hint.textContent = 'Elige otra dirección en el índice o inténtalo de nuevo.';
            const retry = document.createElement('button');
            retry.type = 'button';
            retry.className = 'lab-button';
            retry.textContent = 'Reintentar';
            retry.addEventListener('click', () => select(id));
            stage.append(notice, hint, retry);
            if (focusRetry) retry.focus();
            return;
        }
        active = id;
        for (const button of controls) button.setAttribute('aria-pressed', String(button.dataset.direction === id));
    }
    for (const button of controls) button.addEventListener('click', () => select(button.dataset.direction, { focusRetry: true }));
    select('meridiano');
    return () => cleanup?.();
}

