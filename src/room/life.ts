import { files } from "./version.json";
import { SCENE, type Device, type Stop } from "./camera";
import { mix, smooth } from "./math";

// Life at rest: lights of the town breathe, windows go on and off one at a time, a few lights travel. Where no window
// is in view, the light of a passing car crosses the wall.

type Paint = (x: CanvasRenderingContext2D, T: number) => void;
type Rest = {
  ctx: CanvasRenderingContext2D;
  ratio: number;
  mask: HTMLImageElement;
  box: [number, number, number, number]; // the picture on the canvas
  paint: Paint;
};

const WARM = "255,190,112";
// 0 when dark, 1 when lit: every window has its own slow rhythm
const lit = (T: number, every: number, phase: number) => {
  const t = (T + phase) % every;
  return smooth(0, 1.4, t) * (1 - smooth(every * 0.45, every * 0.45 + 1.4, t));
};
const disc = (
  c: CanvasRenderingContext2D,
  x: number,
  y: number,
  r: number,
  rgb: string,
  alpha: number
) => {
  if (alpha < 0.004) return;
  c.fillStyle = `rgba(${rgb},${alpha.toFixed(3)})`;
  c.beginPath();
  c.arc(x, y, r, 0, 7);
  c.fill();
};

export function createLife(
  stops: Stop[],
  view: () => { dev: Device; W: number; V: number },
  allowed: () => boolean
) {
  const rests = new Map<Stop, Rest>();
  let id = 0;
  let before = 0;

  // the town out of focus: each light is a disc
  function soft(lights: number[][], [left, top, w, h]: Rest["box"]): Paint {
    const all = lights.map(([x, y, radius, r, g, b], i) => {
      const m = Math.max(r, g, b) || 1;
      return {
        x: left + x * w,
        y: top + y * h,
        r: radius * w,
        rgb: [r, g, b].map((v) => Math.round(255 * Math.sqrt(v / m))).join(),
        speed: 0.2 + Math.random() * 0.4,
        phase: Math.random() * 60,
        amp: 0.04 + 0.1 * Math.random() ** 2,
        every: i % 4 ? 0 : 24 + Math.random() * 40, // every fourth is a window that goes on and off
      };
    });
    const r = all[0]?.r ?? 0;
    const low = all.map((l) => l.y).sort((a, b) => a - b);
    const street = low[Math.floor(low.length * 0.72)] ?? 0;
    return (c, T) => {
      for (const l of all)
        disc(c, l.x, l.y, l.r, l.rgb, l.every
          ? 0.3 * lit(T, l.every, l.phase)
          : l.amp * (0.5 + 0.5 * Math.sin(T * l.speed + l.phase)));
      // cars on one street: white lights come, red ones go
      for (const [rgb, from, to, every, start, dy] of [
        ["255,226,190", 1.05, -0.05, 46, 0, 0],
        ["255,96,70", -0.05, 1.05, 58, 21, 0.5],
        ["255,226,190", 1.05, -0.05, 46, 27, 0.15],
      ] as const) {
        const u = ((T + start) % every) / every;
        disc(c, left + mix(from, to, u) * w, street + dy * r, r * 0.8, rgb, 0.34);
      }
    };
  }

  // the town in focus: dark windows light up, a plane crosses the sky
  function sharp(windows: number[][], [left, top, w, h]: Rest["box"]): Paint {
    const all = windows.map(([x, y, a, b]) => ({
      x: left + x * w,
      y: top + y * h,
      w: Math.max(1.4, a * w),
      h: Math.max(2, b * h),
      every: 50 + Math.random() * 50,
      phase: Math.random() * 100,
    }));
    return (c, T) => {
      for (const o of all) {
        const a = lit(T, o.every, o.phase);
        if (a < 0.01) continue;
        disc(c, o.x, o.y, o.h * 1.5, WARM, 0.07 * a);
        c.fillStyle = `rgba(${WARM},${(0.85 * a).toFixed(3)})`;
        c.fillRect(o.x - o.w / 2, o.y - o.h / 2, o.w, o.h);
      }
      const u = (T % 75) / 60;
      if (u > 1) return;
      const x = left + mix(1.02, -0.02, u) * w;
      const y = top + h * mix(0.3, 0.2, u);
      disc(c, x, y, 3.4, "255,236,210", 0.14);
      disc(c, x, y, 1.2, "255,240,220", 0.8);
    };
  }

  const car: Paint = (c, T) => {
    const { W } = view();
    const u = (T % 13) / 8;
    if (u >= 1) return;
    const x = mix(-0.5, 1.3, u) * W;
    const a = 0.13 * Math.sin(Math.PI * u);
    const g = c.createLinearGradient(x - 0.26 * W, 0, x + 0.26 * W, 0);
    for (const [at, alpha] of [
      [0, 0],
      [0.42, a],
      [0.5, a * 0.45],
      [0.58, a],
      [1, 0],
    ])
      g.addColorStop(at, `rgba(176,200,226,${alpha})`);
    c.save();
    c.transform(1, 0, -0.22, 1, 0, 0);
    c.fillStyle = g;
    c.fillRect(-W, 0, 4 * W, c.canvas.height);
    c.restore();
  };

  function make(s: Stop): Rest {
    const { dev, W } = view();
    const { asp, lights } = SCENE[dev].stops[s.name];
    const canvas = document.createElement("canvas");
    canvas.setAttribute("aria-hidden", "true");
    s.shot.append(canvas);
    const ratio = Math.min(devicePixelRatio || 1, 1.5);
    canvas.width = W * ratio;
    canvas.height = s.h * ratio;
    const w = Math.max(W, s.h / asp);
    const h = w * asp;
    const box: Rest["box"] = [(W - w) / 2, (s.h - h) * s.a, w, h];
    const mask = new Image();
    mask.src = `${files}/${dev}-mask-${s.name}.webp`;
    const paint =
      s.name === "end"
        ? sharp(lights, box)
        : lights.length
          ? soft(lights, box)
          : car;
    return { ctx: canvas.getContext("2d")!, ratio, mask, box, paint };
  }

  function run(t: number) {
    id = 0;
    if (!allowed() || document.hidden) return;
    const { W, V } = view();
    const middle = scrollY + V / 2;
    const s = stops.find(
      (s) =>
        middle >= s.top &&
        middle < s.top + Math.max(s.h, s.text.offsetHeight) + V / 2
    );
    if (!s) return;
    id = requestAnimationFrame(run);
    if (t - before < 31) return; // 30 fps is enough for slow lights
    before = t;

    let rest = rests.get(s);
    if (!rest) rests.set(s, (rest = make(s)));
    const { ctx, ratio, mask, box, paint } = rest;
    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
    ctx.globalCompositeOperation = "source-over";
    ctx.clearRect(0, 0, W, s.h);
    if (!mask.complete || !mask.naturalWidth) return;
    paint(ctx, t / 1000);
    ctx.globalCompositeOperation = "destination-in";
    ctx.drawImage(mask, ...box);
  }

  const wake = () => {
    if (!id && allowed()) id = requestAnimationFrame(run);
  };

  return {
    wake,
    /** after a resize every canvas is built again */
    reset() {
      rests.forEach((r) => r.ctx.canvas.remove());
      rests.clear();
      wake();
    },
    stop() {
      cancelAnimationFrame(id);
      rests.forEach((r) => r.ctx.canvas.remove());
    },
  };
}
