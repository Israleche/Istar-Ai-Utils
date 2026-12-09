(() => {
    'use strict';

    const root = document.documentElement;
    const storageKey = 'istar-identity-preferences';
    const motionQuery = window.matchMedia('(prefers-reduced-motion: reduce)');
    const transparencyQuery = window.matchMedia('(prefers-reduced-transparency: reduce)');

    function readPreferences() {
        try {
            const value = JSON.parse(window.localStorage.getItem(storageKey) || '{}');
            return value && typeof value === 'object' ? value : {};
        } catch {
            return {};
        }
    }

    const saved = readPreferences();
    const preferences = {
        theme: ['dark', 'light'].includes(saved.theme) ? saved.theme : 'dark',
        motion: ['full', 'reduced'].includes(saved.motion) ? saved.motion : 'full',
        background: ['ambient', 'simple'].includes(saved.background) ? saved.background : 'ambient',
        glass: ['clear', 'solid'].includes(saved.glass) ? saved.glass : 'clear'
    };

    function persistPreferences() {
        try {
            window.localStorage.setItem(storageKey, JSON.stringify(preferences));
        } catch {
            // Preferences remain usable for the current page when storage is blocked.
        }
    }

    function updateControl(id, pressed, label, disabled = false) {
        const control = document.getElementById(id);
        if (!control) return;
        control.setAttribute('aria-pressed', String(pressed));
        control.disabled = disabled;
        const text = control.querySelector('.setting-state');
        if (text) text.textContent = label;
    }

    function render() {
        const systemReduced = motionQuery.matches;
        const reduced = systemReduced || preferences.motion === 'reduced';
        const solid = transparencyQuery.matches || preferences.glass === 'solid';
        root.dataset.theme = preferences.theme;
        root.dataset.motion = reduced ? 'reduced' : 'full';
        root.dataset.background = preferences.background;
        root.dataset.glass = solid ? 'solid' : 'clear';
        updateControl('theme-toggle', preferences.theme === 'light', '');
        updateControl('motion-toggle', reduced,
            systemReduced ? 'Sistema' : '',
            systemReduced);
        updateControl('background-toggle', preferences.background === 'simple', '');
        updateControl('glass-toggle', solid, transparencyQuery.matches ? 'Sistema' : '', transparencyQuery.matches);
    }

    function bindToggle(id, key, first, second) {
        const control = document.getElementById(id);
        if (!control) return;
        control.addEventListener('click', () => {
            preferences[key] = preferences[key] === first ? second : first;
            persistPreferences();
            render();
        });
    }

    function init() {
        bindToggle('theme-toggle', 'theme', 'dark', 'light');
        bindToggle('motion-toggle', 'motion', 'full', 'reduced');
        bindToggle('background-toggle', 'background', 'ambient', 'simple');
        bindToggle('glass-toggle', 'glass', 'clear', 'solid');
        const appearance = document.getElementById('appearance');
        document.getElementById('settings-open').addEventListener('click', () => appearance.showModal());
        render();
        setupScene();
        setupSectionReveals();
        setupWorkspace();
        setupChat();
        setupActivity();
    }

    function setupSectionReveals() {
        if (!('IntersectionObserver' in window)) return;
        const observer = new IntersectionObserver((entries) => {
            for (const entry of entries) {
                if (!entry.isIntersecting) continue;
                if (root.dataset.motion === 'full') entry.target.setAttribute('data-revealed', '');
                observer.unobserve(entry.target);
            }
        }, { threshold: .35 });
        for (const heading of document.querySelectorAll('.section-heading')) observer.observe(heading);
    }

    function setupScene() {
        const hero = document.querySelector('.hero');
        const visual = hero.querySelector('.hero-visual');
        const scene = visual.querySelector('.scene');
        const toggle = document.getElementById('scene-toggle');
        let frame = 0;
        let tiltX = 0;
        let tiltY = 0;

        toggle.addEventListener('click', () => {
            const visible = hero.toggleAttribute('data-constellation');
            toggle.setAttribute('aria-pressed', String(visible));
        });
        visual.addEventListener('pointermove', (event) => {
            if (event.pointerType === 'touch' || root.dataset.motion === 'reduced') return;
            const bounds = visual.getBoundingClientRect();
            tiltX = -((event.clientY - bounds.top) / bounds.height - .5) * 11;
            tiltY = ((event.clientX - bounds.left) / bounds.width - .5) * 13;
            if (!frame) {
                frame = requestAnimationFrame(() => {
                    scene.style.setProperty('--tilt-x', `${tiltX}deg`);
                    scene.style.setProperty('--tilt-y', `${tiltY}deg`);
                    frame = 0;
                });
            }
        });
        visual.addEventListener('pointerleave', () => {
            cancelAnimationFrame(frame);
            frame = 0;
            scene.style.removeProperty('--tilt-x');
            scene.style.removeProperty('--tilt-y');
        });
        if ('IntersectionObserver' in window) {
            new IntersectionObserver(([entry]) => {
                hero.toggleAttribute('data-animating', entry.isIntersecting);
            }).observe(visual);
        }
    }

    function setupWorkspace() {
        const tabs = [...document.querySelectorAll('.workspace-tab')];
        const tabBar = tabs[0].parentElement;
        let active = tabs[0];
        function positionIndicator() {
            tabBar.style.setProperty('--selection-x', `${active.offsetLeft}px`);
            tabBar.style.setProperty('--selection-width', `${active.offsetWidth}px`);
        }

        positionIndicator();
        new ResizeObserver(positionIndicator).observe(tabBar);
        for (const tab of tabs) {
            tab.addEventListener('click', () => {
                if (tab === active) return;
                active = tab;
                positionIndicator();
                for (const item of tabs) {
                    const selected = tab === item;
                    const panel = document.getElementById(item.getAttribute('aria-controls'));
                    item.setAttribute('aria-pressed', String(selected));
                    panel.hidden = !selected;
                    panel.toggleAttribute('data-opening', selected);
                }
            });
        }
    }

    function setupChat() {
        const form = document.getElementById('chat-form');
        const input = document.getElementById('message');
        const empty = document.getElementById('chat-empty');
        const log = document.getElementById('chat-log');
        const reset = document.getElementById('reset-chat');
        const responses = new Map([
            ['Quiero organizar un proyecto.', 'Define qué quieres entregar, elige tres tareas y ponle fecha a la primera.'],
            ['Quiero explorar una idea.', 'Escribe para quién es la idea, qué problema resuelve y cómo podrías probarla hoy.']
        ]);

        function appendMessage(author, content, variant) {
            const message = document.createElement('article');
            message.className = `message ${variant}`;
            const name = document.createElement('strong');
            if (variant === 'assistant') {
                const namespace = 'http://www.w3.org/2000/svg';
                const icon = document.createElementNS(namespace, 'svg');
                const use = document.createElementNS(namespace, 'use');
                icon.setAttribute('class', 'icon');
                icon.setAttribute('aria-hidden', 'true');
                use.setAttribute('href', '#icon-star');
                icon.append(use);
                name.append(icon);
            }
            name.append(author);
            const text = document.createElement('p');
            text.textContent = content;
            message.append(name, text);
            log.append(message);
        }

        form.addEventListener('submit', (event) => {
            event.preventDefault();
            const message = input.value.trim();
            if (!message) {
                input.setCustomValidity('Escribe un mensaje para continuar.');
                input.reportValidity();
                return;
            }
            empty.hidden = true;
            appendMessage('Tú', message, 'user');
            appendMessage('Istar · respuesta de ejemplo',
                responses.get(message) ?? 'Para empezar, escribe el resultado que te gustaría conseguir y una acción pequeña para acercarte a él.',
                'assistant');
            input.value = '';
            input.focus();
            log.scrollTop = log.scrollHeight;
            reset.disabled = false;
        });
        input.addEventListener('input', () => input.setCustomValidity(''));
        for (const suggestion of document.querySelectorAll('[data-example]')) {
            suggestion.addEventListener('click', () => {
                input.setCustomValidity('');
                input.value = suggestion.dataset.example;
                form.requestSubmit();
            });
        }
        reset.addEventListener('click', () => {
            log.replaceChildren();
            empty.hidden = false;
            input.value = '';
            input.setCustomValidity('');
            input.focus();
            reset.disabled = true;
        });
    }

    function setupActivity() {
        const controls = [...document.querySelectorAll('[data-period]')];
        const area = document.getElementById('chart-area');
        const line = document.getElementById('chart-line');
        const chart = line.closest('svg');
        const range = document.getElementById('chart-point');
        const output = document.getElementById('chart-point-value');
        const marker = document.getElementById('chart-marker');
        const markerLine = marker.querySelector('line');
        const markerPoint = marker.querySelector('circle');
        const samples = {
            7: [2, 4, 3, 5, 3, 4, 3],
            30: [6, 11, 8, 10, 9, 14, 11, 13, 10, 16]
        };
        // Both series can be sampled at 18 equal intervals without shifting their original points.
        const intervals = 18;
        let period = '7';
        let plotted = [];
        let animation = 0;

        function draw(points) {
            plotted = points;
            const path = `M${points.map((y, index) => `${(index * 600 / intervals).toFixed(1)} ${y.toFixed(1)}`).join('L')}`;
            line.setAttribute('d', path);
            area.setAttribute('d', `${path}V140H0Z`);
            updateMarker();
        }

        function updateMarker() {
            const values = samples[period];
            const index = Number(range.value);
            const fraction = index / (values.length - 1);
            const x = Math.max(4, Math.min(596, 600 * fraction));
            const y = plotted[Math.round(fraction * intervals)];
            markerLine.setAttribute('x1', x);
            markerLine.setAttribute('x2', x);
            markerPoint.setAttribute('cx', x);
            markerPoint.setAttribute('cy', y);
            const detail = period === '7' ? `Día ${index + 1}` : `Días ${index * 3 + 1}–${index * 3 + 3}`;
            const count = values[index];
            const description = `${detail} · ${count} eventos`;
            if (output.value !== description) {
                output.value = description;
                range.setAttribute('aria-valuetext', `${detail}, ${count} eventos`);
                range.style.setProperty('--progress', `${fraction * 100}%`);
            }
        }

        function transitionTo(target, animate) {
            cancelAnimationFrame(animation);
            if (!animate || root.dataset.motion === 'reduced') {
                draw(target);
                return;
            }
            const start = performance.now();
            const from = plotted.slice();
            const duration = 440;
            function step(now) {
                if (now >= start + duration || root.dataset.motion === 'reduced') {
                    draw(target);
                    return;
                }
                const progress = Math.max(0, (now - start) / duration);
                const eased = 1 - (1 - progress) ** 3;
                draw(from.map((value, index) => value + (target[index] - value) * eased));
                animation = requestAnimationFrame(step);
            }
            animation = requestAnimationFrame(step);
        }

        function renderPeriod(control, animate) {
            period = control.dataset.period;
            const values = samples[period];
            const scale = Math.max(...values);
            const points = Array.from({ length: intervals + 1 }, (_, index) => {
                const position = index * (values.length - 1) / intervals;
                const left = Math.floor(position);
                const value = values[left] + (values[Math.ceil(position)] - values[left]) * (position - left);
                return 140 - value * 112 / scale;
            });
            range.max = String(values.length - 1);
            range.value = range.max;
            document.getElementById('activity-total').textContent = values.reduce((sum, value) => sum + value, 0);
            document.getElementById('chart-description').textContent = `Actividad de ejemplo durante los últimos ${period} días`;
            document.getElementById('chart-start').textContent = `Hace ${period} días`;
            document.getElementById('chart-unit').textContent = period === '7' ? 'Eventos por día' : 'Eventos por cada 3 días';
            for (const item of controls) item.setAttribute('aria-pressed', String(item === control));
            transitionTo(points, animate);
            updateMarker();
        }

        renderPeriod(controls[0], false);
        range.addEventListener('input', updateMarker);
        chart.addEventListener('click', (event) => {
            const bounds = chart.getBoundingClientRect();
            range.value = String(Math.round((event.clientX - bounds.left) / bounds.width * Number(range.max)));
            updateMarker();
        });
        for (const control of controls) {
            control.addEventListener('click', () => {
                if (control.dataset.period !== period) renderPeriod(control, true);
            });
        }
    }

    motionQuery.addEventListener('change', render);
    transparencyQuery.addEventListener('change', render);
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init, { once: true });
    else init();
})();
