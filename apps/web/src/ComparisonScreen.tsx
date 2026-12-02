import { COMPARISON_CAP, canAnswer, type Side } from "@200eq/core";
import { useEffect } from "react";
import type { Session } from "./useSession";

const RING_R = 47;
const RING_C = 2 * Math.PI * RING_R;

const LABEL: Record<Side, string> = { a: "A", b: "B" };

function isTyping(target: EventTarget | null): boolean {
  return (
    target instanceof HTMLElement &&
    (target.isContentEditable || ["INPUT", "TEXTAREA", "SELECT"].includes(target.tagName))
  );
}

/** Space and Enter on a focused button activate that button natively; don't also run a shortcut. */
function activatesFocusedButton(e: KeyboardEvent): boolean {
  return e.target instanceof HTMLButtonElement && (e.key === " " || e.key === "Enter");
}

export function ComparisonScreen({ session }: { session: Session }) {
  const { listening, history, waiting, select, toggle, answer } = session;
  const unlocked = canAnswer(listening) && !waiting;
  const other: Side = listening.playing === "a" ? "b" : "a";
  const progress = Math.min(history.length / COMPARISON_CAP, 1);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (isTyping(e.target) || activatesFocusedButton(e) || e.metaKey || e.ctrlKey || e.altKey)
        return;
      const key = e.key.toLowerCase();
      if (key === " ") {
        e.preventDefault();
        toggle();
      } else if (key === "a" || key === "b") select(key);
      else if (key === "1") void answer("a");
      else if (key === "2") void answer("inaudible");
      else if (key === "3") void answer("b");
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [toggle, select, answer]);

  return (
    <main className="screen comparing">
      <header className="top">
        <span className="brand">200eq</span>
        <span className="muted" data-testid="comparison-number">
          Comparison {history.length + 1}
        </span>
      </header>

      <section className="stage">
        <div className="pad">
          <svg viewBox="0 0 100 100" aria-hidden="true">
            <circle className="ring-track" cx="50" cy="50" r={RING_R} />
            <circle
              className="ring-fill"
              cx="50"
              cy="50"
              r={RING_R}
              strokeDasharray={RING_C}
              strokeDashoffset={RING_C * (1 - progress)}
            />
          </svg>
          <button
            type="button"
            className={`pad-button ${listening.playing}`}
            onClick={toggle}
            aria-label={`Playing ${LABEL[listening.playing]}. Switch to ${LABEL[other]}.`}
            data-testid="pad"
          >
            <b>{LABEL[listening.playing]}</b>
            <span>tap to switch</span>
          </button>
        </div>
        <div className="heard" aria-live="polite">
          {(["a", "b"] as const).map((side) => (
            <span
              key={side}
              className={`chip ${listening.heard[side] ? "yes" : ""}`}
              data-testid={`heard-${side}`}
            >
              {listening.heard[side] ? "✓ " : ""}Heard {LABEL[side]}
            </span>
          ))}
        </div>
      </section>

      <section className="answers" aria-label="Which do you prefer?">
        <p className="ask">
          {unlocked || waiting ? "Which do you prefer?" : "Listen to both first"}
        </p>
        <div className="answer-row">
          <button
            type="button"
            className="answer a"
            disabled={!unlocked}
            onClick={() => answer("a")}
          >
            A
          </button>
          <button
            type="button"
            className="answer b"
            disabled={!unlocked}
            onClick={() => answer("b")}
          >
            B
          </button>
        </div>
        <button
          type="button"
          className="answer none"
          disabled={!unlocked}
          onClick={() => answer("inaudible")}
        >
          Can't hear a difference
        </button>
      </section>
    </main>
  );
}
