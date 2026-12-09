const icons = {
    diagonal: '<path d="M7 17 17 7M8 7h9v9"/>',
    plus: '<path d="M12 5v14M5 12h14"/>',
    chat: '<path d="M20 11.5a8 8 0 0 1-8 8H5l1.4-3.3A8 8 0 1 1 20 11.5Z"/><path d="M9 11h6"/>',
    star: '<path d="M12 2.5c.7 5.6 3.9 8.8 9.5 9.5-5.6.7-8.8 3.9-9.5 9.5-.7-5.6-3.9-8.8-9.5-9.5 5.6-.7 8.8-3.9 9.5-9.5Z"/>',
    arrow: '<path d="M12 19V5m-6 6 6-6 6 6"/>',
    close: '<path d="m6 6 12 12M18 6 6 18"/>',
    more: '<circle cx="5" cy="12" r="1"/><circle cx="12" cy="12" r="1"/><circle cx="19" cy="12" r="1"/>',
    wave: '<path d="M3 12h4l2-5 4 10 3-7 2 2h3"/>',
    server: '<rect x="3" y="4" width="18" height="6" rx="2"/><rect x="3" y="14" width="18" height="6" rx="2"/><path d="M7 7h.01M7 17h.01"/>',
    search: '<circle cx="10.5" cy="10.5" r="5.5"/><path d="m15 15 4 4"/>',
    reload: '<path d="M19.5 10A7.5 7.5 0 0 0 6.8 6.8L4 9.5m0-5v5h5m-4.5 4.5a7.5 7.5 0 0 0 12.7 3.2l2.8-2.7m0 5v-5h-5"/>',
    panel: '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M14 5v14"/>'
};

function icon(name, className = '') {
    return `<svg class="product-icon ${className}" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">${icons[name]}</svg>`;
}

const agents = {
    atlas: {
        name: 'Atlas',
        role: 'Planificación',
        reply: 'Define un resultado que puedas comprobar. Divide el trabajo en dos decisiones y una prueba pequeña. Haz primero la prueba que reduzca más incertidumbre.'
    },
    lumen: {
        name: 'Lumen',
        role: 'Investigación',
        reply: 'Formula una pregunta concreta antes de comparar. Busca dos fuentes independientes y anota qué observaste, qué inferiste y qué falta confirmar.'
    },
    veta: {
        name: 'Veta',
        role: 'Revisión',
        reply: 'Prueba el recorrido más frecuente y luego su fallo más probable. Apunta en qué momento aparece la duda y qué información permitiría resolverla.'
    }
};

const initialConversation = {
    id: 1, title: 'Diseño del espacio de trabajo', agent: 'atlas',
    messages: [
        { kind: 'user', name: 'Tú', text: '¿Por dónde empiezo si quiero revisar mi espacio de trabajo?' },
        { kind: 'agent', name: 'Atlas', text: 'Elige una tarea que hagas todos los días y obsérvate al hacerla. Registra la primera interrupción, prueba un ajuste y repite la tarea antes de cambiar otra cosa.' }
    ]
};
const claw = { conversations: [initialConversation], active: 1, nextId: 2, inspector: false };

