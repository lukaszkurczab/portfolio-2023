import type { Metadata, Viewport } from "next";
import { Brygada_1918, Schibsted_Grotesk } from "next/font/google";
import "../src/styles/global.scss";

const display = Brygada_1918({
  weight: "500",
  subsets: ["latin", "latin-ext"],
  variable: "--display",
});
const text = Schibsted_Grotesk({
  subsets: ["latin", "latin-ext"],
  variable: "--text",
});

const title = "Łukasz Kurczab, software engineer";
const description =
  "Full-stack developer from Kraków, front-end leaning. I build web and mobile apps in React, React Native, TypeScript, Node.js and Python.";

export const metadata: Metadata = {
  metadataBase: new URL("https://lkurczab.netlify.app"),
  title,
  description,
  openGraph: { title, description, type: "website" },
  twitter: { card: "summary_large_image" },
};

export const viewport: Viewport = { themeColor: "#0b1017" };

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    // the page sets data-move on <html> before React starts
    <html
      lang="en"
      className={`${display.variable} ${text.variable}`}
      suppressHydrationWarning
    >
      <body>{children}</body>
    </html>
  );
}
