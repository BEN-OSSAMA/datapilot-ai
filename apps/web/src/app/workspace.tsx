"use client";
import { useEffect, useState } from "react";
import { Button, ThemeProvider } from "@ui5/webcomponents-react";
import {
  Database,
  ChartNoAxesCombined,
  FileCheck2,
  Activity,
  MessageCircle,
  Table2,
} from "lucide-react";
import {
  api,
  type Source,
  type Evidence,
  type Forecast,
  type Answer,
} from "./api";
import { Projection, Overview, Grid } from "./views";

const tabs = [
  "Overview",
  "Data explorer",
  "Forecast",
  "AI analyst",
  "Decision center",
];
const icons = [
  Activity,
  Table2,
  ChartNoAxesCombined,
  MessageCircle,
  FileCheck2,
];
export default function Workspace() {
  const [items, setItems] = useState<Source[]>([]);
  const [sources, setSources] = useState<string[]>([]);
  const [data, setData] = useState<Evidence>();
  const [tab, setTab] = useState(0);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [forecast, setForecast] = useState<Forecast>();
  const [answer, setAnswer] = useState<Answer & { question: string }>();
  const [saved, setSaved] = useState("");
  const [note, setNote] = useState("");
  useEffect(() => {
    let active = true;
    Promise.all([api<Source[]>("datasets"), api<string[]>("sources")])
      .then(([list, pg]) => {
        if (active) {
          setItems((current) => [
            ...current,
            ...list.filter((item) => !current.some((c) => c.id === item.id)),
          ]);
          setSources(pg);
        }
      })
      .catch(() => {
        if (active)
          setError(
            "Cannot load sources. Check the API connection and sign-in.",
          );
      });
    return () => {
      active = false;
    };
  }, []);
  async function run(action: () => Promise<void>) {
    setBusy(true);
    setError("");
    try {
      await action();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Request failed");
    } finally {
      setBusy(false);
    }
  }
  function open(path: string, body?: FormData | object) {
    run(async () => {
      const d = await api<Evidence>(path, body);
      setItems((old) => [d, ...old.filter((i) => i.id !== d.id)]);
      setData(d);
      setForecast(undefined);
      setAnswer(undefined);
      setNote("");
      setSaved("");
      setTab(0);
    });
  }
  function upload(file: File) {
    const form = new FormData();
    form.append("file", file);
    open("datasets", form);
  }
  const base = "datasets/" + data?.id;
  function download() {
    if (!data) return;
    const { preview, ...evidence } = data;
    void preview;
    const link = document.createElement("a");
    link.href = URL.createObjectURL(
      new Blob(
        [
          JSON.stringify(
            {
              generated: new Date(),
              decision: note,
              evidence,
              forecast,
              unverifiedAnalyst: answer,
            },
            null,
            2,
          ),
        ],
        { type: "application/json" },
      ),
    );
    link.download = "decision-" + data.id + ".json";
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 1000);
  }
  return (
    <ThemeProvider>
      <header>
        <ChartNoAxesCombined /> DataPilot AI <span>Business analytics</span>
      </header>
      <main>
        <div className="bar">
          <h1>{data?.name ?? "Analytics workspace"}</h1>
          <select
            aria-label="Saved snapshots"
            disabled={busy}
            value={data?.id ?? ""}
            onChange={(e) => open("datasets/" + e.target.value)}
          >
            <option disabled value="">
              Saved snapshots ({items.length})
            </option>
            {items.map((i) => (
              <option key={i.id} value={i.id}>
                {i.name} · {new Date(i.created).toLocaleString()}
              </option>
            ))}
          </select>
          {sources.map((s) => (
            <Button
              disabled={busy}
              key={s}
              onClick={() => open("sources/" + encodeURIComponent(s), {})}
            >
              Import {s}
            </Button>
          ))}
          <label className="upload">
            Import file
            <input
              disabled={busy}
              type="file"
              accept=".csv,.xlsx"
              onChange={(e) => {
                const f = e.target.files?.[0];
                if (f) upload(f);
                e.target.value = "";
              }}
            />
          </label>
        </div>
        {error && <p role="alert">{error}</p>}
        {busy && <p role="status">Processing…</p>}
        {!data ? (
          <section className="empty">
            <Database size={48} />
            <h2>Start with a dataset</h2>
            <p>
              Import a UTF-8 CSV or the first sheet of an XLSX workbook.
              <br />
              Up to 4 MB, 10,000 rows and 50 columns. Use unique headers and
              values without formulas.
            </p>
            <Button
              disabled={busy}
              onClick={() =>
                run(async () => {
                  const res = await fetch("/sample.csv");
                  if (!res.ok) throw Error("Sample unavailable");
                  const form = new FormData();
                  form.append("file", await res.blob(), "Sample orders.csv");
                  const d = await api<Evidence>("datasets", form);
                  setData(d);
                  setItems((old) => [d, ...old]);
                })
              }
            >
              Explore synthetic orders
            </Button>
          </section>
        ) : (
          <>
            <nav>
              {tabs.map((t, i) => {
                const Icon = icons[i];
                return (
                  <button
                    key={t}
                    aria-pressed={i === tab}
                    disabled={busy}
                    onClick={() => {
                      setTab(i);
                      setError("");
                    }}
                  >
                    <Icon size={17} />
                    {t}
                  </button>
                );
              })}
            </nav>
            {tab === 0 && <Overview data={data} />}
            {tab === 1 && (
              <>
                <section>
                  <h2>Column profile</h2>
                  <Grid
                    titles={["Field", "Detected type", "Missing", "Distinct"]}
                    rows={data.columns.map((c) => [
                      c.name,
                      c.kind,
                      c.missing,
                      c.distinct,
                    ])}
                  />
                </section>
                <section>
                  <h2>First 25 records</h2>
                  <Grid
                    titles={data.columns.map((c) => c.name)}
                    rows={data.preview}
                  />
                </section>
              </>
            )}
            {tab === 2 && (
              <Projection
                data={data}
                result={forecast}
                busy={busy}
                submit={(spec) =>
                  run(async () => {
                    setSaved("");
                    setForecast(undefined);
                    setForecast(await api<Forecast>(base + "/forecast", spec));
                  })
                }
              />
            )}
            {tab === 3 && (
              <section>
                <h2>Ask SAP Generative AI Hub</h2>
                <p>
                  Only the question category and approved calculations go to SAP AI Core.
                  Ask about totals or averages. Run a backtest first for trends,
                  anomalies or forecast ranges. Suggestions require review.
                </p>
                <form
                  onSubmit={(e) => {
                    e.preventDefault();
                    const question = String(
                      new FormData(e.currentTarget).get("question"),
                    );
                    run(async () => {
                      setAnswer(undefined);
                      setAnswer({
                        ...(await api<Answer>(base + "/ask", { question, spec: forecast?.spec })),
                        question,
                      });
                    });
                  }}
                >
                  <input
                    name="question"
                    pattern=".*\S.*"
                    required
                    maxLength={1000}
                    aria-label="Question"
                    placeholder="What is the total?"
                  />
                  <button disabled={busy}>Ask analyst</button>
                </form>
                {answer && (
                  <>
                    <h3>{answer.question}</h3>
                    <p>{answer.model} · Unverified</p>
                    <pre>{answer.answer}</pre>
                  </>
                )}
              </section>
            )}
            {tab === 4 && (
              <section>
                <h2>Decision center</h2>
                <p>
                  {data.rows} rows · {data.kpis.length} numeric fields ·{" "}
                  {forecast
                    ? forecast.spec.metric + " forecast"
                    : "No forecast"}{" "}
                  · {answer ? "Includes unverified AI answer" : "No AI answer"}
                </p>
                <p>
                  Imported {data.created}
                  <br />
                  SHA-256 · {data.digest}
                </p>
                <textarea
                  value={note}
                  maxLength={4000}
                  onChange={(e) => {
                    setSaved("");
                    setNote(e.target.value);
                  }}
                  placeholder="Record the decision, supporting metrics and risks…"
                  aria-label="Decision"
                />
                <p>
                  Save a copy of the note, calculations and forecast in the database.
                  Saved copies exclude AI responses and preview rows. Loading replaces
                  the current draft. Downloads include any current AI response.
                </p>
                <Button disabled={busy} onClick={() => run(async () => {
                  const record = await api<{generated:string}>(base + "/reports", {decision: note, spec: forecast?.spec});
                  setSaved("Saved " + record.generated);
                })}>Save report</Button>
                <Button disabled={busy} onClick={() => run(async () => {
                  const record = await api<{generated:string;decision:string;forecast:Forecast|null}>(base + "/reports/latest");
                  setNote(record.decision);
                  setForecast(record.forecast ?? undefined);
                  setAnswer(undefined);
                  setSaved("Loaded " + record.generated);
                })}>Load latest report</Button>
                {saved && <p role="status">{saved}</p>}
                <Button disabled={busy} design="Emphasized" onClick={download}>
                  Download evidence report
                </Button>
              </section>
            )}
          </>
        )}
      </main>
    </ThemeProvider>
  );
}
