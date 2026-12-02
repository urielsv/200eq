import { type Candidate, type ChannelChain, channelFilters, type Side } from "@200eq/core";

/** 10 ms linear crossfade between the two chains; playback never restarts. */
export const CROSSFADE_S = 0.01;
/** Fixed headroom until per-Profile preamp and loudness matching land (#26). */
const HEADROOM_DB = -8;

const dbToGain = (db: number) => 10 ** (db / 20);

interface ChannelNodes {
  filters: BiquadFilterNode[];
  gain: GainNode;
}

interface Chain {
  input: ChannelSplitterNode;
  channels: [ChannelNodes, ChannelNodes];
  fade: GainNode;
}

function buildChain(ctx: BaseAudioContext, output: AudioNode): Chain {
  const input = ctx.createChannelSplitter(2);
  const merger = ctx.createChannelMerger(2);
  const fade = ctx.createGain();
  const channel = (index: 0 | 1): ChannelNodes => {
    const filters = (["lowshelf", "peaking", "highshelf"] as const).map((type) => {
      const f = ctx.createBiquadFilter();
      f.type = type;
      return f;
    });
    const gain = ctx.createGain();
    let node: AudioNode = filters[0] as BiquadFilterNode;
    input.connect(node, index);
    for (const next of [...filters.slice(1), gain]) {
      node.connect(next);
      node = next;
    }
    gain.connect(merger, 0, index);
    return { filters, gain };
  };
  const channels: [ChannelNodes, ChannelNodes] = [channel(0), channel(1)];
  merger.connect(fade).connect(output);
  return { input, channels, fade };
}

function applyChannel(nodes: ChannelNodes, chain: ChannelChain): void {
  chain.filters.forEach((spec, i) => {
    const f = nodes.filters[i];
    if (!f) return;
    f.frequency.value = spec.frequency;
    f.gain.value = spec.gainDb;
    f.Q.value = spec.q;
  });
  nodes.gain.gain.value = dbToGain(chain.gainDb);
}

function applyCandidate(chain: Chain, c: Candidate): void {
  const { left, right } = channelFilters(c);
  applyChannel(chain.channels[0], left);
  applyChannel(chain.channels[1], right);
}

/** One looping source feeding two parallel EQ chains; A/B switches by crossfading them. */
export class AbPlayer {
  readonly ctx: AudioContext;
  private readonly chains: Record<Side, Chain>;
  private source: AudioBufferSourceNode | null = null;
  private active: Side = "a";

  constructor() {
    this.ctx = new AudioContext({ latencyHint: "interactive" });
    const head = this.ctx.createGain();
    head.gain.value = dbToGain(HEADROOM_DB);
    head.connect(this.ctx.destination);
    this.chains = { a: buildChain(this.ctx, head), b: buildChain(this.ctx, head) };
    this.chains.b.fade.gain.value = 0;
  }

  async start(buffer: AudioBuffer): Promise<void> {
    await this.ctx.resume();
    this.source?.stop();
    const src = this.ctx.createBufferSource();
    src.buffer = buffer;
    src.loop = true;
    src.connect(this.chains.a.input);
    src.connect(this.chains.b.input);
    src.start();
    this.source = src;
  }

  setPair(a: Candidate, b: Candidate): void {
    applyCandidate(this.chains.a, a);
    applyCandidate(this.chains.b, b);
  }

  select(side: Side): void {
    if (side === this.active) return;
    this.active = side;
    const t = this.ctx.currentTime;
    for (const key of ["a", "b"] as const) {
      const g = this.chains[key].fade.gain;
      g.cancelScheduledValues(t);
      g.setValueAtTime(g.value, t);
      g.linearRampToValueAtTime(key === side ? 1 : 0, t + CROSSFADE_S);
    }
  }

  get playing(): boolean {
    return this.source !== null;
  }

  async close(): Promise<void> {
    this.source?.stop();
    this.source = null;
    await this.ctx.close();
  }
}
