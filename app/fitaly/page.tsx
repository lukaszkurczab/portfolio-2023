import type { Metadata } from "next";
import Link from "next/link";

const title = "Fitaly Support";
const description =
  "Fitaly is an internal utility application currently in limited early release.";

export const metadata: Metadata = {
  title,
  description,
  openGraph: { title, description, type: "website" },
  twitter: { card: "summary", title, description },
};

export default function SupportPage() {
  return (
    <main>
      <h1>Fitaly Support</h1>

      <section>
        <h2>Fitaly</h2>
        <p>
          Fitaly is an internal utility application currently in limited early
          release. It provides access to a set of basic tools used for testing
          core workflows, data handling, and interface behavior.
        </p>
        <p>
          If you have been invited to try this build and need assistance, please
          use the contact information below.
        </p>
      </section>

      <section>
        <h2>Contact</h2>
        <p>For support, feedback or bug reports, contact:</p>
        <a href="mailto:lukasz.kurczab@gmail.com">lukasz.kurczab@gmail.com</a>
      </section>

      <section>
        <h2>Privacy Policy</h2>
        <p>You can view the full privacy policy here:</p>
        <Link href="/fitaly/privacy">View Privacy Policy</Link>
      </section>
    </main>
  );
}
