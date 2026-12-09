import { createServer } from 'node:http';
import { createReadStream } from 'node:fs';
import { stat } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';

const port = Number(process.env.ISTAR_LAB_PORT || 4175);
const files = new Map([
    ['index.html', 'text/html; charset=utf-8'],
    ['app.js', 'text/javascript; charset=utf-8'],
    ['sound.js', 'text/javascript; charset=utf-8'],
    ['creative.js', 'text/javascript; charset=utf-8'],
    ['optics.js', 'text/javascript; charset=utf-8'],
    ['products.js', 'text/javascript; charset=utf-8'],
    ['labs.js', 'text/javascript; charset=utf-8'],
    ['gsap.min.js', 'text/javascript; charset=utf-8'],
    ['ScrollTrigger.min.js', 'text/javascript; charset=utf-8'],
    ['tokens.css', 'text/css; charset=utf-8'],
    ['shell.css', 'text/css; charset=utf-8'],
    ['products.css', 'text/css; charset=utf-8'],
    ['labs.css', 'text/css; charset=utf-8'],
    ['fonts/manrope.ttf', 'font/ttf'],
    ['fonts/instrument-serif.ttf', 'font/ttf'],
    ['fonts/instrument-serif-italic.ttf', 'font/ttf'],
    ['fonts/plex-mono.ttf', 'font/ttf'],
    ['fonts/plex-mono-medium.ttf', 'font/ttf'],
    ['fonts/manrope-latin.woff2', 'font/woff2'],
    ['fonts/instrument-latin.woff2', 'font/woff2'],
    ['fonts/instrument-italic-latin.woff2', 'font/woff2'],
    ['fonts/plex-mono-latin.woff2', 'font/woff2'],
    ['fonts/plex-mono-medium-latin.woff2', 'font/woff2']
]);

createServer(async (request, response) => {
    const pathname = request.url.split('?')[0];
    const name = pathname === '/' ? 'index.html' : pathname.slice(1);
    if (!files.has(name) || !['GET', 'HEAD'].includes(request.method)) {
        response.writeHead(404).end();
        return;
    }
    const path = name === 'gsap.min.js' || name === 'ScrollTrigger.min.js'
        ? `node_modules/gsap/dist/${name}` : name;
    const file = fileURLToPath(new URL(path, import.meta.url));
    try {
        const details = await stat(file);
        response.writeHead(200, {
            'Content-Type': files.get(name),
            'Content-Length': details.size,
            'Cache-Control': 'no-store'
        });
        if (request.method === 'HEAD') response.end();
        else createReadStream(file).on('error', () => response.destroy()).pipe(response);
    } catch {
        response.writeHead(404).end();
    }
}).listen(port, '127.0.0.1', () => console.log(`Istar Design Lab: http://127.0.0.1:${port}/`));
