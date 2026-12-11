const icons = {
    arrow: '<path d="M4 12h15m-6-6 6 6-6 6"/>',
    check: '<path d="m5 12 4 4L19 6"/>',
    spark: '<path d="M12 2c1.3 6.7 3.3 8.7 10 10-6.7 1.3-8.7 3.3-10 10-1.3-6.7-3.3-8.7-10-10 6.7-1.3 8.7-3.3 10-10Z"/>',
    grid: '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
    layers: '<path d="m12 3 9 5-9 5-9-5 9-5Zm-9 9 9 5 9-5M3 16l9 5 9-5"/>',
    orbit: '<ellipse cx="12" cy="12" rx="10" ry="4.5" transform="rotate(-35 12 12)"/><circle cx="12" cy="12" r="2"/>',
    info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v5m0-8h.01"/>',
    dots: '<circle cx="5" cy="12" r="1"/><circle cx="12" cy="12" r="1"/><circle cx="19" cy="12" r="1"/>',
    pause: '<path d="M9 5v14m6-14v14"/>',
    play: '<path d="m8 4 12 8-12 8Z"/>'
};

function icon(name) {
    return `<svg class="lab-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false">${icons[name]}</svg>`;
}

function header(title, description) {
    return `<header class="lab-header"><h1>${title}</h1><p>${description}</p></header>`;
}

const sampleSpaces = [{ name: 'Especificaciones', kind: 'Investigación' }];

