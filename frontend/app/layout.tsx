import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Javis Dashboard",
  description: "Personal intelligence assistant dashboard for technology, security, geopolitics, and finance.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}

