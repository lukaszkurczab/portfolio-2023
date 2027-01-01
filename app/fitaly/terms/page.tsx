import type { Metadata } from "next";

const title = "Fitaly Terms of Service";
const description =
  "These Terms of Service govern the use of the Fitaly application, owned and operated by Łukasz Kurczab.";

export const metadata: Metadata = {
  title,
  description,
  openGraph: { title, description, type: "website" },
  twitter: { card: "summary", title, description },
};

export default function TermsPage() {
  return (
    <main>
      <h1>Terms of Service</h1>

      <section>
        <p>
          These Terms of Service govern the use of the <strong>Fitaly</strong>{" "}
          application, owned and operated by <strong>Łukasz Kurczab</strong>,
          ul. Wróblewskiego 59, 33-170 Tuchów, Poland. For legal inquiries,
          contact: <strong>lukasz.kurczab@gmail.com</strong>.
        </p>
      </section>

      <section>
        <h2>1. General Provisions</h2>
        <p>
          By accessing or using the Fitaly app, you agree to be bound by these
          Terms of Service and the Privacy Policy. These terms apply to all
          users of the app.
        </p>

        <h2>2. Age Requirement</h2>
        <p>
          You must be at least 16 years old to use this app. If you are under
          16, you may only use the app with the consent of your parent or legal
          guardian.
        </p>

        <h2>3. User Account</h2>
        <ul>
          <li>
            You agree to provide accurate, current, and complete information
            during registration.
          </li>
          <li>
            You are responsible for maintaining the confidentiality of your
            login credentials.
          </li>
          <li>
            You may delete your account and all associated data at any time
            directly from within the app.
          </li>
        </ul>

        <h2>4. Scope and Nature of the Service</h2>
        <p>
          Fitaly is a nutrition tracking application designed to help users log
          meals, analyze dietary data, and monitor progress. Some features may
          use artificial intelligence to generate insights and suggestions.
        </p>

        <h2>5. User Content</h2>
        <p>
          You may upload personal data and content, including meal photos and
          nutrition information. You retain ownership of your content but grant
          Fitaly permission to process it solely for the purpose of providing
          app features (e.g., AI analysis, statistics).
        </p>

        <h2>6. Third-party Services</h2>
        <p>
          The app uses third-party services such as Firebase (Google LLC) and
          OpenAI to provide authentication, data storage, analytics, and
          AI-based features. Some data may be processed outside the European
          Economic Area with appropriate legal safeguards.
        </p>

        <h2>7. Subscriptions and Payments</h2>
        <p>
          Fitaly may offer premium features through auto-renewable
          subscriptions. Subscriptions are managed by the Apple App Store or
          Google Play and are subject to their terms. You can manage or cancel
          your subscription at any time through your platform account settings.
        </p>

        <h2>8. No Medical Advice</h2>
        <p>
          All information, analyses, and suggestions provided by the app,
          including AI-generated content, are for informational purposes only
          and do not constitute medical or dietary advice.
        </p>

        <h2>9. Limitation of Liability</h2>
        <p>
          The app owner is not responsible for health decisions made based on
          the app’s content or for any consequences resulting from reliance on
          such information.
        </p>

        <h2>10. Service Availability</h2>
        <p>
          While we strive to ensure reliable operation of the app, we do not
          guarantee uninterrupted availability or error-free performance.
        </p>

        <h2>11. Changes to the Terms</h2>
        <p>
          These Terms of Service may be updated from time to time. Continued use
          of the app after changes means you accept the updated terms.
        </p>

        <h2>12. Governing Law and Jurisdiction</h2>
        <p>
          These Terms are governed by Polish law. Any disputes shall be resolved
          by the courts of Kraków, Poland.
        </p>

        <h2>13. Contact</h2>
        <p>
          If you have any questions regarding these Terms, contact:
          lukasz.kurczab@gmail.com.
        </p>

        <p>
          <em>Last updated: 2025-12-13</em>
        </p>
      </section>
    </main>
  );
}
