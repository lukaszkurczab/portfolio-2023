import Link from "next/link";
import styles from "./styles.module.scss";

export default function FitalyLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div className={styles.paper}>
      <Link href="/" className={styles.home}>
        Łukasz Kurczab
      </Link>
      {children}
    </div>
  );
}