export function mountComponents(container, context) {
    container.innerHTML = `
        <div class="lab-surface catalog-components">
            ${header('Biblioteca de componentes', 'Combina controles y estados dentro del mismo flujo.')}
            <nav class="catalog-index" aria-label="Índice del catálogo">
                <span>ATLAS / EXPLORAR</span>
                <button type="button" data-catalog-jump="catalog-actions"><small>01</small> Acciones y estados</button>
                <button type="button" data-catalog-jump="catalog-icons"><small>02</small> Iconografía</button>
                <button type="button" data-catalog-jump="catalog-type"><small>03</small> Tipografía</button>
                <button type="button" data-catalog-jump="catalog-flow"><small>04</small> Flujo completo</button>
            </nav>
            <section class="specimen" aria-labelledby="specimen-title">
                <div class="specimen-intro"><div><p class="specimen-eyebrow">SISTEMA / COMPONENTES</p><h2 id="specimen-title"><span class="word-pill">Una</span> <span class="word-pill word-pill-alt">interfaz,</span> muchos gestos.</h2><p>Prueba acciones, navegación y estados antes de combinarlos en un producto.</p></div><div class="specimen-intro-index"><span>01–03</span><nav class="specimen-intro-jumps" aria-label="Atajos del espécimen"><button type="button" data-catalog-jump="catalog-icons">Iconos</button><button type="button" data-catalog-jump="catalog-type">Tipo</button><button type="button" data-catalog-jump="catalog-flow">Flujo</button></nav></div></div>
                <div class="specimen-layout" id="catalog-actions" tabindex="-1">
                    <div class="specimen-tabs" role="group" aria-label="Ejemplos de componentes">
                        <button type="button" data-specimen="actions" aria-pressed="true"><span>01</span> Acciones ${icon('arrow')}</button>
                        <button type="button" data-specimen="navigation" aria-pressed="false"><span>02</span> Navegación ${icon('arrow')}</button>
                        <button type="button" data-specimen="feedback" aria-pressed="false"><span>03</span> Estados ${icon('arrow')}</button>
                    </div>
                    <div class="specimen-preview">
                        <div class="specimen-panel" data-panel="actions"><p class="specimen-label">ACCIÓN / JERARQUÍA</p><h3>Una acción principal, un siguiente paso claro.</h3><p>Usa el contraste para indicar prioridad, no para competir con el contenido.</p><div class="specimen-controls"><button type="button" class="lab-btn lab-primary" data-demo-action="save">Guardar cambios ${icon('check')}</button><button type="button" class="lab-btn" data-demo-action="reset">Restablecer</button><button type="button" class="lab-btn" disabled>En espera</button></div><p class="specimen-result" role="status">Los cambios son una simulación local.</p></div>
                        <div class="specimen-panel" data-panel="navigation" hidden><p class="specimen-label">NAVEGACIÓN / CONTINUIDAD</p><h3>El contexto permanece al cambiar de vista.</h3><p>Una selección visible y un nombre claro ayudan a saber dónde estás.</p><div class="specimen-segment" role="group" aria-label="Vista de ejemplo"><span class="specimen-indicator" aria-hidden="true"></span><button type="button" data-view="overview" aria-pressed="true">Resumen</button><button type="button" data-view="activity" aria-pressed="false">Actividad</button><button type="button" data-view="details" aria-pressed="false">Detalle</button></div><p class="specimen-view" role="status">Resumen · Una vista general para comenzar.</p></div>
                        <div class="specimen-panel" data-panel="feedback" hidden><p class="specimen-label">ESTADOS / RESPUESTA</p><h3>La respuesta debe poder entenderse.</h3><p>Combina lenguaje, símbolo y color para comunicar el estado sin depender solo del color.</p><div class="specimen-controls"><button type="button" class="lab-btn" data-feedback="ready">Listo</button><button type="button" class="lab-btn" data-feedback="waiting">En espera</button><button type="button" class="lab-btn" data-feedback="error">Requiere atención</button></div><p class="specimen-feedback" data-state="ready" role="status">${icon('check')} <span>Listo · La información está disponible.</span></p></div>
                    </div>
                </div>
                <div class="specimen-icons" id="catalog-icons" tabindex="-1"><div><p class="specimen-label">ICONOGRAFÍA / SVG</p><h3>Precisión en cada escala.</h3><p>Iconos vectoriales con trazos consistentes. Acompaña cada acción con una etiqueta accesible.</p></div><ul aria-label="Ejemplos de iconos SVG">${[['arrow','Avanzar'],['check','Confirmar'],['spark','Istar'],['grid','Vista'],['layers','Capas'],['info','Ayuda'],['pause','Pausar'],['play','Reanudar']].map(([name, label]) => `<li>${icon(name)}<span>${label}</span></li>`).join('')}</ul></div>
                <section class="specimen-type" id="catalog-type" tabindex="-1" aria-labelledby="specimen-type-title">
                    <div><p class="specimen-label">TIPOGRAFÍA / ESCALA</p><h3 id="specimen-type-title">Tres familias, una jerarquía.</h3><p>Manrope para interfaz, Instrument Serif para énfasis editorial e IBM Plex Mono para datos.</p></div>
                    <dl class="type-scale">
                        <div><dt>Display / Instrument Serif</dt><dd class="type-display">Diseñar para responder.</dd></div>
                        <div><dt>Título / Manrope</dt><dd class="type-title">Una identidad que se adapta.</dd></div>
                        <div><dt>Cuerpo / Manrope</dt><dd class="type-body">El texto de lectura mantiene una longitud cómoda y un ritmo constante en cualquier ancho.</dd></div>
                        <div><dt>Etiqueta / IBM Plex Mono</dt><dd class="type-label">SISTEMA / TOKENS / 01</dd></div>
                    </dl>
                    <div class="type-axis">
                        <label for="type-weight">Eje variable / Manrope <output for="type-weight">500</output></label>
                        <input id="type-weight" type="range" min="200" max="800" step="10" value="500">
                        <label for="type-text">Escribe una frase para comparar</label>
                        <input id="type-text" type="text" maxlength="100" value="La forma cambia con el peso.">
                        <label for="type-tracking">Tracking <output for="type-tracking">0</output></label>
                        <input id="type-tracking" type="range" min="-20" max="60" step="1" value="0">
                        <div class="type-families" role="group" aria-label="Familia de ejemplo"><button type="button" data-type-family="var(--font-ui)" aria-pressed="true">Aa Manrope</button><button type="button" data-type-family="var(--font-display)" aria-pressed="false">Aa Serif</button><button type="button" data-type-family="var(--font-data)" aria-pressed="false">Aa Mono</button></div>
                        <div class="type-presets" role="group" aria-label="Frases de ejemplo"><button type="button" data-type-sample="Una idea toma forma.">Titular</button><button type="button" data-type-sample="El detalle también comunica.">Lectura</button><button type="button" data-type-sample="ISTAR / SISTEMA / 01">Etiqueta</button></div>
                        <p class="type-axis-sample">La forma cambia con el peso.</p>
                    </div>
                </section>
                <div class="specimen-kinetic">
                    <div><p class="specimen-label">MOVIMIENTO / TEXTO</p><h3>Tipografía que responde.</h3><p>Pasa el cursor sobre la frase: cada letra conserva su ritmo. Es un efecto decorativo; el texto se lee igual.</p></div>
                    <p class="kinetic-line"><span class="kinetic-words" aria-hidden="true">Diseñar para responder.</span><span class="lab-sr-only">Diseñar para responder.</span></p>
                </div>
            </section>
            <div class="specimen-flow-heading" id="catalog-flow" tabindex="-1"><p class="specimen-label">FLUJO / EN CONTEXTO</p><h2>De piezas a una experiencia.</h2><p>Este formulario combina varios componentes en una simulación local.</p><ol class="flow-steps"><li>01 Formulario</li><li>02 Revisión</li><li>03 Registro</li></ol></div>
            <div class="lab-columns catalog-flow">
                <section class="lab-stage lab-component-stage" aria-labelledby="component-title">
                    <div class="lab-stage-head">
                        <div class="lab-stage-title">${icon('layers')}<h2 id="component-title">Crear espacio</h2></div>
                        <details class="lab-actions">
                            <summary class="lab-icon-button" aria-label="Acciones del formulario">${icon('dots')}</summary>
                            <div class="lab-menu">
                                <button type="button" data-action="example">Usar ejemplo</button>
                                <button type="button" data-action="reset">Limpiar campos</button>
                            </div>
                        </details>
                    </div>
                    <form id="lab-component-form" class="lab-form">
                        <label for="lab-space-name">Nombre del espacio</label>
                        <input id="lab-space-name" name="name" type="text" maxlength="40" placeholder="Ej. Exploración de producto" required>
                        <label for="lab-space-kind">Tipo</label>
                        <select id="lab-space-kind" name="kind"><option>Proyecto</option><option>Investigación</option><option>Operaciones</option></select>
                        <div class="lab-form-pair">
                            <label class="lab-check"><input name="samples" type="checkbox" checked> Incluir datos de ejemplo</label>
                            <label class="lab-check lab-switch"><input name="updates" type="checkbox" role="switch" checked><span>Notificar cambios</span></label>
                        </div>
                        <label class="lab-field-range" for="lab-space-density"><span>Densidad</span><output for="lab-space-density">Equilibrada</output></label>
                        <input id="lab-space-density" name="density" type="range" min="0" max="2" value="1">
                        <div class="lab-form-actions">
                            <button class="lab-btn lab-primary" type="submit">Revisar espacio ${icon('arrow')}</button>
                            <span class="lab-help">
                                <button type="button" class="lab-icon-button" aria-label="Ayuda" aria-describedby="lab-space-help">${icon('info')}</button>
                                <span id="lab-space-help" role="tooltip">Puedes revisar y confirmar los datos antes de crear el espacio.</span>
                            </span>
                        </div>
                    </form>
                </section>
                <section class="lab-stage lab-component-register" aria-labelledby="component-register">
                    <div class="lab-stage-title">${icon('grid')}<h2 id="component-register">Espacios de esta sesión</h2></div>
                    <div class="lab-table-wrap">
                        <table id="lab-space-list" class="lab-table" data-density="1">
                            <thead><tr><th scope="col">Nombre</th><th scope="col">Tipo</th><th scope="col">Estado</th></tr></thead>
                            <tbody></tbody>
                        </table>
                    </div>
                    <dl class="flow-register-summary">
                        <div><dt>En esta sesión</dt><dd><strong data-flow-count>1 espacio</strong></dd></div>
                        <div><dt>Densidad elegida</dt><dd><strong data-flow-density>Equilibrada</strong></dd></div>
                        <div><dt>Último movimiento</dt><dd><strong data-flow-last>Ejemplo de sesión</strong></dd></div>
                    </dl>
                    <p class="flow-density-caption">Vista previa de la densidad elegida</p>
                    <div class="flow-density-preview" data-density-preview="1" aria-hidden="true"><i></i><i></i><i></i></div>
                    <p class="lab-message" role="status"></p>
                </section>
            </div>
            <dialog id="lab-space-dialog" class="lab-dialog" aria-labelledby="lab-dialog-title">
                <form method="dialog">
                    <h2 id="lab-dialog-title">Confirmar espacio</h2>
                    <dl class="lab-summary"></dl>
                    <div class="lab-form-actions">
                        <button value="cancel" class="lab-btn">Volver</button>
                        <button value="create" class="lab-btn lab-primary">Crear espacio ${icon('check')}</button>
                    </div>
                </form>
            </dialog>
        </div>`;

    for (const button of container.querySelectorAll('[data-catalog-jump]')) {
        button.addEventListener('click', () => {
            const target = container.querySelector(`#${button.dataset.catalogJump}`);
            target.scrollIntoView({ block: 'start', behavior: 'auto' });
            target.focus({ preventScroll: true });
        });
    }
    const form = container.querySelector('form#lab-component-form');
    const name = form.elements.namedItem('name');
    const dialog = container.querySelector('dialog');
    const review = dialog.querySelector('.lab-summary');
    const details = container.querySelector('details');
    const table = container.querySelector('table');
    const density = form.elements.namedItem('density');
    const densityOutput = form.querySelector('output');
    const message = container.querySelector('.lab-message');
    const flowCount = container.querySelector('[data-flow-count]');
    const flowDensity = container.querySelector('[data-flow-density]');
    const flowLast = container.querySelector('[data-flow-last]');
    const densityPreview = container.querySelector('[data-density-preview]');
    const labels = ['Compacta', 'Equilibrada', 'Amplia'];
    let pending;

    const specimenButtons = container.querySelectorAll('[data-specimen]');
    const specimenPanels = container.querySelectorAll('[data-panel]');
    const segment = container.querySelector('.specimen-segment');
    const indicator = segment.querySelector('.specimen-indicator');
    let indicatorAnimation;
    let indicatorReady = false;
    function positionIndicator(animate = false) {
        const selected = segment.querySelector('[aria-pressed="true"]');
        if (!selected || !selected.offsetWidth) return;
        const previous = indicator.getBoundingClientRect();
        indicatorAnimation?.cancel();
        indicator.style.left = `${selected.offsetLeft}px`;
        indicator.style.top = `${selected.offsetTop}px`;
        indicator.style.width = `${selected.offsetWidth}px`;
        indicator.style.height = `${selected.offsetHeight}px`;
        segment.classList.add('is-enhanced');
        const next = indicator.getBoundingClientRect();
        if (animate && indicatorReady && context?.motionAllowed?.() && previous.width && previous.height && indicator.animate) {
            indicatorAnimation = indicator.animate([
                { transform: `translate(${previous.left - next.left}px, ${previous.top - next.top}px) scale(${previous.width / next.width}, ${previous.height / next.height})` },
                { transform: 'none' }
            ], { duration: 340, easing: 'cubic-bezier(.2,.8,.2,1)' });
        }
        indicatorReady = true;
    }
    const syncIndicatorMotion = () => {
        if (!context?.motionAllowed?.()) indicatorAnimation?.cancel();
    };
    let segmentResize;
    let disposed = false;
    function cleanupComponents() {
        if (disposed) return;
        disposed = true;
        if (dialog.open) dialog.close('cancel');
        indicatorAnimation?.cancel();
        segmentResize?.disconnect();
        document.removeEventListener('istar:appearance', syncIndicatorMotion);
    }
    context.onCleanup?.(cleanupComponents);
    segmentResize = new ResizeObserver(() => positionIndicator());
    segmentResize.observe(segment);
    document.addEventListener('istar:appearance', syncIndicatorMotion);
    for (const button of specimenButtons) button.addEventListener('click', () => {
        for (const choice of specimenButtons) choice.setAttribute('aria-pressed', String(choice === button));
        for (const panel of specimenPanels) panel.hidden = panel.dataset.panel !== button.dataset.specimen;
        if (button.dataset.specimen === 'navigation') positionIndicator();
    });
    const actionResult = container.querySelector('.specimen-result');
    for (const button of container.querySelectorAll('[data-demo-action]')) button.addEventListener('click', () => {
        actionResult.textContent = button.dataset.demoAction === 'save' ? 'Cambios guardados en esta demostración.' : 'La demostración volvió a su estado inicial.';
    });
    const views = { overview: 'Resumen · Una vista general para comenzar.', activity: 'Actividad · Los cambios recientes en un solo lugar.', details: 'Detalle · Información precisa cuando la necesitas.' };
    const viewButtons = container.querySelectorAll('[data-view]');
    for (const button of viewButtons) button.addEventListener('click', () => {
        for (const choice of viewButtons) choice.setAttribute('aria-pressed', String(choice === button));
        container.querySelector('.specimen-view').textContent = views[button.dataset.view];
        positionIndicator(true);
    });
    const feedbacks = { ready: 'Listo · La información está disponible.', waiting: 'En espera · El proceso todavía no termina.', error: 'Requiere atención · Revisa los detalles antes de continuar.' };
    for (const button of container.querySelectorAll('[data-feedback]')) button.addEventListener('click', () => {
        const feedback = container.querySelector('.specimen-feedback');
        feedback.dataset.state = button.dataset.feedback;
        feedback.querySelector('svg').innerHTML = icons[{ ready: 'check', waiting: 'dots', error: 'info' }[button.dataset.feedback]];
        feedback.querySelector('span').textContent = feedbacks[button.dataset.feedback];
    });

    function appendSpace({ name: space, kind }) {
        const row = table.tBodies[0].insertRow();
        row.insertCell().textContent = space;
        row.insertCell().textContent = kind;
        const state = document.createElement('span');
        state.className = 'lab-status';
        state.textContent = 'Listo';
        row.insertCell().append(state);
        const count = table.tBodies[0].rows.length;
        flowCount.textContent = `${count} espacio${count === 1 ? '' : 's'}`;
        flowLast.textContent = space;
    }

    for (const space of sampleSpaces) appendSpace(space);
    const updateDensity = () => {
        densityOutput.value = labels[Number(density.value)];
        density.setAttribute('aria-valuetext', densityOutput.value);
        table.dataset.density = density.value;
        flowDensity.textContent = densityOutput.value;
        densityPreview.dataset.densityPreview = density.value;
    };
    density.addEventListener('input', updateDensity);
    updateDensity();
    form.addEventListener('reset', () => queueMicrotask(updateDensity));
    name.addEventListener('input', () => name.setCustomValidity(''));
    details.addEventListener('click', (event) => {
        const action = event.target.closest('[data-action]');
        if (!action) return;
        if (action.dataset.action === 'example') name.value = 'Mapa de decisiones';
        else form.reset();
        name.setCustomValidity('');
        details.open = false;
        name.focus();
    });
    details.addEventListener('keydown', (event) => {
        if (event.key !== 'Escape' || !details.open) return;
        details.open = false;
        details.querySelector('summary').focus();
    });
    form.addEventListener('submit', (event) => {
        event.preventDefault();
        if (!name.value.trim()) {
            name.setCustomValidity('Escribe el nombre del espacio.');
            name.reportValidity();
            return;
        }
        const values = new FormData(form);
        pending = values;
        review.replaceChildren();
        const fields = [
            ['Nombre', name.value.trim()],
            ['Tipo', values.get('kind')],
            ['Datos de ejemplo', values.has('samples') ? 'Sí' : 'No'],
            ['Notificaciones', values.has('updates') ? 'Activadas' : 'Desactivadas']
        ];
        for (const [label, value] of fields) {
            const term = document.createElement('dt');
            const definition = document.createElement('dd');
            term.textContent = label;
            definition.textContent = value;
            review.append(term, definition);
        }
        dialog.returnValue = '';
        dialog.showModal();
        dialog.querySelector('[value="cancel"]').focus();
    });
    dialog.addEventListener('close', () => {
        if (dialog.returnValue !== 'create' || !pending) return;
        const space = { name: String(pending.get('name')).trim(), kind: pending.get('kind') };
        sampleSpaces.push(space);
        appendSpace(space);
        message.textContent = `Se creó el espacio «${space.name}».`;
        form.reset();
        name.focus();
    });
    const weight = container.querySelector('#type-weight');
    const weightOutput = container.querySelector('output[for="type-weight"]');
    const weightSample = container.querySelector('.type-axis-sample');
    const typeText = container.querySelector('#type-text');
    weight.addEventListener('input', () => {
        weightOutput.value = weight.value;
        weightSample.style.fontWeight = weight.value;
    });
    typeText.addEventListener('input', () => { weightSample.textContent = typeText.value; });
    const tracking = container.querySelector('#type-tracking');
    const trackingOutput = container.querySelector('output[for="type-tracking"]');
    tracking.addEventListener('input', () => {
        trackingOutput.value = tracking.value;
        weightSample.style.letterSpacing = `${Number(tracking.value) / 100}em`;
    });
    for (const button of container.querySelectorAll('[data-type-family]')) button.addEventListener('click', () => {
        for (const choice of container.querySelectorAll('[data-type-family]')) choice.setAttribute('aria-pressed', String(choice === button));
        weightSample.style.fontFamily = button.dataset.typeFamily;
        context.announce(`Familia ${button.textContent.trim().replace(/^Aa\s*/, '')}: ${weightSample.textContent}`);
    });
    for (const button of container.querySelectorAll('[data-type-sample]')) button.addEventListener('click', () => {
        typeText.value = button.dataset.typeSample;
        typeText.dispatchEvent(new Event('input', { bubbles: true }));
        context.announce(`Frase ${button.textContent.trim()}: ${typeText.value}`);
    });
    const kineticLine = container.querySelector('.kinetic-line');
    const kineticWords = container.querySelector('.kinetic-words');
    const kineticPhrase = kineticWords.textContent;
    kineticWords.textContent = '';
    let characterIndex = 0;
    kineticPhrase.split(' ').forEach((word, wordIndex) => {
        if (wordIndex) kineticWords.append(' ');
        const group = document.createElement('span');
        group.className = 'kinetic-word';
        for (const character of word) {
            const span = document.createElement('span');
            span.className = 'kinetic-char';
            span.style.setProperty('--i', String(characterIndex++));
            span.textContent = character;
            group.append(span);
        }
        kineticWords.append(group);
    });
    kineticLine.addEventListener('pointerenter', () => kineticLine.classList.add('is-live'));
    kineticLine.addEventListener('pointerleave', () => kineticLine.classList.remove('is-live'));
    return cleanupComponents;
}

