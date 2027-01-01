import type { CSSProperties, ReactNode } from "react";
import Room from "../src/room/Room";
import tiny from "../src/room/tiny.json";
import { files } from "../src/room/version.json";
import styles from "./page.module.scss";

const github = "https://github.com/lukaszkurczab";
const linkedin = "https://www.linkedin.com/in/lukaszkurczab/";

// before the first paint: without motion (or without JavaScript) the page is a column of still pictures
const setMove =
  "if(!matchMedia('(prefers-reduced-motion:reduce)').matches&&!(navigator.connection||{}).saveData)document.documentElement.dataset.move=''";

type Shot = keyof typeof tiny.D;

function Picture({ shot, alt = "" }: { shot: Shot; alt?: string }) {
  const set = (dev: string, widths: number[]) =>
    widths.map((w) => `${files}/${dev}-${shot}-${w}.webp ${w}w`).join(",");
  // a tiny blurred copy sits behind each picture, so a stop is never empty while it loads
  const blurred = {
    "--tiny-d": `url(${tiny.D[shot]})`,
    "--tiny-m": `url(${tiny.M[shot]})`,
  } as CSSProperties;

  return (
    <div className={styles.shot} style={blurred} data-picture>
      <picture>
        <source
          media="(max-width:760px),(max-aspect-ratio:1/1)"
          srcSet={set("M", [780, 1170])}
          sizes="100vw"
        />
        <img
          srcSet={set("D", [1440, 2400])}
          sizes="100vw"
          src={`${files}/D-${shot}-1440.webp`}
          alt={alt}
          loading={shot === "hero" ? "eager" : "lazy"}
          {...(shot === "hero" ? { fetchpriority: "high" } : {})}
        />
      </picture>
    </div>
  );
}

function Stop({
  shot,
  id,
  alt,
  children,
}: {
  shot: Shot;
  id: string;
  alt: string;
  children: ReactNode;
}) {
  const short = !["phone", "mac"].includes(shot);

  return (
    <section
      className={`${styles.stop} ${styles[shot]} ${short ? styles.short : ""}`}
      id={id}
      data-shot={shot}
      aria-labelledby={`${id}-title`}
    >
      <Picture shot={shot} alt={alt} />
      <div className={styles.text} data-text>
        <div className={styles.pane}>
          {short ? (
            <div className={styles.head} data-head>
              {children}
            </div>
          ) : (
            children
          )}
        </div>
      </div>
    </section>
  );
}

