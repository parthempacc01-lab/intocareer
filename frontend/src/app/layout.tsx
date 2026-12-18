import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "IntoCareer — Intelligent Job & Internship Management",
  description: "Track applications, match resumes with AI, and prepare for interviews.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="antialiased bg-slate-950 text-slate-100">{children}</body>
    </html>
  );
}
