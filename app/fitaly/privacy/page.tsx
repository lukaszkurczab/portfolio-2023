import type { Metadata } from "next";

const title = "Fitaly Privacy Policy";
const description =
  "This Privacy Policy explains how your data is handled by Fitaly, owned and operated by Łukasz Kurczab.";

export const metadata: Metadata = {
  title,
  description,
  openGraph: { title, description, type: "website" },
  twitter: { card: "summary", title, description },
};

export default function PrivacyPolicyPage() {
  return (
    <main>
      <h1>Privacy Policy</h1>

      <section>
        <p>
          This Privacy Policy explains how your data is handled by{" "}
          <strong>Fitaly</strong>, owned and operated by{" "}
          <strong>Łukasz Kurczab</strong>, ul. Wróblewskiego 59, 33-170 Tuchów,
          Poland. For privacy or legal requests, contact:{" "}
          <strong>lukasz.kurczab@gmail.com</strong>.
        </p>
      </section>

      <section>
        <h2>1. Data Controller</h2>
        <p>
          The controller of your personal data is Łukasz Kurczab, ul.
          Wróblewskiego 59, 33-170 Tuchów, Poland, email:
          lukasz.kurczab@gmail.com.
        </p>

        <h2>2. Data We Collect</h2>
        <ul>
          <li>Email address</li>
          <li>
            Personal metrics: weight, height, age, gender, and goal (e.g., fat
            loss, muscle gain)
          </li>
          <li>Photos of meals</li>
          <li>History of added meals</li>
          <li>App usage statistics (via Firebase Analytics)</li>
        </ul>

        <h2>3. Legal Basis for Processing</h2>
        <p>
          Your data is processed as necessary to provide and improve the app and
          its services (performance of a contract, Art. 6(1)(b) GDPR), to comply
          with legal obligations, and based on your consent (e.g., use of AI
          features, analytics).
        </p>

        <h2>4. How We Use Your Data</h2>
        <ul>
          <li>
            Providing core app functionality (meal logging, nutrition
            calculations, and history).
          </li>
          <li>
            Personalizing your experience and providing AI-based insights.
          </li>
          <li>
            Processing meal photos using AI Vision (OpenAI) to estimate
            nutritional information.
          </li>
          <li>
            Sending relevant data (e.g., weight, height, age, goal, and meal
            history) to ChatGPT-4o for dietary suggestions.
          </li>
          <li>Analyzing app usage with Firebase Analytics.</li>
        </ul>
        <p>
          Camera access is used only to allow users to take photos of meals for
          nutrition analysis. Photos are not used for identification purposes.
        </p>

        <h2>5. Third-party Data Processors</h2>
        <ul>
          <li>
            <strong>Firebase (Google LLC)</strong> – authentication, database,
            analytics. Data may be processed on servers outside the EEA,
            including the USA. Google uses Standard Contractual Clauses (SCCs)
            for data protection.
          </li>
          <li>
            <strong>OpenAI</strong> – processing of meal photos and dietary data
            for AI-driven features. Data may be processed in the USA. OpenAI
            uses appropriate safeguards for data transfers.
          </li>
        </ul>

        <h2>6. Data Transfers Outside the EEA</h2>
        <p>
          Your personal data may be transferred and processed outside the
          European Economic Area, including the United States, by our service
          providers (e.g., Firebase, OpenAI). We use contractual safeguards
          (such as SCCs) as required by the GDPR.
        </p>

        <h2>7. Data Retention</h2>
        <p>
          Your data is stored only as long as necessary to provide the service
          or until you delete your account. You can delete your account and all
          personal data at any time from within the app; this action is
          immediate and irreversible.
        </p>

        <h2>8. Your Rights</h2>
        <p>
          You have the right to: access your data, correct inaccurate data,
          delete your data, restrict or object to processing, request data
          portability, withdraw consent at any time, and file a complaint with
          the relevant data protection authority. To exercise your rights,
          contact lukasz.kurczab@gmail.com or use the app’s data deletion
          feature.
        </p>

        <h2>9. User Content</h2>
        <p>
          Photos of meals are treated as user-generated content. By uploading
          them, you grant Fitaly permission to process them to provide app
          features (e.g., AI Vision, dietary analysis).
        </p>

        <h2>10. AI and Model Training</h2>
        <p>
          Data sent to AI service providers is used only to provide the features
          you request (such as meal photo analysis and personalized suggestions)
          and is not used by Fitaly to train its own models.
        </p>

        <h2>11. Analytics & Cookies</h2>
        <p>
          The app uses Firebase Analytics to collect usage statistics to improve
          functionality and user experience. No cookies are used.
        </p>

        <h2>12. No Third-party Advertising</h2>
        <p>
          This app does not contain third-party advertising and does not use
          data for ad targeting.
        </p>

        <h2>13. No Social Features</h2>
        <p>
          The app does not include any community or social networking features.
        </p>

        <h2>14. Limitation of Liability</h2>
        <p>
          Information and suggestions provided by the app or its AI features are
          for informational purposes only and should not be treated as medical
          advice. Fitaly and Łukasz Kurczab are not responsible for any health
          consequences resulting from reliance on the app’s content or AI
          suggestions.
        </p>

        <h2>15. Minimum Age</h2>
        <p>
          You must be at least 16 years old to use this app. If you are under
          16, you must have permission from your parent or legal guardian.
        </p>

        <h2>16. Changes to this Policy</h2>
        <p>
          We may update this Privacy Policy. Continued use of the app after
          changes means you accept the updated terms.
        </p>

        <h2>17. Governing Law & Jurisdiction</h2>
        <p>
          This Privacy Policy is governed by Polish law. Any disputes will be
          resolved by the courts of Kraków, Poland.
        </p>

        <h2>18. Contact</h2>
        <p>
          If you have questions or wish to exercise your data rights, contact:
          lukasz.kurczab@gmail.com.
        </p>

        <p>
          <em>Last updated: 2025-12-13</em>
        </p>
      </section>
    </main>
  );
}
