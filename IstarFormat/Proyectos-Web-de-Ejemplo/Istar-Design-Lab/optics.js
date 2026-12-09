const vertex = 'attribute vec2 v; void main() { gl_Position = vec4(v, 0., 1.); }';
const fragment = `
precision highp float;
uniform vec2 resolution;
uniform vec2 center;
uniform float strength;

vec3 scene(vec2 p) {
    vec2 grid = abs(sin(p * vec2(43., 39.)));
    float mesh = 1. - smoothstep(.02, .075, min(grid.x, grid.y));
    float folds = .5 + .5 * sin(13. * p.x - 8. * p.y + sin(p.y * 8.));
    float light = exp(-3. * dot(p + vec2(.35, .15), p + vec2(.35, .15)));
    return mix(vec3(.026,.07,.08), vec3(.15,.37,.30), light*.55 + folds*.28)
        + mesh * vec3(.09,.17,.13);
}

void main() {
    vec2 p = (2. * gl_FragCoord.xy - resolution) / resolution.y;
    vec2 delta = (p - center) / vec2(.74, .59);
    float d = length(delta);
    vec3 color = scene(p);
    if (d < 1.) {
        float depth = sqrt(max(0., 1. - dot(delta, delta)));
        vec3 normal = normalize(vec3(delta / vec2(.74,.59), depth));
        vec3 ray = refract(vec3(0.,0.,-1.), normal, 1. / (1. + .54 * strength));
        vec2 bend = ray.xy * .47 * depth;
        vec3 base = scene(p + bend);
        base.r = scene(p + bend * (1. + .07*strength)).r;
        base.b = scene(p + bend * (1. - .07*strength)).b;
        float rim = pow(1. - max(0., normal.z), 2.5);
        float shine = pow(max(0., dot(normal, normalize(vec3(-.3,.52,1.)))), 27.);
        vec3 lens = base + rim*vec3(.22,.44,.33) + shine*vec3(.25,.33,.28);
        color = mix(color, lens, 1. - smoothstep(.985, 1., d));
    }
    gl_FragColor = vec4(color, 1.);
}`;

function compile(gl, type, source) {
    const shader = gl.createShader(type);
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    if (gl.getShaderParameter(shader, gl.COMPILE_STATUS)) return shader;
    const reason = gl.getShaderInfoLog(shader);
    gl.deleteShader(shader);
    throw new Error(reason);
}