export function mountMotion(container, context) {
    container.innerHTML = `
        <div class="lab-surface catalog-motion">
            ${header('Laboratorio de movimiento', 'Cambia el destino antes de que el resorte se detenga y observa cómo conserva su velocidad.')}
            <nav class="catalog-index catalog-index--three" aria-label="Índice de Movimiento">
                <span>PARTITURA / EXPLORAR</span>
                <button type="button" data-catalog-jump="catalog-motion-spring"><small>01</small> Resorte</button>
                <button type="button" data-catalog-jump="catalog-motion-reorder"><small>02</small> Reordenar</button>
                <button type="button" data-catalog-jump="catalog-motion-continuity"><small>03</small> Señal y detalle</button>
            </nav>
            <div class="lab-motion-instrument catalog-jump-target" id="catalog-motion-spring" tabindex="-1" aria-labelledby="motion-title">
                <section class="lab-stage lab-motion-stage" aria-labelledby="motion-title">
                    <div class="lab-stage-title lab-instrument-heading">${icon('orbit')}<h2 id="motion-title">Respuesta del resorte</h2><span>01 / FUERZA Y RESPUESTA</span></div>
                    <div class="lab-spring">
                        <svg viewBox="0 0 600 156" preserveAspectRatio="none" aria-hidden="true">
                            <path class="lab-plot-grid" d="M28 36H572M28 76H572M28 116H572M28 23v108M164 23v108M300 23v108M436 23v108M572 23v108"/>
                            <path class="lab-spring-path" d="M28 105H572"/>
                            <line class="lab-spring-target" x1="28" x2="572" y1="105" y2="105"/>
                        </svg>
                        <div class="lab-spring-track" data-resting="true">
                            <span class="lab-spring-cursor" aria-hidden="true">${icon('spark')}</span>
                            <span class="lab-spring-destination" aria-hidden="true"></span>
                        </div>
                    </div>
                    <div class="lab-motion-readout">
                        <span id="lab-spring-state">En reposo</span>
                        <span>Posición <span id="lab-spring-position">18%</span></span>
                    </div>
                    <div class="lab-motion-actions">
                        <button type="button" class="lab-btn lab-primary" data-spring-send>Invertir destino ${icon('arrow')}</button>
                        <div><label for="lab-spring-location">Destino</label><input id="lab-spring-location" type="range" min="12" max="88" value="18"></div>
                    </div>
                <section class="lab-stage lab-motion-controls" aria-labelledby="motion-controls-title">
                    <div class="lab-stage-title">${icon('layers')}<h2 id="motion-controls-title">Ajustar el resorte</h2></div>
                    <p>Compara dos respuestas o restaura los parámetros iniciales.</p>
                    <div class="instrument-presets" role="group" aria-label="Respuestas del resorte">
                        <button type="button" class="lab-btn" data-spring-preset="soft">Suave</button>
                        <button type="button" class="lab-btn" data-spring-preset="quick">Ágil</button>
                        <button type="button" class="lab-btn" data-spring-preset="reset">Restablecer parámetros</button>
                    </div>
                    <div class="lab-slider">
                        <label for="lab-spring-k">Rigidez</label><output for="lab-spring-k"></output>
                        <input id="lab-spring-k" type="range" min="55" max="270" value="130">
                    </div>
                    <div class="lab-slider">
                        <label for="lab-spring-c">Amortiguación</label><output for="lab-spring-c"></output>
                        <input id="lab-spring-c" type="range" min="5" max="38" value="16">
                    </div>
                    <div class="lab-slider">
                        <label for="lab-spring-m">Masa</label><output for="lab-spring-m"></output>
                        <input id="lab-spring-m" type="range" min="0.5" max="2.5" step="0.1" value="1">
                    </div>
                </section>
                </section>
            </div>
            <section class="lab-stage lab-reorder catalog-jump-target" id="catalog-motion-reorder" tabindex="-1" aria-labelledby="lab-flip-title">
                <p class="catalog-chapter">02 / ORDEN Y CONTINUIDAD</p>
                <div class="lab-stage-head">
                    <div><h2 id="lab-flip-title">Continuidad al reordenar</h2><p>Los elementos conservan su identidad al cambiar de posición.</p></div>
                    <button class="lab-btn" type="button" data-flip>Pasar el primero al final ${icon('arrow')}</button>
                </div>
                <ol class="lab-reorder-list">
                    <li>${icon('layers')} Investigación</li><li>${icon('orbit')} Diseño</li><li>${icon('check')} Validación</li>
                </ol>
            </section>
            <section class="lab-stage lab-continuity catalog-jump-target" id="catalog-motion-continuity" tabindex="-1" aria-labelledby="lab-continuity-title">
                <p class="catalog-chapter">03 / CONTEXTO Y TRANSICIÓN</p>
                <div class="lab-stage-head">
                    <div><h2 id="lab-continuity-title">De la señal al detalle</h2><p>Selecciona una señal: el cambio mantiene el contexto y deja el dato disponible de inmediato.</p></div>
                    <span class="lab-continuity-note">DATOS SIMULADOS / SIN CONEXIONES</span>
                </div>
                <div class="lab-continuity-layout">
                    <div class="lab-continuity-list" role="group" aria-label="Señales de ejemplo">
                        <button type="button" data-continuity="index" aria-pressed="true"><span>${icon('layers')} Índice</span><small>Europa · 186 ms</small></button>
                        <button type="button" data-continuity="gateway" aria-pressed="false"><span>${icon('orbit')} Pasarela</span><small>México · 43 ms</small></button>
                        <button type="button" data-continuity="archive" aria-pressed="false"><span>${icon('check')} Archivo</span><small>EE. UU. · Sin datos</small></button>
                    </div>
                    <div class="lab-continuity-detail" aria-live="polite" aria-atomic="true">
                        <span class="lab-continuity-label">SEÑAL / EUROPA</span>
                        <h3>Índice</h3><p>Latencia elevada en esta muestra. Revisa el historial antes de decidir.</p>
                        <svg class="continuity-spark" viewBox="0 0 320 64" preserveAspectRatio="none" aria-hidden="true"><path data-continuity-spark d="M0 20 C50 48 90 54 140 40 S240 14 320 30"/></svg>
                        <dl><div><dt>Estado</dt><dd>Degradado</dd></div><div><dt>Latencia</dt><dd>186 ms</dd></div></dl>
                    </div>
                </div>
            </section>
        </div>`;

    const range = container.querySelector('#lab-spring-location');
    const controls = ['k', 'c', 'm'].map(key => container.querySelector(`#lab-spring-${key}`));
    const track = container.querySelector('.lab-spring-track');
    const path = container.querySelector('.lab-spring-path');
    const line = container.querySelector('.lab-spring-target');
    const position = container.querySelector('#lab-spring-position');
    const status = container.querySelector('#lab-spring-state');
    const motionList = container.querySelector('.lab-reorder-list');
    for (const button of container.querySelectorAll('[data-catalog-jump]')) {
        button.addEventListener('click', () => {
            const target = container.querySelector(`#${button.dataset.catalogJump}`);
            target?.scrollIntoView({ block: 'start', behavior: 'auto' });
            target?.focus({ preventScroll: true });
        });
    }
    let current = 18;
    let target = 18;
    let velocity = 0;
    let frame = 0;
    let lastFrame = 0;
    let settleFrames = 0;
    let flipAnimations = [];
    let detailAnimation;
    let springObserver;
    const samples = Array(58).fill(current);
    // Perf: x coordinates are constant — precompute rounded strings once instead of
    // formatting full-precision floats into the path on every animation frame.
    const sampleXs = samples.map((_, index) => `${index ? 'L' : 'M'}${(28 + index * (544 / (samples.length - 1))).toFixed(1)} `);
    const physics = controls.map(control => Number(control.value));

    function update(resting) {
        track.style.setProperty('--spring-position', `${current.toFixed(2)}%`);
        track.style.setProperty('--spring-target', `${target.toFixed(2)}%`);
        track.dataset.resting = String(resting);
        const displayedPosition = `${Math.round(current)}%`;
        if (position.textContent !== displayedPosition) position.textContent = displayedPosition;
        const displayedStatus = resting ? 'En reposo' : 'En movimiento';
        if (status.textContent !== displayedStatus) status.textContent = displayedStatus;
        const mark = (123 - target * 0.98).toFixed(1);
        line.setAttribute('y1', mark);
        line.setAttribute('y2', mark);
        samples.push(current);
        samples.shift();
        let points = '';
        for (let index = 0; index < samples.length; index += 1) {
            points += sampleXs[index] + (123 - samples[index] * .98).toFixed(1);
        }
        path.setAttribute('d', points);
    }

    function settle() {
        cancelAnimationFrame(frame);
        frame = 0;
        lastFrame = 0;
        settleFrames = 0;
        current = target;
        velocity = 0;
        update(true);
    }

    function advance(now) {
        if (!context.motionAllowed() || document.visibilityState === 'hidden') {
            settle();
            return;
        }
        let step = Math.min((now - (lastFrame || now - 16)) / 1000, .035);
        lastFrame = now;
        const [stiffness, damping, mass] = physics;
        while (step > 0) {
            const delta = Math.min(step, 1 / 120);
            const acceleration = (stiffness * (target - current) - damping * velocity) / mass;
            velocity += acceleration * delta;
            current += velocity * delta;
            step -= delta;
        }
        if (Math.abs(current - target) < .08 && Math.abs(velocity) < .25) {
            settle();
            return;
        }
        // Perceptual rest: the displayed position already rounds to the
        // target (±0.5%) and motion is under 2.5%/s. The strict thresholds
        // above can stay unmet for a long tail while the readout still says
        // "En movimiento", so after 6 consecutive frames in this band snap
        // exactly to the target and rest. A zero crossing cannot fake it:
        // there |velocity| is near its peak, not near zero.
        if (Math.abs(current - target) < .5 && Math.abs(velocity) < 2.5) {
            settleFrames += 1;
            if (settleFrames >= 6) {
                settle();
                return;
            }
        } else {
            settleFrames = 0;
        }
        update(false);
        frame = requestAnimationFrame(advance);
    }

    function setTarget(value) {
        target = value;
        settleFrames = 0;
        range.value = String(value);
        range.setAttribute('aria-valuetext', `${value}% de la pista`);
        if (!context.motionAllowed()) {
            samples.fill(target);
            settle();
        } else if (!frame) {
            frame = requestAnimationFrame(advance);
        }
    }

    for (const [index, control] of controls.entries()) {
        const output = container.querySelector(`output[for="${control.id}"]`);
        const sync = () => {
            physics[index] = Number(control.value);
            output.value = control.value;
        };
        control.addEventListener('input', sync);
        sync();
    }
    const springPresets = { soft: [80, 22, 1.5], quick: [220, 20, .8], reset: [130, 16, 1] };
    for (const button of container.querySelectorAll('[data-spring-preset]')) {
        button.addEventListener('click', () => {
            controls.forEach((control, index) => {
                control.value = String(springPresets[button.dataset.springPreset][index]);
                control.dispatchEvent(new Event('input', { bubbles: true }));
            });
            context.announce(`Resorte: ${button.textContent.trim()}. Rigidez ${controls[0].value}, amortiguación ${controls[1].value}, masa ${controls[2].value}.`);
        });
    }
    range.addEventListener('input', () => setTarget(Number(range.value)));
    container.querySelector('[data-spring-send]').addEventListener('click', () => setTarget(target < 50 ? 82 : 18));
    track.addEventListener('click', (event) => {
        const position = (event.clientX - track.getBoundingClientRect().left) / track.clientWidth;
        setTarget(Math.max(12, Math.min(88, Math.round(position * 100))));
    });
    container.querySelector('[data-flip]').addEventListener('click', () => {
        const tiles = [...motionList.children];
        const previous = tiles.map(tile => tile.getBoundingClientRect());
        for (const animation of flipAnimations) animation.cancel();
        flipAnimations = [];
        motionList.append(tiles[0]);
        const next = tiles.map(tile => tile.getBoundingClientRect());
        if (context.motionAllowed()) {
            flipAnimations = tiles.map((tile, index) => tile.animate([
                { transform: `translate(${previous[index].x - next[index].x}px, ${previous[index].y - next[index].y}px)` },
                { transform: 'none' }
            ], { duration: 420, easing: 'cubic-bezier(.19,.84,.27,1)' }));
        }
        context.announce(`Nuevo orden: ${[...motionList.children].map(tile => tile.textContent.trim()).join(', ')}.`);
    });
    const detail = container.querySelector('.lab-continuity-detail');
    const signalButtons = [...container.querySelectorAll('[data-continuity]')];
    const signals = {
        index: { label: 'SEÑAL / EUROPA', title: 'Índice', description: 'Latencia elevada en esta muestra. Revisa el historial antes de decidir.', status: 'Degradado', latency: '186 ms', spark: 'M0 20 C50 48 90 54 140 40 S240 14 320 30' },
        gateway: { label: 'SEÑAL / MÉXICO', title: 'Pasarela', description: 'La muestra está operativa. Un servicio distinto aporta contexto, no identifica la causa.', status: 'Operativo', latency: '43 ms', spark: 'M0 44 C60 42 120 46 180 43 S280 40 320 42' },
        archive: { label: 'SEÑAL / EE. UU.', title: 'Archivo', description: 'El servicio está en mantenimiento y no hay una muestra de latencia disponible.', status: 'Mantenimiento', latency: 'Sin datos', spark: 'M0 38 C80 38 160 38 240 38 S320 38 320 38' }
    };
    signalButtons.forEach(button => button.addEventListener('click', () => {
        if (button.getAttribute('aria-pressed') === 'true') return;
        const signal = signals[button.dataset.continuity];
        if (!signal) return;
        detailAnimation?.cancel();
        signalButtons.forEach(item => item.setAttribute('aria-pressed', String(item === button)));
        detail.querySelector('.lab-continuity-label').textContent = signal.label;
        detail.querySelector('h3').textContent = signal.title;
        detail.querySelector('p').textContent = signal.description;
        const values = detail.querySelectorAll('dd');
        values[0].textContent = signal.status;
        values[1].textContent = signal.latency;
        detail.querySelector('[data-continuity-spark]').setAttribute('d', signal.spark);
        if (context.motionAllowed() && typeof detail.animate === 'function') {
            detailAnimation = detail.animate(
                [{ opacity: .65, transform: 'translateY(7px)' }, { opacity: 1, transform: 'none' }],
                { duration: 300, easing: 'cubic-bezier(.22,.84,.29,1)' }
            );
        }
    }));
    function adjustPreferences() {
        if (context.motionAllowed()) return;
        samples.fill(target);
        settle();
        for (const animation of flipAnimations) animation.cancel();
        flipAnimations = [];
        detailAnimation?.cancel();
    }
    let disposed = false;
    function cleanupMotion() {
        if (disposed) return;
        disposed = true;
        springObserver?.disconnect();
        cancelAnimationFrame(frame);
        for (const animation of flipAnimations) animation.cancel();
        detailAnimation?.cancel();
        document.removeEventListener('istar:appearance', adjustPreferences);
    }
    context.onCleanup?.(cleanupMotion);
    update(true);
    // Play the spring once when its panel first scrolls into view so the
    // traced curve is drawn instead of resting as a flat line on an empty
    // plot. With reduced motion this stays a flat rest state (the panel is
    // also shorter in CSS) — no motion is faked.
    if ('IntersectionObserver' in window) {
        springObserver = new IntersectionObserver(([entry]) => {
            if (!entry.isIntersecting || !context.motionAllowed()) return;
            springObserver.disconnect();
            springObserver = null;
            setTarget(82);
        }, { threshold: .35 });
        springObserver.observe(container.querySelector('.lab-spring'));
    }
    document.addEventListener('istar:appearance', adjustPreferences);
    return cleanupMotion;
}

