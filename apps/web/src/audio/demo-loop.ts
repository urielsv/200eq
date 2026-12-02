/** A synthetic 8-second loop (kick, snare, hats, bass, pad) used until Demo Clips ship. */

const SECONDS = 8;
const BEAT = 0.5;

/** Deterministic noise so every listener hears the same loop. */
function noiseBuffer(ctx: BaseAudioContext, seconds: number): AudioBuffer {
  const buf = ctx.createBuffer(1, Math.floor(seconds * ctx.sampleRate), ctx.sampleRate);
  const data = buf.getChannelData(0);
  let x = 0x2545f491;
  for (let i = 0; i < data.length; i++) {
    x ^= x << 13;
    x ^= x >>> 17;
    x ^= x << 5;
    data[i] = ((x >>> 0) / 0xffffffff) * 2 - 1;
  }
  return buf;
}

export async function renderDemoLoop(sampleRate: number): Promise<AudioBuffer> {
  const off = new OfflineAudioContext(2, SECONDS * sampleRate, sampleRate);
  const noise = noiseBuffer(off, 1);
  const out = off.createGain();
  out.gain.value = 0.5;
  out.connect(off.destination);
  const pan = (v: number) => {
    const p = off.createStereoPanner();
    p.pan.value = v;
    p.connect(out);
    return p;
  };
  const center = pan(0);
  const left = pan(-0.45);
  const right = pan(0.4);

  const roots = [55, 55, 65.41, 49];
  for (let b = 0; b < SECONDS / BEAT; b++) {
    const t = b * BEAT;

    const kick = off.createOscillator();
    const kickGain = off.createGain();
    kick.frequency.setValueAtTime(130, t);
    kick.frequency.exponentialRampToValueAtTime(45, t + 0.12);
    kickGain.gain.setValueAtTime(0.9, t);
    kickGain.gain.exponentialRampToValueAtTime(0.001, t + 0.35);
    kick.connect(kickGain).connect(center);
    kick.start(t);
    kick.stop(t + 0.4);

    if (b % 2 === 1) {
      const snare = off.createBufferSource();
      const bp = off.createBiquadFilter();
      const g = off.createGain();
      snare.buffer = noise;
      bp.type = "bandpass";
      bp.frequency.value = 1900;
      bp.Q.value = 0.8;
      g.gain.setValueAtTime(0.6, t);
      g.gain.exponentialRampToValueAtTime(0.001, t + 0.2);
      snare.connect(bp).connect(g).connect(center);
      snare.start(t);
      snare.stop(t + 0.25);
    }

    for (const [i, h] of [0, BEAT / 2].entries()) {
      const hat = off.createBufferSource();
      const hp = off.createBiquadFilter();
      const g = off.createGain();
      hat.buffer = noise;
      hp.type = "highpass";
      hp.frequency.value = 7000;
      g.gain.setValueAtTime(0.25, t + h);
      g.gain.exponentialRampToValueAtTime(0.001, t + h + 0.06);
      hat.connect(hp).connect(g).connect(right);
      hat.start(t + h, ((b * 2 + i) % 7) * 0.07);
      hat.stop(t + h + 0.08);
    }

    const bass = off.createOscillator();
    const lp = off.createBiquadFilter();
    const bg = off.createGain();
    bass.type = "sawtooth";
    bass.frequency.value = roots[Math.floor(b / 4) % 4] ?? 55;
    lp.type = "lowpass";
    lp.frequency.value = 420;
    bg.gain.setValueAtTime(0.0001, t);
    bg.gain.linearRampToValueAtTime(0.35, t + 0.01);
    bg.gain.exponentialRampToValueAtTime(0.01, t + BEAT);
    bass.connect(lp).connect(bg).connect(center);
    bass.start(t);
    bass.stop(t + BEAT);
  }

  const chords = [
    [220, 261.6, 329.6],
    [220, 261.6, 329.6],
    [261.6, 329.6, 392],
    [196, 246.9, 293.7],
  ];
  chords.forEach((chord, i) => {
    const t = i * 2;
    for (const f of chord) {
      const o = off.createOscillator();
      const g = off.createGain();
      o.type = "triangle";
      o.frequency.value = f;
      g.gain.setValueAtTime(0.0001, t);
      g.gain.linearRampToValueAtTime(0.09, t + 0.3);
      g.gain.linearRampToValueAtTime(0.0001, t + 2);
      o.connect(g).connect(left);
      o.start(t);
      o.stop(t + 2);
    }
  });
  return off.startRendering();
}