export function createOptics(canvas, motionAllowed, onUnavailable, onPointerPosition) {
    const gl = canvas.getContext('webgl', { alpha: false, antialias: false, powerPreference: 'low-power' });
    if (!gl) return null;
    const program = gl.createProgram();
    const shaders = [];
    let buffer;
    try {
        shaders.push(compile(gl, gl.VERTEX_SHADER, vertex));
        shaders.push(compile(gl, gl.FRAGMENT_SHADER, fragment));
        shaders.forEach(shader => gl.attachShader(program, shader));
        gl.linkProgram(program);
        if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(program));
        buffer = gl.createBuffer();
        gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
        gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
        const position = gl.getAttribLocation(program, 'v');
        gl.vertexAttribPointer(position, 2, gl.FLOAT, false, 0, 0);
        gl.enableVertexAttribArray(position);
        gl.useProgram(program);
    } catch {
        gl.deleteProgram(program);
        if (buffer) gl.deleteBuffer(buffer);
        return null;
    } finally {
        shaders.forEach(shader => gl.deleteShader(shader));
    }
    const resolution = gl.getUniformLocation(program, 'resolution');
    const center = gl.getUniformLocation(program, 'center');
    const intensity = gl.getUniformLocation(program, 'strength');
    const current = { x: 0, y: 0 };
    const target = { ...current };
    const position = { x: 0, y: 0 };
    let strength = .6;
    let frame = 0;
    let last = 0;
    let disposed = false;

    // Perf: CSS size is cached from the ResizeObserver below; layout size does
    // not change on scroll, so paint()/projectPosition() avoid a rect read per
    // frame/event. The bounding rect is only read when projecting a pointer
    // position (viewport offsets do change on scroll), once per frame.
    let viewWidth = 0;
    let viewHeight = 0;

    function readSize() {
        if (viewWidth && viewHeight) return { width: viewWidth, height: viewHeight };
        const area = canvas.getBoundingClientRect();
        return area.width && area.height ? area : null;
    }

    function paint() {
        const area = readSize();
        if (!area || gl.isContextLost()) return;
        const ratio = Math.min(devicePixelRatio, 1.35, 900 / area.width);
        const width = Math.round(area.width * ratio);
        const height = Math.round(area.height * ratio);
        if (canvas.width !== width) canvas.width = width;
        if (canvas.height !== height) canvas.height = height;
        gl.viewport(0, 0, width, height);
        gl.uniform2f(resolution, width, height);
        gl.uniform2f(center, current.x, current.y);
        gl.uniform1f(intensity, strength);
        gl.drawArrays(gl.TRIANGLES, 0, 3);
    }

    function tick(now) {
        frame = 0;
        if (disposed || document.hidden) return;
        const delta = Math.min(40, now - last);
        last = now;
        if (!motionAllowed() || Math.hypot(current.x - target.x, current.y - target.y) < .006) {
            Object.assign(current, target);
        } else {
            const amount = 1 - Math.exp(-delta / 76);
            current.x += (target.x - current.x) * amount;
            current.y += (target.y - current.y) * amount;
            frame = requestAnimationFrame(tick);
        }
        paint();
    }

    function queue() {
        if (!frame && !disposed && !document.hidden) {
            last = performance.now();
            frame = requestAnimationFrame(tick);
        }
    }

    function projectPosition(size) {
        const area = size || readSize();
        if (!area) return;
        target.x = position.x * .77 * area.width / area.height;
        target.y = position.y * .6;
    }

    // Perf: coalesce pointermove to one projection per frame. Element-relative
    // offsets are captured at event time, so a scroll/layout shift between the
    // event and the rAF cannot displace the lens; the cached CSS size avoids a
    // rect read entirely once the ResizeObserver has fired. Previously each
    // event read the rect twice (here and in projectPosition) plus once more
    // in paint(); a 60-event burst cost 120+ rect reads.
    let pointerFrame = 0;
    let pendingPointer = null;

    function applyPointer() {
        pointerFrame = 0;
        const pending = pendingPointer;
        pendingPointer = null;
        if (!pending || disposed || !motionAllowed()) return;
        let width = viewWidth;
        let height = viewHeight;
        let offsetX = pending.offsetX;
        let offsetY = pending.offsetY;
        if (!width || !height || offsetX === undefined) {
            const rect = canvas.getBoundingClientRect();
            if (!rect.width || !rect.height) return;
            width = rect.width;
            height = rect.height;
            if (offsetX === undefined) {
                offsetX = pending.clientX - rect.left;
                offsetY = pending.clientY - rect.top;
            }
        }
        const x = Math.round(100 * Math.max(-1, Math.min(1, (offsetX - width / 2) * 1.3 / (.77 * width))));
        const y = Math.round(100 * Math.max(-1, Math.min(1, (height / 2 - offsetY) / (.6 * height))));
        position.x = x / 100;
        position.y = y / 100;
        projectPosition({ width, height });
        onPointerPosition?.(x, y);
        queue();
    }

    function move(event) {
        if (!motionAllowed() || event.pointerType === 'touch') return;
        pendingPointer = typeof event.offsetX === 'number' && typeof event.offsetY === 'number'
            ? { offsetX: event.offsetX, offsetY: event.offsetY }
            : { clientX: event.clientX, clientY: event.clientY };
        if (!pointerFrame) pointerFrame = requestAnimationFrame(applyPointer);
    }

    const resize = new ResizeObserver((entries) => {
        const size = entries[0]?.contentRect;
        if (size?.width && size?.height) { viewWidth = size.width; viewHeight = size.height; }
        projectPosition();
        queue();
    });
    resize.observe(canvas);
    canvas.addEventListener('pointermove', move);
    canvas.addEventListener('webglcontextlost', onUnavailable, { once: true });
    document.addEventListener('visibilitychange', queue);
    document.addEventListener('istar:appearance', queue);
    queue();

    return {
        setStrength(value) { strength = value; queue(); },
        setPosition(x, y) {
            position.x = x;
            position.y = y;
            projectPosition();
            queue();
        },
        dispose() {
            if (disposed) return;
            disposed = true;
            cancelAnimationFrame(frame);
            cancelAnimationFrame(pointerFrame);
            resize.disconnect();
            canvas.removeEventListener('pointermove', move);
            canvas.removeEventListener('webglcontextlost', onUnavailable);
            document.removeEventListener('visibilitychange', queue);
            document.removeEventListener('istar:appearance', queue);
            gl.deleteBuffer(buffer);
            gl.deleteProgram(program);
        }
    };
}