// Red and green encode horizontal and vertical displacement around an elliptical rim.
const lensMapCache = new Map();
const lensMapCacheLimit = 8;
const lensMapResolution = 0.5;

function makeLensMap(width, height, radius, bezel) {
    const w = Math.max(2, Math.round(width));
    const h = Math.max(2, Math.round(height));
    const r = Math.min(radius, Math.min(w, h) / 2);
    const b = Math.max(4, Math.min(bezel, Math.min(w, h) / 2.2));
    const key = `${w}x${h}x${Math.round(r)}x${Math.round(b)}`;
    const cached = lensMapCache.get(key);
    if (cached) {
        lensMapCache.delete(key);
        lensMapCache.set(key, cached);
        return cached;
    }

    const canvas = document.createElement('canvas');
    canvas.width = w;
    canvas.height = h;
    const ctx = canvas.getContext('2d');
    if (!ctx) return '';
    const image = ctx.createImageData(w, h);
    const halfW = w / 2;
    const halfH = h / 2;
    const innerX = halfW - r;
    const innerY = halfH - r;
    // Outside a corner, the rounded-box distance reduces to the larger axis.
    // Perf: qy is row-constant and qx column-constant; hoisting them out of the
    // per-pixel closure cuts repeated abs/subtract work (identical SDF values).
    const sd = (qx, qy) => (qx <= 0 || qy <= 0 ? Math.max(qx, qy) - r : Math.hypot(qx, qy) - r);
    for (let y = 0; y < h; y += 1) {
        const qy = Math.abs(y - halfH) - innerY;
        for (let x = 0; x < w; x += 1) {
            const qx = Math.abs(x - halfW) - innerX;
            const inset = -sd(qx, qy);
            let dx = 0;
            let dy = 0;
            if (inset > 0 && inset < b) {
                const nx = sd(Math.abs(x + 1 - halfW) - innerX, qy) - sd(Math.abs(x - 1 - halfW) - innerX, qy);
                const ny = sd(qx, Math.abs(y + 1 - halfH) - innerY) - sd(qx, Math.abs(y - 1 - halfH) - innerY);
                const length = Math.hypot(nx, ny) || 1;
                const strength = (1 - inset / b) ** 2;
                dx = (-nx / length) * strength;
                dy = (-ny / length) * strength;
            }
            const index = (y * w + x) * 4;
            image.data[index] = 128 + dx * 127;
            image.data[index + 1] = 128 + dy * 127;
            image.data[index + 2] = 128;
            image.data[index + 3] = 255;
        }
    }
    ctx.putImageData(image, 0, 0);
    const url = canvas.toDataURL();
    lensMapCache.set(key, url);
    if (lensMapCache.size > lensMapCacheLimit) {
        lensMapCache.delete(lensMapCache.keys().next().value);
    }
    return url;
}