export function mountClaw(container, context) {
    container.innerHTML = `
        <section class="product-view product-claw" aria-label="IstarClaw">
            <header class="product-intro">
                <span class="product-eyebrow">UN ESPACIO PARA PENSAR ${icon('star')}</span>
                <h1>Istar<em>Claw</em><span class="product-intro-dot">.</span></h1>
                <p>Tu equipo de agentes, reunido alrededor de una conversación.</p>
                <span class="product-simulation"><span></span> Experiencia simulada · sin conexiones externas</span>
                <nav class="product-jumps" aria-label="Secciones de IstarClaw">
                    <button type="button" data-product-jump="threads"><small>01</small> Conversaciones</button>
                    <button type="button" data-product-jump="workspace"><small>02</small> Conversación</button>
                    <button type="button" data-product-jump="composer"><small>03</small> Escribir</button>
                </nav>
            </header>
            <div class="claw-layout">
                <aside class="product-rail" aria-label="Conversaciones" tabindex="-1" data-product-section="threads">
                    <div class="product-rail-head">
                        <h2>Conversaciones</h2>
                        <button class="product-icon-button" type="button" data-claw-new aria-label="Nueva conversación" title="Nueva conversación">${icon('plus')}</button>
                    </div>
                    <div class="claw-threads" data-claw-threads></div>
                    <div class="claw-agents"><h3>Agentes</h3><ul>${Object.entries(agents).map(([key, agent]) => `<li><span class="claw-agent-dot" aria-hidden="true"></span><span>${agent.name}</span><small>${agent.role}</small></li>`).join('')}</ul></div>
                    <div class="claw-rail-note"><span class="claw-rail-orbit" aria-hidden="true">${icon('star')}</span><p>Un espacio para explorar ideas y darles forma.</p><span>ISTAR / WORKSPACE 01</span></div>
                </aside>
                <section class="claw-workspace" aria-label="Conversación activa" tabindex="-1" data-product-section="workspace">
                    <header class="claw-toolbar">
                        <div class="claw-title-group"><span>ESPACIO DE TRABAJO / CONVERSACIÓN</span><h2 data-claw-title></h2></div>
                        <div class="claw-tools">
                            <label class="product-sr" for="claw-agent">Agente</label>
                            <select class="product-control" id="claw-agent" data-claw-agent>
                                ${Object.entries(agents).map(([key, agent]) => `<option value="${key}">${agent.name}</option>`).join('')}
                            </select>
                            <button type="button" class="product-icon-button" data-claw-inspect aria-label="Contexto del agente" aria-controls="claw-inspector" aria-expanded="false" title="Contexto del agente">${icon('panel')}</button>
                            <details class="product-menu">
                                <summary class="product-icon-button" aria-label="Opciones de conversación" title="Opciones de conversación">${icon('more')}</summary>
                                <div class="product-menu-popup"><button type="button" class="product-button" data-claw-fail aria-pressed="false">Simular error en la próxima respuesta</button><button type="button" class="product-button" data-claw-clear>Vaciar mensajes</button></div>
                            </details>
                        </div>
                    </header>
                    <div class="claw-context-chips"><span>Contexto local</span><span>Sin conexiones</span><span>Simulado</span></div>
                    <div class="claw-activity">
                        <div class="claw-feed-wrap"><div class="claw-feed" data-claw-feed role="log" aria-label="Mensajes" tabindex="0"></div><button type="button" class="claw-new-message" data-claw-new-message hidden>Ver respuesta nueva ${icon('arrow')}</button></div>
                        <aside class="claw-inspector" id="claw-inspector" data-claw-inspector aria-label="Contexto del agente" hidden>
                            <span class="product-agent-mark">${icon('star')}</span>
                            <h3 data-claw-inspector-name></h3>
                            <p data-claw-inspector-role></p>
                            <dl><div><dt>Ejecución</dt><dd>Local simulada</dd></div><div><dt>Herramientas</dt><dd>Sin conexiones</dd></div></dl>
                        </aside>
                    </div>
                    <div class="claw-compose" tabindex="-1" data-product-section="composer">
                        <div class="claw-agent-line"><span class="claw-agent-live"></span><span data-claw-active-agent></span><span>·</span><span>respuesta simulada</span><span class="claw-draft-note" data-claw-draft-note hidden>· Borrador hasta recargar</span></div>
                        <div class="claw-processing" role="status" data-claw-progress></div>
                        <p class="claw-suggestion-status" role="status" data-claw-suggestion-status></p>
                        <div class="claw-recovery" data-claw-recovery hidden><span data-claw-recovery-text>La respuesta quedó pendiente.</span><button type="button" class="product-button" data-claw-retry></button></div>
                        <form data-claw-composer class="claw-composer product-glass">
                            <label class="product-sr" for="claw-prompt">Mensaje al agente</label>
                            <textarea id="claw-prompt" name="message" rows="1" maxlength="1000" placeholder="Escribe un mensaje…" required></textarea>
                            <div class="claw-compose-actions">
                                <button type="button" class="product-button" data-claw-example>Probar con un ejemplo</button>
                                <button class="product-button product-primary" type="submit" data-claw-send>Enviar ${icon('arrow')}</button>
                                <button class="product-button" type="button" data-claw-cancel hidden>Cancelar ${icon('close')}</button>
                            </div>
                        </form>
                    </div>
                </section>
            </div>
        </section>`;

    const query = (selector) => container.querySelector(selector);
    const threads = query('[data-claw-threads]');
    const feed = query('[data-claw-feed]');
    const newMessage = query('[data-claw-new-message]');
    const prompt = query('#claw-prompt');
    const select = query('[data-claw-agent]');
    const send = query('[data-claw-send]');
    const cancel = query('[data-claw-cancel]');
    const retry = query('[data-claw-retry]');
    const recovery = query('[data-claw-recovery]');
    const recoveryText = query('[data-claw-recovery-text]');
    const simulateFailure = query('[data-claw-fail]');
    const progress = query('[data-claw-progress]');
    const draftNote = query('[data-claw-draft-note]');
    const suggestionStatus = query('[data-claw-suggestion-status]');
    const inspector = query('[data-claw-inspector]');
    const inspectorButton = query('[data-claw-inspect]');
    const motionAllowed = context?.motionAllowed ?? (() => !matchMedia('(prefers-reduced-motion: reduce)').matches);
    let pending = null;
    context.onCleanup?.(() => cancelPending('', true));

    const current = () => claw.conversations.find(({ id }) => id === claw.active);
    const nearLatest = () => feed.scrollHeight - feed.scrollTop - feed.clientHeight <= 48;
    function hideNewMessage() {
        if (document.activeElement === newMessage) feed.focus({ preventScroll: true });
        newMessage.hidden = true;
    }
    function showLatest() {
        feed.scrollTop = feed.scrollHeight;
        hideNewMessage();
    }

    function updateThreadStatus(conversation) {
        const state = threads.querySelector(`[data-thread-id="${conversation.id}"] .claw-thread-state`);
        if (!state) return;
        const parts = [];
        if (conversation.draft) parts.push('Borrador');
        if (pending?.conversation === conversation) parts.push('Respondiendo');
        else if (conversation.retryAgent) parts.push(conversation.retryReason === 'error' ? 'Error simulado' : 'Respuesta pendiente');
        state.textContent = parts.join(' · ');
        state.hidden = parts.length === 0;
    }

    function renderThreads() {
        threads.replaceChildren();
        for (const item of claw.conversations) {
            const button = document.createElement('button');
            button.className = 'claw-thread';
            button.type = 'button';
            button.dataset.threadId = item.id;
            button.setAttribute('aria-pressed', String(item.id === claw.active));
            button.innerHTML = icon('chat');
            const copy = document.createElement('span');
            copy.className = 'claw-thread-copy';
            const label = document.createElement('span');
            label.textContent = item.title;
            const state = document.createElement('span');
            state.className = 'claw-thread-state';
            copy.append(label, state);
            button.append(copy);
            button.addEventListener('click', () => {
                if (claw.active === item.id) return;
                cancelPending('', true);
                claw.active = item.id;
                render(true);
                threads.querySelector('[aria-pressed="true"]').focus();
            });
            threads.append(button);
            updateThreadStatus(item);
        }
    }

    function renderMessage(message, animate) {
        const article = document.createElement('article');
        article.className = `claw-message claw-message-${message.kind}`;
        if (animate && motionAllowed()) article.classList.add('product-enter');
        if (message.kind === 'agent') article.innerHTML = `<span class="product-agent-mark">${icon('star')}</span>`;
        const copy = document.createElement('div');
        const name = document.createElement('h3');
        const body = document.createElement('p');
        name.textContent = message.name;
        body.textContent = message.text;
        copy.append(name, body);
        article.append(copy);
        feed.append(article);
    }

    function updateInspector() {
        const activeAgent = agents[current().agent];
        inspector.hidden = !claw.inspector;
        inspectorButton.setAttribute('aria-expanded', String(claw.inspector));
        query('[data-claw-inspector-name]').textContent = activeAgent.name;
        query('[data-claw-inspector-role]').textContent = activeAgent.role;
        query('[data-claw-active-agent]').textContent = `${activeAgent.name} · ${activeAgent.role}`;
    }

    function render(animate = false) {
        const active = current();
        renderThreads();
        prompt.value = active.draft || '';
        draftNote.hidden = !active.draft;
        suggestionStatus.textContent = '';
        select.value = active.agent;
        query('[data-claw-title]').textContent = active.title;
        simulateFailure.setAttribute('aria-pressed', String(Boolean(active.failNext)));
        updateInspector();
        renderRecovery();
        feed.replaceChildren();
        if (active.messages.length) {
            for (const message of active.messages) renderMessage(message, animate);
        } else {
            feed.innerHTML = `<div class="claw-empty"><span class="claw-empty-symbol" aria-hidden="true">${icon('star')}</span><span class="claw-empty-kicker">COMIENZA UNA CONVERSACIÓN</span><h3>Las buenas ideas<br>empiezan aquí.</h3><p>Elige un punto de partida o escribe tu propia pregunta.</p><div class="claw-starters"><button type="button" data-claw-starter="idea">Explorar una idea ${icon('diagonal')}</button><button type="button" data-claw-starter="plan">Crear un plan ${icon('diagonal')}</button><button type="button" data-claw-starter="review">Revisar un proyecto ${icon('diagonal')}</button></div></div>`;
        }
        showLatest();
    }

    function setPending(isPending, message = '') {
        send.hidden = isPending;
        cancel.hidden = !isPending;
        progress.textContent = message;
        progress.classList.toggle('is-processing', isPending);
        renderRecovery();
    }

    function saveDraft() {
        current().draft = prompt.value;
        draftNote.hidden = !prompt.value;
        updateThreadStatus(current());
    }

    function addSuggestion(text) {
        const combined = prompt.value ? `${prompt.value}\n\n${text}` : text;
        if (combined.length > prompt.maxLength) {
            suggestionStatus.textContent = 'La sugerencia supera el límite de 1000 caracteres. Tu borrador sigue intacto.';
        } else {
            const hadDraft = Boolean(prompt.value);
            prompt.value = combined;
            saveDraft();
            suggestionStatus.textContent = hadDraft ? 'Sugerencia añadida al borrador.' : 'Sugerencia lista para editar.';
        }
        prompt.focus();
        prompt.setSelectionRange(prompt.value.length, prompt.value.length);
    }

    function renderRecovery() {
        const agentKey = current()?.retryAgent;
        recovery.hidden = !agentKey || Boolean(pending);
        recovery.dataset.reason = current()?.retryReason || 'cancelled';
        recoveryText.textContent = current()?.retryReason === 'error'
            ? 'Error simulado: la respuesta no se completó.'
            : 'La respuesta quedó pendiente.';
        if (agentKey) retry.textContent = `Reintentar con ${agents[agentKey].name}`;
        updateThreadStatus(current());
    }

    function cancelPending(message = '', preserve = false) {
        if (pending) {
            clearTimeout(pending.handle);
            if (preserve) {
                pending.conversation.retryAgent = pending.agentKey;
                pending.conversation.retryReason = 'cancelled';
            }
            pending = null;
        }
        setPending(false, message);
    }

    function requestReply(conversation, agentKey) {
        const agent = agents[agentKey];
        const shouldFail = Boolean(conversation.failNext);
        conversation.failNext = false;
        simulateFailure.setAttribute('aria-pressed', 'false');
        conversation.retryAgent = null;
        conversation.retryReason = null;
        pending = { conversation, agentKey, handle: window.setTimeout(() => {
            const restoreFocus = document.activeElement === cancel;
            pending = null;
            if (shouldFail) {
                conversation.retryAgent = agentKey;
                conversation.retryReason = 'error';
                setPending(false, 'No se pudo completar la respuesta. Error simulado.');
                if (restoreFocus) retry.focus();
                return;
            }
            setPending(false, `Respuesta simulada de ${agent.name} recibida.`);
            const reply = { kind: 'agent', name: agent.name, text: agent.reply };
            conversation.messages.push(reply);
            const followReply = nearLatest();
            renderMessage(reply, true);
            if (followReply) showLatest();
            else newMessage.hidden = false;
            if (restoreFocus) prompt.focus();
        }, 1000) };
        setPending(true, `${agent.name} prepara una respuesta…`);
    }

    query('[data-claw-new]').addEventListener('click', () => {
        cancelPending('', true);
        const id = claw.nextId++;
        claw.conversations.unshift({ id, title: `Nueva conversación ${id}`, agent: 'atlas', messages: [] });
        claw.active = id;
        render(true);
        prompt.focus();
    });

    select.addEventListener('change', () => {
        current().agent = select.value;
        updateInspector();
    });

    inspectorButton.addEventListener('click', () => {
        claw.inspector = !claw.inspector;
        updateInspector();
    });

    simulateFailure.addEventListener('click', () => {
        const conversation = current();
        conversation.failNext = !conversation.failNext;
        simulateFailure.setAttribute('aria-pressed', String(conversation.failNext));
        container.querySelector('.product-menu').open = false;
        progress.textContent = conversation.failNext
            ? 'La próxima respuesta simulará un error.'
            : 'Se desactivó el error simulado.';
        prompt.focus();
    });

    query('[data-claw-clear]').addEventListener('click', () => {
        cancelPending();
        current().messages = [];
        current().retryAgent = null;
        current().retryReason = null;
        current().failNext = false;
        container.querySelector('.product-menu').open = false;
        render();
        context?.announce?.('Se vació la conversación.');
        prompt.focus();
    });

    feed.addEventListener('click', (event) => {
        const starter = event.target.closest('[data-claw-starter]');
        if (!starter) return;
        const prompts = {
            idea: 'Ayúdame a explorar una idea para mi próximo proyecto.',
            plan: 'Quiero convertir una idea en un plan de trabajo claro.',
            review: 'Ayúdame a revisar mi proyecto y encontrar oportunidades de mejora.'
        };
        addSuggestion(prompts[starter.dataset.clawStarter]);
    });

    query('[data-claw-example]').addEventListener('click', () => {
        addSuggestion('Quiero mejorar la primera experiencia de una app. ¿Qué debería probar hoy?');
    });
    feed.addEventListener('scroll', () => { if (nearLatest()) hideNewMessage(); });
    newMessage.addEventListener('click', () => { showLatest(); feed.focus(); });
    prompt.addEventListener('input', () => { suggestionStatus.textContent = ''; saveDraft(); });
    cancel.addEventListener('click', () => {
        cancelPending('Respuesta cancelada.', true);
        retry.focus();
    });
    retry.addEventListener('click', () => {
        const conversation = current();
        if (pending || !conversation.retryAgent) return;
        requestReply(conversation, conversation.retryAgent);
        cancel.focus();
    });

    query('[data-claw-composer]').addEventListener('submit', (event) => {
        event.preventDefault();
        const content = prompt.value.trim();
        if (!content || pending) return;
        const conversation = current();
        const agentKey = conversation.agent;
        const message = { kind: 'user', name: 'Tú', text: content };
        if (!conversation.messages.length) {
            conversation.title = content;
            query('[data-claw-title]').textContent = conversation.title;
            renderThreads();
            feed.replaceChildren();
        }
        conversation.messages.push(message);
        renderMessage(message, true);
        prompt.value = '';
        saveDraft();
        suggestionStatus.textContent = '';
        prompt.focus();
        showLatest();
        requestReply(conversation, agentKey);
    });

    for (const button of container.querySelectorAll('[data-product-jump]')) {
        button.addEventListener('click', () => {
            const target = container.querySelector(`[data-product-section="${button.dataset.productJump}"]`);
            target?.scrollIntoView({ block: 'start', behavior: context?.motionAllowed?.() ? 'smooth' : 'auto' });
            target?.focus({ preventScroll: true });
        });
    }
    render();
    return () => cancelPending('', true);
}

