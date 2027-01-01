import type { Metadata } from "next";
import "../../src/styles/tot.scss";

const title = "Wymarzony dom";

// without the empty images the home picture is inherited
export const metadata: Metadata = {
  title,
  description: null,
  openGraph: { title, type: "website", images: [] },
  twitter: { card: "summary", title, images: [] },
};

export default function TotLayout({ children }: { children: React.ReactNode }) {
  return <div className="totPage">{children}</div>;
}
