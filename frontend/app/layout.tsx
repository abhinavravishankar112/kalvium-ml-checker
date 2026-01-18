import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Kalvium Medical Leave Checker",
  description: "Policy-aware checker for medical leave submissions",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen">
        <main className="max-w-5xl mx-auto px-4 py-10 space-y-8">{children}</main>
      </body>
    </html>
  );
}