const services = [
    { id: 'edge', name: 'Pasarela', region: 'México', status: 'ok', latency: 43, capacity: 34 },
    { id: 'jobs', name: 'Ejecutor', region: 'México', status: 'ok', latency: 74, capacity: 58 },
    { id: 'index', name: 'Índice', region: 'Europa', status: 'warn', latency: 186, capacity: 86 },
    { id: 'store', name: 'Almacén', region: 'Europa', status: 'ok', latency: 115, capacity: 63 },
    { id: 'relay', name: 'Relé', region: 'EE. UU.', status: 'ok', latency: 92, capacity: 49 },
    { id: 'archive', name: 'Archivo', region: 'EE. UU.', status: 'maintenance', latency: null, capacity: 12 }
];
const statusLabels = { ok: 'Operativo', warn: 'Degradado', maintenance: 'En mantenimiento' };
const periods = {
    '1h': { label: 'Última hora', values: [91, 105, 94, 101, 113, 96, 89] },
    '24h': { label: 'Últimas 24 horas', values: [102, 129, 117, 172, 121, 111, 98] }
};
const cloud = { filter: 'all', search: '', period: '1h', density: false, service: 'edge' };

export function mountCloud(container, context) {
    const continuedReview = context?.routeParams?.get('service') === 'index';
    if (continuedReview) {
        cloud.service = 'index';
        cloud.filter = 'all';
        cloud.search = '';
    }
    const degradedService = services.find(({ status }) => status === 'warn');
    const maintenanceService = services.find(({ status }) => status === 'maintenance');
    container.innerHTML = `
        <section class="product-view product-cloud" aria-label="IstarCloud">
            <header class="product-intro">
                <span class="product-eyebrow">CLARIDAD PARA OPERAR ${icon('wave')}</span>
                <h1>Istar<em>Cloud</em><span class="product-intro-dot">.</span></h1>
                <p>Tu infraestructura, en perspectiva.</p>
                <span class="product-simulation"><span></span> Datos de ejemplo · simulación local</span>
                <nav class="product-jumps" aria-label="Secciones de IstarCloud">
                    <button type="button" data-product-jump="overview"><small>01</small> Resumen</button>
                    <button type="button" data-product-jump="services"><small>02</small> Servicios</button>
                    <button type="button" data-product-jump="detail"><small>03</small> Detalle</button>
                </nav>
            </header>
            <div class="cloud-shell">
                <header class="cloud-toolbar">
                    <div class="cloud-health">${icon('wave')}<h2>Infraestructura</h2><span class="cloud-clock" data-cloud-clock aria-hidden="true">--:--:--</span></div>
                    <div class="cloud-tools">
                        <button type="button" class="product-button" data-cloud-refresh>${icon('reload')} Actualizar</button>
                        <details class="product-menu">
                            <summary class="product-icon-button" aria-label="Opciones de simulación" title="Opciones de simulación">${icon('more')}</summary>
                            <div class="product-menu-popup"><button type="button" class="product-button" data-cloud-fail>Simular error de actualización</button></div>
                        </details>
                    </div>
                </header>
                <div class="cloud-feedback" data-cloud-feedback role="status"><span data-cloud-feedback-text></span><button type="button" class="product-button cloud-retry" data-cloud-retry hidden>Reintentar actualización</button></div>
                <div class="cloud-network" aria-label="Tres regiones de ejemplo: México, Europa y Estados Unidos">
                    <div class="cloud-network-copy"><span>RED / VISTA GENERAL</span><strong>Todo conectado.<br><em>Todo en contexto.</em></strong><p>Una lectura rápida de tus regiones y servicios.</p></div>
                    <svg class="cloud-network-graphic" viewBox="0 0 600 150" fill="none" aria-hidden="true" focusable="false">
                        <path class="cloud-network-grid" d="M0 35H600M0 75H600M0 115H600M75 0V150M175 0V150M275 0V150M375 0V150M475 0V150M575 0V150"/>
                        <path class="cloud-network-path" d="M54 108 C134 108 142 46 235 69 S347 111 427 47 S512 45 568 68"/>
                        <path class="cloud-network-link" d="M54 108 L235 69 L427 47"/>
                        <circle class="cloud-network-halo" cx="54" cy="108" r="14"/><circle class="cloud-network-node" cx="54" cy="108" r="4"/>
                        <circle class="cloud-network-halo" cx="235" cy="69" r="14"/><circle class="cloud-network-node" cx="235" cy="69" r="4"/>
                        <circle class="cloud-network-halo" cx="427" cy="47" r="14"/><circle class="cloud-network-node" cx="427" cy="47" r="4"/>
                        <text x="54" y="139">MÉXICO</text><text x="235" y="100">EE. UU.</text><text x="427" y="78">EUROPA</text>
                        <text class="cloud-network-index" x="44" y="96">01</text><text class="cloud-network-index" x="225" y="57">02</text><text class="cloud-network-index" x="417" y="35">03</text>
                    </svg>
                </div>
                <section class="cloud-overview" aria-label="Resumen de infraestructura" tabindex="-1" data-product-section="overview">
                    <div class="cloud-kpis">
                        <div><p>Operativos</p><strong>${services.filter(({ status }) => status === 'ok').length}<span> / ${services.length}</span></strong><small>de ${services.length} servicios en la muestra</small></div>
                        <div><p>Con degradación</p><strong class="cloud-warning">${services.filter(({ status }) => status === 'warn').length}</strong><small>${degradedService ? `${degradedService.name} · ${degradedService.region}` : 'Sin casos en la muestra'}</small></div>
                        <div><p>En mantenimiento</p><strong>${services.filter(({ status }) => status === 'maintenance').length}</strong><small>${maintenanceService ? `${maintenanceService.name} · ${maintenanceService.region}` : 'Sin casos en la muestra'}</small></div>
                    </div>
                    <div class="cloud-chart">
                        <div class="cloud-chart-top">
                            <div><h3>Latencia de red</h3><p data-cloud-sample></p></div>
                            <div class="cloud-periods" role="group" aria-label="Período de latencia">
                                <button class="product-button" type="button" data-cloud-period="1h">1 h</button>
                                <button class="product-button" type="button" data-cloud-period="24h">24 h</button>
                            </div>
                        </div>
                        <figure aria-label="Gráfica de latencia. Línea punteada ámbar: umbral de referencia de la muestra.">
                            <svg class="cloud-chart-svg" viewBox="0 0 420 114" preserveAspectRatio="none" aria-hidden="true" focusable="false">
                                <path class="cloud-chart-grid" d="M12 20H408M12 55H408M12 90H408"/>
                                <path class="cloud-chart-threshold" d="M12 48H408"/>
                                <path class="cloud-chart-area" data-cloud-area/>
                                <path class="cloud-chart-line" data-cloud-line/>
                                <circle class="cloud-chart-point" r="4" data-cloud-point/>
                            </svg>
                            <label class="cloud-scrubber"><span>Muestra</span><input type="range" min="0" max="6" value="6" step="1" data-cloud-scrubber aria-label="Muestra de latencia"></label>
                            <p class="cloud-threshold-legend">Línea punteada: umbral de referencia de la muestra</p>
                        </figure>
                    </div>
                </section>
                <div class="cloud-data">
                    <section class="cloud-services" aria-label="Servicios" tabindex="-1" data-product-section="services">
                        <div class="cloud-filters">
                            <label class="cloud-search">${icon('search')}<span class="product-sr">Buscar servicio o región</span><input type="search" placeholder="Buscar servicio o región" data-cloud-search aria-keyshortcuts="Alt+/"><kbd aria-hidden="true" title="Pulsa Alt y / para buscar">Alt /</kbd></label>
                            <label class="product-sr" for="cloud-status">Estado</label>
                            <select class="product-control" id="cloud-status" data-cloud-filter>
                                <option value="all">Todos los estados</option>
                                ${Object.entries(statusLabels).map(([key, label]) => `<option value="${key}">${label}</option>`).join('')}
                            </select>
                            <button class="product-button" type="button" data-cloud-density aria-pressed="false">Vista compacta</button>
                        </div>
                        <div class="cloud-filter-context" data-cloud-filter-context hidden>
                            <span data-cloud-filter-summary></span>
                            <button class="cloud-clear-filters" type="button" data-cloud-clear>Limpiar filtros</button>
                        </div>
                        <p id="cloud-table-hint" class="cloud-table-hint">Desliza la tabla horizontalmente; con teclado, enfócala y usa las flechas ← →.</p>
                        <div class="cloud-table-scroll" tabindex="0" role="region" aria-label="Tabla de servicios" aria-describedby="cloud-table-hint">
                            <table class="cloud-table">
                                <caption class="product-sr">Servicios de ejemplo por región, estado y latencia</caption>
                                <thead><tr><th scope="col">Servicio</th><th scope="col">Región</th><th scope="col">Estado</th><th scope="col">Latencia</th></tr></thead>
                                <tbody data-cloud-rows></tbody>
                            </table>
                        </div>
                        <p class="cloud-result" data-cloud-result role="status"></p>
                    </section>
                    <aside class="cloud-detail" aria-label="Detalle del servicio" tabindex="-1" data-cloud-detail data-product-section="detail"></aside>
                </div>
            </div>
        </section>`;

    const query = (selector) => container.querySelector(selector);
    const rows = query('[data-cloud-rows]');
    const search = query('[data-cloud-search]');
    const select = query('[data-cloud-filter]');
    const filterContext = query('[data-cloud-filter-context]');
    const filterSummary = query('[data-cloud-filter-summary]');
    const clearFilters = query('[data-cloud-clear]');
    const density = query('[data-cloud-density]');
    const refresh = query('[data-cloud-refresh]');
    const fail = query('[data-cloud-fail]');
    const feedback = query('[data-cloud-feedback]');
    const feedbackText = query('[data-cloud-feedback-text]');
    const retryUpdate = query('[data-cloud-retry]');
    if (continuedReview) {
        feedback.dataset.phase = 'context';
        feedbackText.textContent = 'Revisión de ejemplo: Índice seleccionado y filtros restablecidos.';
    }
    const scrubber = query('[data-cloud-scrubber]');
    const path = query('[data-cloud-line]');
    const area = query('[data-cloud-area]');
    const point = query('[data-cloud-point]');
    const sample = query('[data-cloud-sample]');
    const detail = query('[data-cloud-detail]');
    let timer = 0;
    let chartAnimation;
    const syncMotion = () => {
        if (!context?.motionAllowed?.()) chartAnimation?.cancel();
    };
    function focusSearchShortcut(event) {
        if (event.key !== '/' || !event.altKey || event.defaultPrevented || event.repeat || event.isComposing || event.ctrlKey || event.metaKey || event.getModifierState('AltGraph')) return;
        if (document.querySelector('dialog[open]') || (event.target instanceof Element && event.target.closest('input, textarea, select, [contenteditable]:not([contenteditable="false"]), [role="textbox"]'))) return;
        event.preventDefault();
        search.focus();
    }

    // Status chips and detail are built with textContent: simulated data never
    // reaches innerHTML (only the static icon path in icon() is markup).
    function status(statusKey) {
        const chip = document.createElement('span');
        chip.className = 'cloud-status';
        chip.dataset.status = statusKey;
        const dot = document.createElement('span');
        dot.setAttribute('aria-hidden', 'true');
        chip.append(dot, statusLabels[statusKey]);
        return chip;
    }

    function renderDetail(service) {
        detail.replaceChildren();
        if (!service) {
            const heading = document.createElement('h3');
            heading.textContent = 'Detalle del servicio';
            const explanation = document.createElement('p');
            explanation.textContent = 'La selección actual está fuera de los filtros. Elige un servicio visible o limpia los filtros.';
            const clear = document.createElement('button');
            clear.type = 'button';
            clear.className = 'product-button';
            clear.textContent = 'Limpiar filtros';
            clear.addEventListener('click', clearAllFilters);
            detail.append(heading, explanation, clear);
            return;
        }
        const latencies = services.filter(({ latency }) => latency !== null).map(({ latency }) => latency);
        const meanLatency = Math.round(latencies.reduce((sum, value) => sum + value, 0) / latencies.length);
        const delta = service.latency === null ? '—' : `${service.latency - meanLatency > 0 ? '+' : ''}${service.latency - meanLatency} ms`;
        const headingWrap = document.createElement('div');
        headingWrap.className = 'cloud-detail-heading';
        const mark = document.createElement('span');
        mark.className = 'product-agent-mark';
        mark.innerHTML = icon('server');
        const titles = document.createElement('div');
        const name = document.createElement('h3');
        name.textContent = service.name;
        const region = document.createElement('p');
        region.textContent = service.region;
        titles.append(name, region);
        headingWrap.append(mark, titles);
        const capacityLabel = document.createElement('label');
        capacityLabel.className = 'cloud-capacity';
        const capacityText = document.createElement('span');
        capacityText.textContent = 'Capacidad utilizada ';
        const capacityValue = document.createElement('strong');
        capacityValue.textContent = `${service.capacity}%`;
        capacityText.append(capacityValue);
        const meter = document.createElement('meter');
        meter.min = '0';
        meter.max = '100';
        meter.value = String(service.capacity);
        meter.textContent = `${service.capacity}%`;
        capacityLabel.append(capacityText, meter);
        const facts = document.createElement('dl');
        const factRows = [
            ['Latencia', service.latency === null ? 'Sin datos' : `${service.latency} ms`],
            ['Delta vs media', delta],
            ['Origen', 'Simulación local']
        ];
        for (const [term, value] of factRows) {
            const fact = document.createElement('div');
            const termElement = document.createElement('dt');
            termElement.textContent = term;
            const valueElement = document.createElement('dd');
            valueElement.textContent = value;
            fact.append(termElement, valueElement);
            facts.append(fact);
        }
        detail.append(headingWrap, status(service.status), capacityLabel, facts);
    }

    function renderRows() {
        const needle = cloud.search.trim().toLocaleLowerCase('es');
        const activeFilters = [];
        if (needle) activeFilters.push(`Búsqueda: ${cloud.search.trim()}`);
        if (cloud.filter !== 'all') activeFilters.push(`Estado: ${statusLabels[cloud.filter]}`);
        filterContext.hidden = activeFilters.length === 0;
        filterSummary.textContent = activeFilters.join(' · ');
        const visible = services.filter((service) => {
            const matchesText = `${service.name} ${service.region}`.toLocaleLowerCase('es').includes(needle);
            return matchesText && (cloud.filter === 'all' || service.status === cloud.filter);
        });
        rows.replaceChildren();
        if (visible.length) {
            for (const service of visible) {
                const row = document.createElement('tr');
                if (service.id === cloud.service) row.className = 'cloud-selected';
                const head = document.createElement('th');
                head.scope = 'row';
                const pick = document.createElement('button');
                pick.className = 'cloud-service-button';
                pick.type = 'button';
                pick.dataset.cloudService = service.id;
                pick.setAttribute('aria-pressed', String(service.id === cloud.service));
                pick.textContent = service.name;
                head.append(pick);
                const region = document.createElement('td');
                region.textContent = service.region;
                const state = document.createElement('td');
                state.append(status(service.status));
                const latency = document.createElement('td');
                latency.textContent = service.latency === null ? 'Sin datos' : `${service.latency} ms`;
                row.append(head, region, state, latency);
                rows.append(row);
            }
        } else {
            const row = document.createElement('tr');
            row.className = 'cloud-empty-row';
            const cell = document.createElement('td');
            cell.colSpan = 4;
            const message = document.createElement('span');
            message.textContent = 'Sin servicios con esos filtros. ';
            const clear = document.createElement('button');
            clear.type = 'button';
            clear.className = 'product-button';
            clear.textContent = 'Limpiar filtros';
            clear.addEventListener('click', clearAllFilters);
            cell.append(message, clear);
            row.append(cell);
            rows.append(row);
        }
        query('[data-cloud-result]').textContent = visible.length
            ? `${visible.length} ${visible.length === 1 ? 'servicio' : 'servicios'}`
            : 'No hay servicios con esos filtros.';
        renderDetail(visible.find(({ id }) => id === cloud.service));
    }

    function chartPoints() {
        return periods[cloud.period].values.map((value, index) => [12 + index * 66, Math.round(100 - value * .47)]);
    }

    function renderSample() {
        const index = Number(scrubber.value);
        const [x, y] = chartPoints()[index];
        const value = periods[cloud.period].values[index];
        point.setAttribute('cx', x);
        point.setAttribute('cy', y);
        sample.textContent = `${value} ms · muestra ${index + 1} de 7`;
        scrubber.setAttribute('aria-valuetext', sample.textContent);
    }

    function renderPeriod(animate = false) {
        const data = chartPoints();
        const segments = data.map(([x, y], index) => `${index === 0 ? 'M' : 'L'}${x} ${y}`).join(' ');
        path.setAttribute('d', segments);
        area.setAttribute('d', `${segments} V100 H12 Z`);
        for (const button of container.querySelectorAll('[data-cloud-period]')) {
            button.setAttribute('aria-pressed', String(button.dataset.cloudPeriod === cloud.period));
        }
        const label = periods[cloud.period].label.toLocaleLowerCase('es');
        scrubber.closest('figure').setAttribute('aria-label', `Latencia de red · ${label}`);
        renderSample();
        chartAnimation?.cancel();
        if (animate && context?.motionAllowed?.() && typeof path.animate === 'function') {
            const length = path.getTotalLength();
            chartAnimation = path.animate(
                [{ strokeDasharray: `${length}`, strokeDashoffset: length }, { strokeDasharray: `${length}`, strokeDashoffset: 0 }],
                { duration: 460, easing: 'cubic-bezier(.2,.75,.2,1)' }
            );
        }
    }

    function refreshCloud(shouldFail = false) {
        if (timer) return;
        query('[data-cloud-rows]').setAttribute('aria-busy', 'true');
        feedback.dataset.phase = 'loading';
        feedbackText.textContent = 'Actualizando el estado…';
        retryUpdate.hidden = true;
        refresh.setAttribute('aria-disabled', 'true');
        fail.closest('details').open = false;
        if (shouldFail) refresh.focus();
        timer = window.setTimeout(() => {
            timer = 0;
            query('[data-cloud-rows]').removeAttribute('aria-busy');
            refresh.removeAttribute('aria-disabled');
            feedback.dataset.phase = shouldFail ? 'error' : 'ready';
            feedbackText.textContent = shouldFail
                ? 'No se pudo actualizar. Se muestran los últimos datos de ejemplo.'
                : 'Estado de ejemplo actualizado.';
            retryUpdate.hidden = !shouldFail;
        }, 620);
    }

    search.value = cloud.search;
    select.value = cloud.filter;
    density.setAttribute('aria-pressed', String(cloud.density));
    query('.cloud-shell').classList.toggle('cloud-dense', cloud.density);
    function clearContextNotice() {
        if (feedback.dataset.phase !== 'context') return;
        feedbackText.textContent = '';
        delete feedback.dataset.phase;
    }
    function clearAllFilters() {
        cloud.search = '';
        cloud.filter = 'all';
        search.value = '';
        select.value = 'all';
        renderRows();
        search.focus();
    }
    search.addEventListener('input', () => { clearContextNotice(); cloud.search = search.value; renderRows(); });
    select.addEventListener('change', () => { clearContextNotice(); cloud.filter = select.value; renderRows(); });
    clearFilters.addEventListener('click', clearAllFilters);
    density.addEventListener('click', () => {
        cloud.density = !cloud.density;
        density.setAttribute('aria-pressed', String(cloud.density));
        query('.cloud-shell').classList.toggle('cloud-dense', cloud.density);
    });
    rows.addEventListener('click', (event) => {
        const button = event.target.closest('[data-cloud-service]');
        if (!button) return;
        clearContextNotice();
        cloud.service = button.dataset.cloudService;
        renderRows();
        rows.querySelector('[aria-pressed="true"]')?.focus();
    });
    for (const button of container.querySelectorAll('[data-cloud-period]')) {
        button.addEventListener('click', () => {
            if (cloud.period === button.dataset.cloudPeriod) return;
            cloud.period = button.dataset.cloudPeriod;
            scrubber.value = '6';
            renderPeriod(true);
        });
    }
    scrubber.addEventListener('input', renderSample);
    refresh.addEventListener('click', () => refreshCloud());
    retryUpdate.addEventListener('click', () => refreshCloud());
    fail.addEventListener('click', () => refreshCloud(true));
    for (const button of container.querySelectorAll('[data-product-jump]')) {
        button.addEventListener('click', () => {
            const target = container.querySelector(`[data-product-section="${button.dataset.productJump}"]`);
            target?.scrollIntoView({ block: 'start', behavior: context?.motionAllowed?.() ? 'smooth' : 'auto' });
            target?.focus({ preventScroll: true });
        });
    }
    const network = query('.cloud-network');
    const signalObserver = typeof IntersectionObserver === 'function'
        ? new IntersectionObserver(entries => {
            for (const entry of entries) network.dataset.signal = entry.isIntersecting ? 'live' : 'paused';
        }, { threshold: .05 })
        : null;
    signalObserver?.observe(network);
    const clock = query('[data-cloud-clock]');
    const tickClock = () => {
        const now = new Date();
        clock.textContent = [now.getHours(), now.getMinutes(), now.getSeconds()].map(value => String(value).padStart(2, '0')).join(':');
    };
    tickClock();
    const clockTimer = window.setInterval(tickClock, 1000);
    let disposed = false;
    function cleanupCloud() {
        if (disposed) return;
        disposed = true;
        window.clearInterval(clockTimer);
        window.clearTimeout(timer);
        chartAnimation?.cancel();
        signalObserver?.disconnect();
        document.removeEventListener('istar:appearance', syncMotion);
        document.removeEventListener('keydown', focusSearchShortcut);
    }
    context.onCleanup?.(cleanupCloud);
    document.addEventListener('istar:appearance', syncMotion);
    document.addEventListener('keydown', focusSearchShortcut);
    renderRows();
    renderPeriod();
    return cleanupCloud;
}
