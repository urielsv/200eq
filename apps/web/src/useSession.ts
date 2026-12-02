import {
  type Answer,
  answerEntry,
  type Comparison,
  type ComparisonState,
  type Converged,
  canAnswer,
  EngineError,
  type HistoryEntry,
  newComparison,
  type Side,
  select as selectSide,
} from "@200eq/core";
import { useCallback, useEffect, useRef, useState } from "react";
import { renderDemoLoop } from "./audio/demo-loop";
import { AbPlayer } from "./audio/player";
import { engine } from "./engine";

export type Phase = "idle" | "starting" | "comparing" | "converged" | "error";

export interface Session {
  phase: Phase;
  pair: Comparison | null;
  result: Converged | null;
  listening: ComparisonState;
  history: HistoryEntry[];
  waiting: boolean;
  error: string | null;
  start(): Promise<void>;
  select(side: Side): void;
  toggle(): void;
  answer(answer: Answer): Promise<void>;
  retry(): Promise<void>;
}

function errorMessage(err: unknown): string {
  if (err instanceof EngineError) {
    if (err.status === 0) return "Can't reach the engine. Check your connection and retry.";
    if (err.versionMismatch) return "The engine was updated. Restart to continue.";
    return err.message;
  }
  if (err instanceof DOMException) return "Audio could not start in this browser. Retry.";
  return err instanceof Error ? err.message : String(err);
}

export function useSession(): Session {
  const player = useRef<AbPlayer | null>(null);
  const version = useRef<string | null>(null);
  const [phase, setPhase] = useState<Phase>("idle");
  const [pair, setPair] = useState<Comparison | null>(null);
  const [result, setResult] = useState<Converged | null>(null);
  const [listening, setListening] = useState<ComparisonState>(newComparison);
  const [history, setHistory] = useState<HistoryEntry[]>([]);
  const [waiting, setWaiting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => () => void player.current?.close(), []);

  const fail = useCallback((err: unknown) => {
    if (err instanceof EngineError && err.versionMismatch) version.current = null;
    setError(errorMessage(err));
    setPhase("error");
  }, []);

  const fetchNext = useCallback(
    async (h: HistoryEntry[]) => {
      setWaiting(true);
      try {
        if (version.current === null) version.current = (await engine.health()).engineVersion;
        const next = await engine.next(version.current, h);
        setHistory(h);
        setError(null);
        if (next.kind === "converged") {
          setResult(next);
          setPhase("converged");
          void player.current?.close();
          player.current = null;
          return;
        }
        player.current?.loadPair(next.a, next.b);
        setPair(next);
        setListening(newComparison());
        setPhase("comparing");
      } catch (err) {
        fail(err);
      } finally {
        setWaiting(false);
      }
    },
    [fail],
  );

  const starting = useRef(false);
  const start = useCallback(async () => {
    if (starting.current) return;
    starting.current = true;
    setPhase("starting");
    const old = player.current;
    player.current = null;
    void old?.close();
    try {
      // Create and unlock the AudioContext synchronously inside the tap (iOS Safari).
      const p = new AbPlayer();
      player.current = p;
      const unlocked = p.unlock();
      const loop = await renderDemoLoop(p.ctx.sampleRate);
      await unlocked;
      p.start(loop);
      await fetchNext([]);
    } catch (err) {
      void player.current?.close();
      player.current = null;
      fail(err);
    } finally {
      starting.current = false;
    }
  }, [fetchNext, fail]);

  const select = useCallback((side: Side) => {
    player.current?.select(side);
    setListening((s) => selectSide(s, side));
    navigator.vibrate?.(8);
  }, []);

  const toggle = useCallback(() => {
    select(listening.playing === "a" ? "b" : "a");
  }, [listening.playing, select]);

  const answer = useCallback(
    async (a: Answer) => {
      if (!pair || waiting || !canAnswer(listening)) return;
      await fetchNext([...history, answerEntry(pair, a)]);
    },
    [pair, waiting, listening, history, fetchNext],
  );

  const retry = useCallback(async () => {
    if (!player.current) return start();
    // After an engine update the old history belongs to another engine version: start over.
    const h = version.current === null ? [] : history;
    await fetchNext(h);
  }, [history, fetchNext, start]);

  return {
    phase,
    pair,
    result,
    listening,
    history,
    waiting,
    error,
    start,
    select,
    toggle,
    answer,
    retry,
  };
}
