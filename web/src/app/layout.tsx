import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "GigPilot",
  description: "AI copilot for freelancers",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <header className="border-b border-slate-200 px-6 py-3 font-semibold">GigPilot</header>
        <main className="mx-auto max-w-4xl px-6 py-6">{children}</main>
      </body>
    </html>
  );
}