export default function Page() {
  return (
    <>
      <script dangerouslySetInnerHTML={{ __html: setMove }} />

      <header className={`${styles.stop} ${styles.hero}`} data-shot="hero">
        <Picture shot="hero" />
        <div className={styles.text} data-text>
          <nav aria-label="Main">
            <a href="#projects">Projects</a>
            <a href="#experience">Experience</a>
            <a href="#contact">Contact</a>
          </nav>
          <div className={styles.who} data-head>
            <h1>Łukasz Kurczab</h1>
            <p className={styles.role}>Software engineer</p>
            <div className={styles.about}>
              <p className={styles.lead}>
                I build web and mobile apps, from the interface down to the API.
                Full-stack, front-end leaning, from Kraków.
              </p>
              <p className={styles.tech}>
                React, React Native, TypeScript, Node.js, Python
              </p>
              <p className={styles.now}>
                At Capgemini since 2021. My main personal project is Patternly.
              </p>
              <p className={styles.links}>
                <a href="#projects">See projects</a>
                <a href={github}>GitHub</a>
                <a href={linkedin}>LinkedIn</a>
              </p>
            </div>
          </div>
        </div>
      </header>

      <main>
        <h2 className={styles.hidden}>Projects</h2>
        <Stop
          shot="phone"
          id="projects"
          alt="Patternly on a phone standing on the desk: a question about amortized O(1), the right answer marked in green and the reason below it"
        >
          <div className={styles.head} data-head>
            <div className={styles.name}>
              <img src="/room/p-mark.svg" alt="" />
              <h3 id="projects-title" className={styles.title}>
                Patternly
              </h3>
            </div>
            <p className={styles.what}>
              Practice for technical interviews and cloud certifications.
            </p>
            <p className={styles.how}>
              You answer a question, see why the answer is right, and the app
              plans what to repeat. I&apos;m preparing it for release.
            </p>
          </div>
          <div className={styles.rest}>
            <ul className={styles.parts}>
              <li>
                <b>On the phone.</b> The learning engine runs on the device, so
                practice works offline.{" "}
                <strong>
                  Built with React Native, Expo, TypeScript, MMKV.
                </strong>
              </li>
              <li>
                <b>On the server.</b> My API handles accounts, progress sync and
                Premium access.{" "}
                <strong>
                  Built with Fastify, TypeScript, Zod, Firestore, Docker.
                </strong>
              </li>
              <li>
                <b>Inside.</b> Nine tracks, from coding interviews to AWS, Azure
                and Google Cloud exams. Seven interface languages.
              </li>
            </ul>
            <p className={styles.links}>
              <a href="https://patternly.it">Visit patternly.it</a>
              <a href={`${github}/gcp-ace-trainer`}>App code</a>
              <a href={`${github}/patternly-backend`}>API code</a>
            </p>
          </div>
        </Stop>

        <Stop
          shot="mac"
          id="command-center"
          alt="Command Center on the display across the room: a task waiting for approval, the queue behind it and the plan for the day"
        >
          <div className={styles.head} data-head>
            <h3 id="command-center-title" className={styles.title}>
              Command Center
            </h3>
            <p className={styles.what}>
              The macOS app I built to run my own work with Claude Code.
            </p>
          </div>
          {/* portrait only: on a narrow screen the display is too small to read */}
          <img
            className={styles.closeup}
            src={`${files}/command-center-closeup.webp`}
            width={822}
            height={555}
            loading="lazy"
            alt="Close-up of the same screen: Claude is waiting for approval of the task Watering reminders"
          />
          <div className={styles.rest}>
            <ul className={styles.parts}>
              <li>
                <b>Up to four at once.</b> Each agent works in its own copy of
                the code. Risky actions wait for my approval. I can also talk
                to a running session.
              </li>
              <li>
                <b>A second pair of eyes.</b> A second, read-only agent reviews
                every code change.
              </li>
              <li>
                <b>Search in my notes.</b> Searching by words and meaning put
                the right note in the top five for 25 of 30 test questions. With
                words alone, it was 18.
              </li>
            </ul>
            <p className={styles.built}>
              Built with Tauri, Rust, React, TypeScript, Node.js, SQLite, Claude
              Agent SDK.
            </p>
            <p className={styles.links}>
              <a href={`${github}/command-center-app`}>Read the code</a>
            </p>
          </div>
        </Stop>

        <Stop
          shot="exp"
          id="experience"
          alt="A low shelf with ring binders and a small lamp, two photographs above it and a bookcase beside it"
        >
          <h2 id="experience-title" className={styles.title}>
            Experience
          </h2>
          <h3 className={styles.firm}>Capgemini</h3>
          <p className={styles.when}>
            Software Engineer, December 2021 to present
          </p>
          <ul className={styles.jobs}>
            <li>
              <b>Migration to micro-frontends.</b> I&apos;m the only front-end
              developer moving a C# and CSHTML application to micro-frontends,
              and I coordinate the work with other teams.
            </li>
            <li>
              <b>Appointment booking.</b> I implemented the booking module in a
              React Native app.
            </li>
            <li>
              <b>Internal diagnostic tool.</b> I built a Next.js and Node.js
              tool that tells application issues from API failures.
            </li>
            <li>
              <b>In the team.</b> Code reviews, mentoring and onboarding, in
              international teams of 5 to 15 people.
            </li>
          </ul>
          <p className={styles.built}>
            React, React Native, TypeScript, C#, Next.js, Node.js
          </p>
          <h3 className={styles.firm}>SoleoPV</h3>
          <p className={styles.when}>Technical Advisor, 2020 to 2021</p>
          <ul className={styles.jobs}>
            <li>
              I prepared grid connection documents for photovoltaic
              installations.
            </li>
            <li>
              On my own initiative, I built a JavaScript tool that cut the time
              to prepare an application from 15–20 minutes to 5–8. The company
              kept using it after I left.
            </li>
          </ul>
        </Stop>

        <Stop
          shot="door"
          id="certificates"
          alt="Three framed certificates on the wall beside a door left ajar"
        >
          <h2 id="certificates-title" className={styles.title}>
            Certificates and education
          </h2>
          <ul className={styles.facts}>
            <li>
              Claude Certified Architect – Professional, October 2026.{" "}
              <a href="https://www.credly.com/badges/e03d2b49-cf78-403d-8948-50acd81c885b">
                See the badge
              </a>
            </li>
            <li>Microsoft Azure AI Fundamentals, April 2024</li>
            <li>
              AGH University of Krakow, engineer&apos;s degree in Ecological
              Energy Sources
            </li>
            <li>Polish, and English at C1</li>
          </ul>
        </Stop>

        <Stop
          shot="end"
          id="contact"
          alt="The view from the same window: Kraków in the evening, lights in the houses, the towers of St Mary's and Wawel in the distance"
        >
          <h2 id="contact-title" className={styles.title}>
            Contact
          </h2>
          <ul className={styles.rows}>
            <li>
              <a href="tel:+48793724184">+48 793 724 184</a>
            </li>
            <li>
              <a href="mailto:lukasz.kurczab@gmail.com">
                lukasz.kurczab@gmail.com
              </a>
            </li>
            <li>
              <a href={linkedin}>LinkedIn</a>
            </li>
            <li>
              <a href={github}>GitHub</a>
            </li>
          </ul>
        </Stop>
      </main>

      <Room />
    </>
  );
}
