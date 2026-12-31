export type Source = {
  id: string;
  name: string;
  digest: string;
  created: string;
};
export type Evidence = Source & {
  rows: number;
  duplicates: number;
  columns: { name: string; kind: string; missing: number; distinct: number }[];
  preview: (string | null)[][];
  method: string;
  kpis: {
    column: string;
    count: number;
    total: number;
    mean: number;
    minimum: number;
    maximum: number;
  }[];
};
export type Score = {
  model: string;
  mae: number;
  rmse: number;
  wape_pct: number | null;
};
export type Forecast = {
  selected: string;
  spec: { date: string; metric: string; season: number };
  validation: Score[];
  holdout: Score[];
  prediction: number;
  lower: number;
  upper: number;
  next_date: string;
  coverage: number;
  actual: number[];
  predicted: number[];
  dates: string[];
};
export type Answer = { model: string; answer: string; digest: string };
export async function api<T>(
  path: string,
  body?: FormData | object,
): Promise<T> {
  const root = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
  const headers: Record<string, string> = {};
  if (body && root === "") {
    const session = await fetch("/api/sources", {
      headers: { "X-CSRF-Token": "Fetch" },
      cache: "no-store",
      redirect: "error",
    });
    const token = session.headers.get("X-CSRF-Token");
    if (!session.ok || !token || /^(required|fetch)$/i.test(token))
      throw Error("Cannot verify your session. Sign in again.");
    headers["X-CSRF-Token"] = token;
  }
  const multipart = body instanceof FormData;
  const res = await fetch(
    root +
      "/api/" +
      path,
    {
      method: body ? "POST" : "GET",
      headers: body
        ? {
            ...headers,
            "X-DataPilot": "1",
            ...(!multipart ? { "Content-Type": "application/json" } : {}),
          }
        : {},
      body: multipart ? body : JSON.stringify(body),
    },
  );
  if (!res.headers.get("content-type")?.includes("application/json"))
    throw Error("Unexpected API response. Check your connection and sign-in.");
  const result = await res.json();
  if (!res.ok)
    throw Error(
      typeof result.detail === "string"
        ? result.detail
        : "Check the submitted fields.",
    );
  return result;
}
