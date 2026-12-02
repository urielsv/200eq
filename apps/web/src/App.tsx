import { ComparisonScreen } from "./ComparisonScreen";
import { ResultScreen } from "./ResultScreen";
import { useSession } from "./useSession";

export function App() {
  const session = useSession();

  if (session.phase === "comparing") return <ComparisonScreen session={session} />;

  if (session.phase === "converged" && session.result) {
    return <ResultScreen result={session.result} />;
  }

  if (session.phase === "error") {
    return (
      <main className="screen center">
        <div className="card" role="alert">
          <h2>Something went wrong</h2>
          <p>{session.error}</p>
          <button type="button" className="cta" onClick={() => session.retry()}>
            Retry
          </button>
        </div>
      </main>
    );
  }

  return (
    <main className="screen center">
      <div className="card">
        <h1>200eq</h1>
        <p className="lede">
          Find the EQ you like by ear: compare two versions of the same music and pick the one you
          prefer.
        </p>
        <ul>
          <li>Use the headphones you want to tune.</li>
          <li>Set a comfortable volume, then leave it.</li>
        </ul>
        <button
          type="button"
          className="cta"
          disabled={session.phase === "starting"}
          onClick={() => session.start()}
        >
          {session.phase === "starting" ? "Starting…" : "Start"}
        </button>
      </div>
    </main>
  );
}