export function mountMaterials(container, context) {
    container.innerHTML = `
        <div class="lab-surface catalog-materials">
            ${header('Laboratorio de materiales', 'Cinco recetas sobre el mismo fondo. Ajusta la refracción, el borde y la luz; el texto permanece nítido.')}
            <nav class="catalog-index catalog-index--three" aria-label="Índice de Materiales">
                <span>BANCO / EXPLORAR</span>
                <button type="button" data-catalog-jump="catalog-materials-stage"><small>01</small> Escena</button>
                <button type="button" data-catalog-jump="catalog-materials-options"><small>02</small> Superficie</button>
                <button type="button" data-catalog-jump="catalog-materials-notes"><small>03</small> Criterios</button>
            </nav>
            <div class="lab-columns lab-material-layout">
                <section class="lab-material-stage catalog-jump-target" id="catalog-materials-stage" tabindex="-1" aria-label="Demostración de materiales" data-running>
                    <div class="lab-instrument-label" aria-hidden="true"><span>02 / LUZ Y SUPERFICIE</span><span>VISTA EN VIVO</span></div>
                    <svg class="lab-filter-bank" aria-hidden="true" focusable="false">
                        <filter id="istar-lab-refraction" x="0" y="0" width="1" height="1" color-interpolation-filters="sRGB">
                            <feImage class="lab-lens-map" x="0" y="0" width="100%" height="100%" preserveAspectRatio="none" result="field"/>
                            <feDisplacementMap class="lab-lens-displacement" in="SourceGraphic" in2="field" scale="24" xChannelSelector="R" yChannelSelector="G"/>
                        </filter>
                    </svg>
                    <div class="lab-material-scene" aria-hidden="true">
                        <div class="lab-material-type"><span>Diseñar</span><span>para <em>responder</em>.</span><span>pensar.</span></div>
                        <svg class="lab-material-art" viewBox="0 0 800 430" preserveAspectRatio="xMidYMid slice">
                            <defs>
                                <pattern id="lab-material-grid" width="38" height="38" patternUnits="userSpaceOnUse"><path d="M0 38V0h38" fill="none" stroke="currentColor" stroke-opacity=".18"/></pattern>
                                <linearGradient id="lab-light-strip" x2="1" y2="1">
                                    <stop stop-color="var(--accent)" stop-opacity=".12"/><stop offset=".5" stop-color="var(--accent)"/><stop offset="1" stop-color="var(--accent)" stop-opacity=".35"/>
                                </linearGradient>
                            </defs>
                            <rect width="800" height="430" fill="url(#lab-material-grid)"/>
                            <g class="lab-light-lines" fill="none" stroke="url(#lab-light-strip)">
                                <path stroke-width="24" d="M-10 260C138 43 187 84 309 233S477 317 819 97"/>
                                <path stroke-width="4" d="M-10 277C138 60 187 101 309 250S477 334 819 114"/>
                                <path stroke-width="1.5" d="M-10 289C138 72 187 113 309 262S477 346 819 126"/>
                                <path stroke-width="1" d="M-10 305C138 88 187 128 309 278S477 362 819 142"/>
                            </g>
                            <g class="lab-material-stars" fill="currentColor">
                                <circle cx="110" cy="91" r="4"/><circle cx="183" cy="326" r="3"/><circle cx="380" cy="88" r="4"/>
                                <circle cx="483" cy="250" r="3"/><circle cx="631" cy="314" r="4"/><circle cx="719" cy="150" r="3"/>
                            </g>
                        </svg>
                        <div class="lab-material-ui">
                            <div class="lab-material-ui-row"><span><i></i>IstarCloud</span><span>Ejemplo</span></div>
                            <strong>Todo conectado.</strong>
                            <p>4 operativos · 1 en degradación</p>
                            <div class="lab-material-bars"><i style="height:36%"></i><i style="height:52%"></i><i style="height:44%"></i><i style="height:68%"></i><i style="height:58%"></i><i style="height:82%"></i><i style="height:72%"></i></div>
                        </div>
                        <div class="lab-material-stars"><i style="left:12%;top:18%"></i><i style="left:78%;top:24%"></i><i style="left:64%;top:72%"></i><i style="left:28%;top:80%"></i></div>
                    </div>
                    <div class="lab-material" data-material="liquid">
                        <span class="lab-material-badge"><i></i><span class="lab-material-badge-label">Líquido</span></span>
                        <div class="lab-material-copy">
                            <p class="lab-material-kicker">Material Istar / 04</p>
                            <h2>Vidrio líquido</h2>
                            <p class="lab-material-description">Refracción en el borde, centro limpio. La superficie responde a la luz sin tapar el contenido.</p>
                            <dl class="lab-material-meta">
                                <div><dt>Refracción</dt><dd data-read="refraction">24 px</dd></div>
                                <div><dt>Borde</dt><dd data-read="bezel">30 px</dd></div>
                                <div><dt>Foco</dt><dd data-read="focus">n = 1.5</dd></div>
                            </dl>
                        </div>
                    </div>
                </section>
                <section class="lab-stage lab-material-options catalog-jump-target" id="catalog-materials-options" tabindex="-1" aria-labelledby="lab-material-title">
                    <h2 id="lab-material-title">Superficie</h2>
                    <fieldset class="lab-material-choices" aria-label="Receta de material">
                        <legend class="lab-sr-only">Material</legend>
                        <label><input name="lab-material" type="radio" value="solid"> Sólido</label>
                        <label><input name="lab-material" type="radio" value="matte"> Mate</label>
                        <label><input name="lab-material" type="radio" value="glass"> Vidrio</label>
                        <label><input name="lab-material" type="radio" value="liquid" checked> Líquido</label>
                        <label><input name="lab-material" type="radio" value="luminous"> Luminoso</label>
                    </fieldset>
                    <label class="lab-compare"><input id="lab-material-compare" type="checkbox" role="switch"><span>Comparar con vidrio</span></label>
                    <div class="lab-slider">
                        <label for="lab-refraction-scale">Refracción</label><output for="lab-refraction-scale">24 px</output>
                        <input id="lab-refraction-scale" type="range" min="0" max="48" value="24">
                    </div>
                    <div class="lab-slider">
                        <label for="lab-bezel-scale">Grosor del borde</label><output for="lab-bezel-scale">30 px</output>
                        <input id="lab-bezel-scale" type="range" min="8" max="60" step="2" value="30">
                    </div>
                    <div class="lab-slider">
                        <label for="lab-light-scale">Luz especular</label><output for="lab-light-scale">62 %</output>
                        <input id="lab-light-scale" type="range" min="0" max="100" value="62">
                    </div>
                    <button class="lab-btn" type="button" data-background-pause>${icon('pause')} Pausar fondo</button>
                    <button class="lab-btn" type="button" data-material-reset>Restablecer ajustes</button>
                    <p class="lab-material-status" role="status" aria-live="polite"></p>
                </section>
            </div>
            <section class="material-notes catalog-jump-target" id="catalog-materials-notes" tabindex="-1" aria-labelledby="material-notes-title">
                <div><p class="catalog-chapter">03 / CRITERIOS DE USO</p><h2 id="material-notes-title">La luz no reemplaza<br><em>la claridad.</em></h2></div>
                <dl>
                    <div><dt>01 / Contraste</dt><dd>El contenido debe leerse también cuando cambia el fondo.</dd></div>
                    <div><dt>02 / Preferencias</dt><dd>La transparencia reducida prioriza una superficie opaca.</dd></div>
                    <div><dt>03 / Alcance</dt><dd>La refracción es una mejora visual; la interacción sigue disponible sin ella.</dd></div>
                </dl>
            </section>
        </div>`;

    for (const button of container.querySelectorAll('[data-catalog-jump]')) {
        button.addEventListener('click', () => {
            const target = container.querySelector(`#${button.dataset.catalogJump}`);
            target?.scrollIntoView({ block: 'start', behavior: 'auto' });
            target?.focus({ preventScroll: true });
        });
    }
    const stage = container.querySelector('.lab-material-stage');
    const material = stage.querySelector('.lab-material');
    const heading = material.querySelector('h2');
    const description = material.querySelector('.lab-material-description');
    const kicker = material.querySelector('.lab-material-kicker');
    const badge = material.querySelector('.lab-material-badge-label');
    const map = stage.querySelector('.lab-lens-map');
    const displacement = stage.querySelector('.lab-lens-displacement');
    const compare = container.querySelector('#lab-material-compare');
    const refraction = container.querySelector('#lab-refraction-scale');
    const bezelInput = container.querySelector('#lab-bezel-scale');
    const lightInput = container.querySelector('#lab-light-scale');
    const outputs = {
        refraction: container.querySelector('output[for="lab-refraction-scale"]'),
        bezel: container.querySelector('output[for="lab-bezel-scale"]'),
        light: container.querySelector('output[for="lab-light-scale"]')
    };
    const meta = {
        refraction: material.querySelector('[data-read="refraction"]'),
        bezel: material.querySelector('[data-read="bezel"]'),
        focus: material.querySelector('[data-read="focus"]')
    };
    const pause = container.querySelector('[data-background-pause]');
    const status = container.querySelector('.lab-material-status');
    const copy = {
        solid: { name: 'Sólido', code: '01', description: 'Superficie estable y opaca. El contenido manda; no hay reflejo que compita.' },
        matte: { name: 'Mate', code: '02', description: 'Textura mineral. La luz se queda en la superficie, sin transparencia.' },
        glass: { name: 'Vidrio', code: '03', description: 'Desenfoque y profundidad. El fondo se suaviza sin desaparecer.' },
        liquid: { name: 'Vidrio líquido', code: '04', description: 'Refracción en el borde, centro limpio. La superficie responde a la luz sin tapar el contenido.' },
        luminous: { name: 'Luminoso', code: '05', description: 'La luz del acento nace dentro del material y se apaga hacia el centro.' }
    };
    const transparency = matchMedia('(prefers-reduced-transparency: reduce)');
    const svgBackdrop = CSS.supports('backdrop-filter', 'url("#istar-lab-refraction")') &&
        CSS.supports('(-webkit-app-region: drag)');
    let selected = 'liquid';
    let comparing = false;
    let paused = false;
    let visible = true;
    let refractionScale = Number(refraction.value);
    // Bezel values are normalized to even numbers at the source (slider step=2
    // plus this guard for programmatic sets) so the readout, meta and the
    // generated map always describe the same border — no hidden approximation.
    const normalizeBezel = (value) => Math.round(value / 2) * 2;
    let bezelScale = normalizeBezel(Number(bezelInput.value));
    let lightScale = Number(lightInput.value);
    let mapFrame = 0;
    let pointerFrame = 0;
    // Perf: box size/radius are cached between refreshes (invalidated by the
    // ResizeObserver and by render()); bezel slider drags reuse one map per frame.
    let cachedBox = null;
    let cachedRadius = 0;
    let lastMapHref = '';
    let observer;
    let resize;
    let disposed = false;
    function cleanupMaterial() {
        if (disposed) return;
        disposed = true;
        observer?.disconnect();
        resize?.disconnect();
        if (mapFrame) cancelAnimationFrame(mapFrame);
        if (pointerFrame) cancelAnimationFrame(pointerFrame);
        document.removeEventListener('istar:appearance', render);
        document.removeEventListener('visibilitychange', render);
        transparency.removeEventListener('change', render);
    }
    context.onCleanup?.(cleanupMaterial);

    function refreshMap() {
        if (!svgBackdrop || !visible || document.hidden || !stage.hasAttribute('data-refractive')) return;
        if (!cachedBox) {
            const box = material.getBoundingClientRect();
            if (!box.width || !box.height) return;
            cachedBox = { width: box.width, height: box.height };
        }
        if (!cachedRadius) cachedRadius = parseFloat(getComputedStyle(material).borderRadius) || 30;
        // The map is a smooth normal field stretched to the filter region: half
        // resolution keeps the encoded directions and cuts generated pixels 4x.
        // bezelScale is already normalized to even values (see normalizeBezel),
        // so the map border matches the displayed border exactly.
        const scale = lensMapResolution;
        const href = makeLensMap(cachedBox.width * scale, cachedBox.height * scale, cachedRadius * scale, bezelScale * scale);
        if (href !== lastMapHref) {
            lastMapHref = href;
            map.setAttribute('href', href);
        }
    }



    function scheduleMap() {
        if (mapFrame) return;
        mapFrame = requestAnimationFrame(() => {
            mapFrame = 0;
            refreshMap();
        });
    }

    function render() {
        cachedBox = null;
        cachedRadius = 0;
        const opaque = transparency.matches || document.documentElement.dataset.glass === 'solid';
        const active = selected === 'liquid' && !comparing && svgBackdrop && !opaque;
        const lightOn = !comparing && (selected === 'liquid' || selected === 'luminous');
        stage.toggleAttribute('data-opaque', opaque);
        stage.toggleAttribute('data-refractive', active);
        stage.toggleAttribute('data-running', visible && !paused && context.motionAllowed() && !document.hidden);
        material.dataset.material = comparing ? 'glass' : selected;
        material.classList.toggle('is-comparing', comparing);
        compare.disabled = selected === 'glass';
        compare.checked = comparing;
        refraction.disabled = !active;
        bezelInput.disabled = !active;
        lightInput.disabled = !lightOn;
        outputs.refraction.value = active ? `${refractionScale} px` : '–';
        outputs.bezel.value = active ? `${bezelScale} px` : '–';
        outputs.light.value = lightOn ? `${lightScale} %` : '–';
        meta.refraction.textContent = active ? `${refractionScale} px` : '–';
        meta.bezel.textContent = active ? `${bezelScale} px` : '–';
        meta.focus.textContent = active ? 'n = 1.5' : '–';
        const item = copy[selected];
        const shown = comparing ? copy.glass : item;
        heading.textContent = shown.name;
        description.textContent = shown.description;
        kicker.textContent = `Material Istar / ${shown.code}${comparing ? ' · comparación' : ''}`;
        badge.textContent = shown.name;
        material.style.setProperty('--lab-sheen', String(lightScale / 100));
        material.style.setProperty('--lab-rim-alpha', String(.2 + (lightScale / 100) * .6));
        const motionAllowed = context.motionAllowed();
        pause.disabled = !motionAllowed;
        pause.innerHTML = !motionAllowed ? `${icon('pause')} Fondo detenido · movimiento reducido`
            : paused ? `${icon('play')} Reanudar fondo` : `${icon('pause')} Pausar fondo`;
        if (opaque) status.textContent = 'Transparencia reducida: la superficie se vuelve opaca.';
        else if (comparing) status.textContent = 'Vidrio: desenfoque y luz de borde, sin desplazamiento.';
        else if (selected === 'glass') status.textContent = 'El material ya es vidrio; no hay desplazamiento que comparar.';
        else if (selected === 'liquid' && !svgBackdrop) status.textContent = 'Este navegador conserva la capa de vidrio; el mapa de desplazamiento no está disponible.';
        else if (selected === 'liquid') status.textContent = 'La lente desplaza el fondo cerca del borde; el centro queda limpio.';
        else if (selected === 'solid') status.textContent = 'Sólido: superficie opaca, sin reflejos ni desplazamiento.';
        else if (selected === 'matte') status.textContent = 'Mate: textura mineral, sin transparencia.';
        else status.textContent = 'Luminoso: luz del acento desde el interior; sin refracción.';
        if (!motionAllowed) status.textContent += ' Fondo detenido por movimiento reducido.';
        if (active) scheduleMap();
    }

    for (const control of container.querySelectorAll('[name="lab-material"]')) {
        control.addEventListener('change', () => {
            selected = control.value;
            comparing = false;
            compare.checked = false;
            render();
        });
    }
    compare.addEventListener('change', () => {
        comparing = compare.checked;
        render();
    });
    refraction.addEventListener('input', () => {
        refractionScale = Number(refraction.value);
        displacement.setAttribute('scale', String(refractionScale));
        outputs.refraction.value = `${refractionScale} px`;
        meta.refraction.textContent = `${refractionScale} px`;
    });
    bezelInput.addEventListener('input', () => {
        bezelScale = normalizeBezel(Number(bezelInput.value));
        if (bezelInput.value !== String(bezelScale)) bezelInput.value = String(bezelScale);
        outputs.bezel.value = `${bezelScale} px`;
        meta.bezel.textContent = `${bezelScale} px`;
        scheduleMap();
    });
    lightInput.addEventListener('input', () => {
        lightScale = Number(lightInput.value);
        material.style.setProperty('--lab-sheen', String(lightScale / 100));
        material.style.setProperty('--lab-rim-alpha', String(.2 + (lightScale / 100) * .6));
        outputs.light.value = `${lightScale} %`;
    });
    pause.addEventListener('click', () => {
        paused = !paused;
        render();
    });
    container.querySelector('[data-material-reset]').addEventListener('click', () => {
        refractionScale = 24;
        bezelScale = 30;
        lightScale = 62;
        refraction.value = '24';
        bezelInput.value = '30';
        lightInput.value = '62';
        displacement.setAttribute('scale', '24');
        render();
        context.announce('Ajustes de material restablecidos.');
    });
    // Always keep the latest coordinates as pending (even while a frame is in
    // flight) so a burst that ends at rest leaves the light at the final spot.
    let pendingLight = null;
    material.addEventListener('pointermove', (event) => {
        if (!context.motionAllowed() || event.pointerType === 'touch') return;
        pendingLight = { x: event.clientX, y: event.clientY };
        if (pointerFrame) return;
        pointerFrame = requestAnimationFrame(() => {
            pointerFrame = 0;
            if (!pendingLight) return;
            const { x, y } = pendingLight;
            pendingLight = null;
            const box = material.getBoundingClientRect();
            if (!box.width || !box.height) return;
            material.style.setProperty('--lab-light-x', `${100 * (x - box.left) / box.width}%`);
            material.style.setProperty('--lab-light-y', `${100 * (y - box.top) / box.height}%`);
        });
    });
    material.addEventListener('pointerleave', () => {
        if (pointerFrame) cancelAnimationFrame(pointerFrame);
        pointerFrame = 0;
        pendingLight = null;
        material.style.removeProperty('--lab-light-x');
        material.style.removeProperty('--lab-light-y');
    });
    observer = new IntersectionObserver(([entry]) => {
        visible = entry.isIntersecting;
        render();
    });
    observer.observe(stage);
    resize = new ResizeObserver((entries) => {
        const entry = entries[0];
        // borderBoxSize matches getBoundingClientRect() (the other cachedBox source);
        // contentRect alone is 2px smaller because of the 1px border.
        const border = entry?.borderBoxSize?.[0];
        const width = border?.inlineSize || entry?.contentRect?.width;
        const height = border?.blockSize || entry?.contentRect?.height;
        if (width && height) cachedBox = { width, height };
        // Computed radius changes without a size change crossing breakpoints
        // (480px: 30px -> 24px) and with zoom: always re-read it after a resize.
        cachedRadius = 0;
        scheduleMap();
    });
    resize.observe(material);
    document.addEventListener('istar:appearance', render);
    document.addEventListener('visibilitychange', render);
    transparency.addEventListener('change', render);
    render();
    return cleanupMaterial;
}
