"use client";
import dynamic from "next/dynamic";
const Workspace = dynamic(() => import("./workspace"), {
  ssr: false,
  loading: () => <main>Opening DataPilot…</main>,
});
export default function Page() {
  return <Workspace />;
}
