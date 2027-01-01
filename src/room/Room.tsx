"use client";

import { useEffect, useRef } from "react";
import { startRoom } from "./camera";
import styles from "./room.module.scss";

/** The camera: travel frames on a fixed canvas, and the button that stops all motion. */
export default function Room() {
  const canvas = useRef<HTMLCanvasElement>(null);
  const button = useRef<HTMLButtonElement>(null);

  useEffect(() => startRoom(canvas.current!, button.current!), []);

  return (
    <>
      <canvas ref={canvas} className={styles.camera} aria-hidden="true" />
      <button
        ref={button}
        className={styles.motion}
        type="button"
        aria-label="Stop motion"
        title="Stop motion"
        hidden
      >
        <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true">
          <path d="M8 5v14M16 5v14" />
          <path d="M7 4.5v15l13-7.5z" />
        </svg>
      </button>
    </>
  );
}
