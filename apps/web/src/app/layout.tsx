import "./globals.css";
export const metadata = {
  title: "DataPilot AI | Business analytics",
  description: "Trace decisions to source data.",
};
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
