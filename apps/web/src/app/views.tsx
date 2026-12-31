import Chart from "echarts-for-react";
import type { Evidence, Forecast, Score } from "./api";
function fmt(n: number) {
  return n.toLocaleString("en-US", { maximumFractionDigits: 4 });
}
type Cell = number | string | null;
export function Grid({ titles, rows }: { titles: string[]; rows: Cell[][] }) {
  return (
    <div className="scroll">
      <table>
        <thead>
          <tr>
            {titles.map((t, i) => (
              <th key={i}>{t}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={i}>
              {r.map((v, j) => (
                <td key={j}>{typeof v === "number" ? fmt(v) : (v ?? "—")}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
export function Overview({ data: d }: { data: Evidence }) {
  const cols = d.columns;
  return (
    <>
      <div className="cards">
        {[
          ["Records", d.rows],
          ["Fields", cols.length],
          ["Missing cells", cols.reduce((n, c) => n + c.missing, 0)],
          ["Duplicate rows", d.duplicates],
        ].map(([label, n]) => (
          <section key={label}>
            {label}
            <strong>{fmt(Number(n))}</strong>
          </section>
        ))}
      </div>
      <section>
        <h2>Measures</h2>
        <p>{d.method}</p>
        {d.kpis.length ? (
          <Grid
            titles={[
              "Field",
              "Count",
              "Total",
              "Average",
              "Minimum",
              "Maximum",
            ]}
            rows={d.kpis.map((k) => [
              k.column,
              k.count,
              k.total,
              k.mean,
              k.minimum,
              k.maximum,
            ])}
          />
        ) : (
          <p>No numeric fields detected.</p>
        )}
      </section>
      <section>
        <h2>Field completeness</h2>
        <Chart
          style={{ height: Math.max(180, cols.length * 35 + 60) }}
          option={{
            grid: { left: 120, right: 55, top: 15, bottom: 35 },
            xAxis: { type: "value", max: d.rows },
            yAxis: {
              type: "category",
              axisLabel: { width: 105, overflow: "truncate" },
              data: cols.map((c) => c.name),
            },
            tooltip: { trigger: "axis", renderMode: "richText" },
            series: [
              {
                name: "Present",
                type: "bar",
                stack: "rows",
                color: "#0070e0",
                barMaxWidth: 20,
                data: cols.map((c) => d.rows - c.missing),
              },
              {
                name: "Missing",
                type: "bar",
                stack: "rows",
                color: "#ffab1d",
                data: cols.map((c) => c.missing),
              },
            ],
          }}
        />
        <p>Blue shows populated cells. Amber shows missing cells.</p>
      </section>
    </>
  );
}
function Scores({ values }: { values: Score[] }) {
  return (
    <Grid
      titles={["Model", "MAE", "RMSE", "WAPE (%)"]}
      rows={values.map((v) => [v.model, v.mae, v.rmse, v.wape_pct])}
    />
  );
}
export function Projection({
  data,
  result: f,
  busy,
  submit,
}: {
  data: Evidence;
  result?: Forecast;
  busy: boolean;
  submit: (spec: object) => void;
}) {
  const fields = (type: string) =>
    data.columns
      .filter((c) => c.kind === type)
      .map((c) => <option key={c.name}>{c.name}</option>);
  return (
    <>
      <section>
        <h2>Next-period forecast</h2>
        <p>
          Use a regular ISO date series with one observation per timestamp.
          Reserve 20 rows for evaluation after at least 10 rows and two seasonal
          cycles.
        </p>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            const p = new FormData(e.currentTarget);
            submit({
              date: p.get("date"),
              metric: p.get("metric"),
              season: Number(p.get("season")),
            });
          }}
        >
          <label>
            Date
            <select required name="date" defaultValue={f?.spec.date}>
              {fields("date")}
            </select>
          </label>
          <label>
            Measure
            <select required name="metric" defaultValue={f?.spec.metric}>
              {fields("number")}
            </select>
          </label>
          <label>
            Season length
            <input
              type="number"
              required
              min={2}
              max={365}
              defaultValue={f?.spec.season ?? 7}
              name="season"
            />
          </label>
          <button disabled={busy}>Run backtest</button>
        </form>
      </section>
      {f && (
        <section>
          <h2>
            {f.spec.metric} · {f.selected} · season {f.spec.season}
          </h2>
          <p>{f.next_date} · UTC</p>
          <strong>{fmt(f.prediction)}</strong>
          <p>
            Historical error range [{fmt(f.lower)}, {fmt(f.upper)}].
            Observed coverage {Math.round(10 * f.coverage)}/10. The range uses
            the upper-rounded 80th percentile of absolute validation errors. The
            sample is small and future coverage may differ.
          </p>
          <Chart
            option={{
              legend: {},
              tooltip: { trigger: "axis", renderMode: "richText" },
              grid: { left: 75, right: 25 },
              xAxis: {
                type: "category",
                data: f.dates,
              },
              yAxis: { type: "value", scale: true },
              series: [
                {
                  type: "line",
                  name: "Observed",
                  data: f.actual,
                  color: "#0070e0",
                },
                {
                  type: "line",
                  name: "Held-out prediction",
                  color: "#e76500",
                  data: [...Array(20).fill(null), ...f.predicted],
                },
              ],
            }}
          />
          <h3>Final 10 one-step forecasts</h3>
          <Scores values={f.holdout} />
          <h3>Previous 10 forecasts · model selection</h3>
          <Scores values={f.validation} />
          <p>
            Lowest validation MAE wins. Training expands one observation at a
            time. WAPE is undefined when all actuals are zero.
          </p>
        </section>
      )}
    </>
  );
}
