import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";

export const metadata: Metadata = {
  title: "GigPilot",
  description: "AI copilot for freelancers",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <header className="flex items-center gap-6 border-b border-slate-200 px-6 py-3">
          <Link href="/" className="font-semibold">
            GigPilot
          </Link>
          <nav className="flex gap-4 text-sm text-slate-600">
            <Link href="/" className="hover:text-slate-900">
              Jobs
            </Link>
            <Link href="/queue" className="hover:text-slate-900">
              Queue
            </Link>
            <Link href="/analytics" className="hover:text-slate-900">
              Analytics
            </Link>
            <Link href="/settings" className="hover:text-slate-900">
              Settings
            </Link>
          </nav>
        </header>
        <main className="mx-auto max-w-4xl px-6 py-6">{children}</main>
      </body>
    </html>
  );
}
