import type { Candidate, Converged, ProfileInsights } from "@200eq/core";

type Key = keyof Candidate & keyof ProfileInsights;

const ROWS: { key: Key; label: string; format: (v: number) => string }[] = [
  { key: "bassDb", label: "Bass", format: (v) => signedDb(v) },
  { key: "presenceDb", label: "Vocal presence", format: (v) => signedDb(v) },
  { key: "presenceHz", label: "Presence centre", format: (v) => `${(v / 1000).toFixed(2)} kHz` },
  { key: "trebleDb", label: "Treble", format: (v) => signedDb(v) },
  { key: "balanceDb", label: "Balance (right − left)", format: (v) => signedDb(v) },
];

function signedDb(v: number): string {
  return `${v > 0 ? "+" : v < 0 ? "−" : ""}${Math.abs(v).toFixed(1)} dB`;
}

function confidenceLabel(p: number): string {
  if (p >= 0.8) return "high";
  if (p >= 0.65) return "medium";
  return "low";
}

/** Minimal result screen; the full Session Report arrives with Verification (#29). */
export function ResultScreen({ result }: { result: Converged }) {
  const settled = result.stopReason === "converged";
  return (
    <main className="screen center">
      <div className="card" role="status" data-testid="result">
        <h2>
          {settled
            ? "Your tuning has settled"
            : `That's the maximum of ${result.comparisons} Comparisons`}
        </h2>
        <p className="muted">
          {result.comparisons} Comparisons
          {result.consistency != null &&
            ` · repeated pairs answered consistently ${Math.round(result.consistency * 100)}%`}
        </p>
        <table className="result-table">
          <thead>
            <tr>
              <th scope="col">Your Personal Layer</th>
              <th scope="col">Value</th>
              <th scope="col">Confidence</th>
            </tr>
          </thead>
          <tbody>
            {ROWS.map(({ key, label, format }) => {
              const insight = result.insights?.[key];
              return (
                <tr key={key}>
                  <th scope="row">{label}</th>
                  <td>{format(result.profile[key])}</td>
                  <td>{insight ? confidenceLabel(insight.confidence) : "–"}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </main>
  );
}
