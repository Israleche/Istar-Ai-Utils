// Optional interface sound layer: off by default, no audio assets.
// A short WebAudio tick gives feedback on interaction without a media file.
let context = null;
let output = null;

function ensureContext() {
    const AudioContextClass = window.AudioContext || window.webkitAudioContext;
    if (!AudioContextClass) return null;
    if (!context) {
        context = new AudioContextClass();
        output = context.createGain();
        output.gain.value = .045;
        output.connect(context.destination);
    }
    if (context.state === 'suspended') {
        // Resume is best effort: browsers only allow it after a user gesture.
        context.resume().catch(() => {});
    }
    return context;
}

export function playTick(kind = 'tap') {
    const audio = ensureContext();
    if (!audio || audio.state !== 'running') return;
    const now = audio.currentTime;
    const oscillator = audio.createOscillator();
    const envelope = audio.createGain();
    const base = kind === 'open' ? 620 : 480;
    oscillator.type = 'sine';
    oscillator.frequency.setValueAtTime(base, now);
    oscillator.frequency.exponentialRampToValueAtTime(base * 1.5, now + .06);
    envelope.gain.setValueAtTime(.0001, now);
    envelope.gain.exponentialRampToValueAtTime(.6, now + .008);
    envelope.gain.exponentialRampToValueAtTime(.0001, now + .12);
    oscillator.connect(envelope);
    envelope.connect(output);
    oscillator.start(now);
    oscillator.stop(now + .13);
}
