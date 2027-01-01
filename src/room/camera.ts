import data from "./scene.json";
import { files } from "./version.json";
import { createLife } from "./life";
import { clamp, ease, mix, smooth } from "./math";
import {
  createView,
  type Cam,
  type Lit,
  type Model,
  type Picture,
} from "./view";

// Scroll moves a camera through the room, between pre-rendered frames; at a stop the sharp still takes over.
// Without this script the page is a column of still pictures with text.

export type Device = "D" | "M"; // landscape and portrait have their own renders
export type Shot = "hero" | "phone" | "mac" | "exp" | "door" | "end";
type Light = number[]; // x, y, radius, r, g, b, brightness
type Path = {
  t: number[]; // where on the move each frame was taken
  mid: Cam[]; // places the camera passes on the way
  edge?: number[]; // lower edge of the lit screen left behind
  soft?: number[][]; // phone and monitor: how wide the lens smears them, in picture widths
};
type Scene = Record<
  Device,
  {
    stops: Record<Shot, { asp: number; cam: Cam; lights: Light[] }>;
    screens: number[][][]; // corners of the phone's and the monitor's display
    path: Path[];
  }
>;
export const SCENE = data as Scene;

export type Stop = {
  el: HTMLElement;
  name: Shot;
  text: HTMLElement;
  head: HTMLElement;
  rest: HTMLElement; // the words below the heading
  parts: HTMLElement[]; // their paragraphs
  shot: HTMLElement;
  img: HTMLImageElement;
  tiny: HTMLImageElement;
  top: number; // scroll position where the stop begins
  end: number; // and where the next move starts
  h: number; // height of the picture
  a: number; // which part of a cropped picture stays in view, 0 top to 1 bottom
};
type Trip = { a: Stop; b: Stop; from: number; to: number; n: number };
type Seat = { w: number; y: number }; // picture width and top on screen
type Frames = {
  n: number;
  blobs: Blob[];
  busy: Set<number>;
  missing: Set<number>; // the server does not have it: never asked for again
  maps: Map<number, Picture>;
  rough: Map<number, Picture>; // every 4th at half size, kept for good: a quick scroll outruns the full ones
  decoding: Set<number>;
  sketching: Set<number>;
  at: number; // the frame the camera is at
};

// what to load of a move, and how many screens before it begins: every 8th frame early, so that a quick scroll already has a path
const AHEAD: [number, number[]][] = [
  [2.5, [8]],
  [1, [4, 2, 1]],
  [Infinity, [8]],
];
// two pictures further apart than this (share of the picture's width turned, metres moved) are not laid over the room
// from a place in between: each keeps its own view and one dissolves into the other
const TURN = 0.45;
const MOVE = 0.55;
// portrait: where the object begins in the picture, in picture widths; words must end above it
const OBJECT: Record<Shot, number> = {
  hero: 1.45,
  phone: 0.83,
  mac: 0.65,
  exp: Infinity, // its long text passes over the picture
  door: 1.115,
  end: 0.95,
};

// the displays with their own sharp picture: file, corner radius in display widths
const SCREENS: [string, number][] = [
  ["screen-phone", 0.137],
  ["screen-mac", 0],
];
// a display more out of focus than this is left to the frames, which carry the real blur
const SOFT = 0.006;

export function startRoom(cam: HTMLCanvasElement, button: HTMLButtonElement) {
  const root = document.documentElement;
  const portrait = matchMedia("(max-width:760px),(max-aspect-ratio:1/1)");
  const calm = matchMedia("(prefers-reduced-motion:reduce)");
  const saving = !!(navigator as { connection?: { saveData?: boolean } })
    .connection?.saveData;
  const view = createView(cam);
  const off = new AbortController();
  const { signal } = off;

  const stops = Array.from(
    document.querySelectorAll<HTMLElement>("[data-shot]"),
    (el) => ({
      el,
      name: el.dataset.shot as Shot,
      text: el.querySelector("[data-text]")!,
      head: el.querySelector("[data-head]")!,
      rest: el.querySelector("[data-head]")!.parentElement!.lastElementChild,
      parts: Array.from(el.querySelectorAll("[data-head] ~ :last-child :is(li, p)")),
      shot: el.querySelector("[data-picture]")!,
      img: el.querySelector("[data-picture] img")!,
      tiny: new Image(),
    }),
  ) as Stop[];

  let dev: Device = "D";
  let W = 0;
  let V = 0;
  let trips: Trip[] = [];
  let stopped = false;
  const rooms: Partial<Record<Device, Model | null>> = {}; // null: on its way
  const screens: (WebGLTexture | null | undefined)[] = []; // null: on its way
  const moving = () => root.dataset.move !== undefined;
  const life = createLife(
    stops,
    () => ({ dev, W, V }),
    () => !stopped && !calm.matches && cam.style.visibility !== "visible",
  );

  // ---- frames: small files kept as blobs, only the ones near the camera are decoded
  const sets: Record<string, Frames> = {};
  const frames = (d: Device, n: number) =>
    (sets[d + n] ??= {
      n: SCENE[d].path[n].t.length,
      blobs: [],
      busy: new Set(),
      missing: new Set(),
      maps: new Map(),
      rough: new Map(),
      decoding: new Set(),
      sketching: new Set(),
      at: 0,
    });

  let readable = true; // false in a browser without AVIF: the stills carry every move

  // A weak device takes its time to unpack a picture. Only a few are asked for at once, so that what the camera
  // needs next never waits behind what it has already passed.
  let unpacking = 0;
  const full = () => unpacking > 3;
  function unpack(
    file: Blob | Promise<Blob>,
    keep: (bitmap: ImageBitmap) => boolean | void,
    fail: () => void,
    options?: ImageBitmapOptions,
  ) {
    unpacking++;
    Promise.resolve(file)
      .then((blob) => createImageBitmap(blob, options))
      .then((bitmap) => send(bitmap, () => keep(bitmap)), fail)
      .finally(() => unpacking--);
  }

  const picture = (trip: Trip, i: number, bitmap: ImageBitmap): Picture => ({
    texture: view!.texture(bitmap),
    cam: camera(trip, SCENE[dev].path[trip.n].t[i]),
    asp: SCENE[dev].stops.hero.asp,
  });

  // only the frames around the camera are held at full size
  function decode(trip: Trip, at: number) {
    const s = frames(dev, trip.n);
    s.at = at;
    s.maps.forEach((picture, k) => {
      if (Math.abs(k - at) <= 7) return;
      view!.drop(picture);
      s.maps.delete(k);
    });
    for (let gap = 0; gap <= 6; gap++)
      for (const i of [at + gap, at - gap]) {
        if (full()) return;
        if (!s.blobs[i] || s.maps.has(i) || s.decoding.has(i)) continue;
        s.decoding.add(i);
        unpack(
          s.blobs[i],
          (bitmap) => {
            s.decoding.delete(i);
            // the camera may have moved on, or the screen turned
            if (s !== sets[dev + trip.n] || Math.abs(i - s.at) > 7) return;
            s.maps.set(i, picture(trip, i, bitmap));
            return true;
          },
          () => {
            readable = false;
            s.decoding.delete(i);
          },
        );
      }
  }

  function sketch(trip: Trip) {
    const s = frames(dev, trip.n);
    for (let i = 4; i < s.n - 1; i += 4) {
      if (full()) return;
      if (!s.blobs[i] || s.rough.has(i) || s.sketching.has(i)) continue;
      s.sketching.add(i);
      unpack(
        s.blobs[i],
        (bitmap) => {
          s.sketching.delete(i);
          if (s !== sets[dev + trip.n]) return;
          s.rough.set(i, picture(trip, i, bitmap));
          return true;
        },
        () => {
          readable = false;
          s.sketching.delete(i);
        },
        { resizeWidth: dev === "D" ? 900 : 480, resizeQuality: "medium" },
      );
    }
  }

  // one picture per screen refresh: several at once would hold up the scroll
  const ready: [ImageBitmap, () => boolean | void][] = [];
  function send(bitmap: ImageBitmap, keep: () => boolean | void) {
    ready.push([bitmap, keep]);
    if (ready.length === 1) requestAnimationFrame(upload);
  }
  function upload() {
    for (let sent = false; ready.length && !sent; ready.shift()) {
      const [bitmap, keep] = ready[0];
      sent = !signal.aborted && !!keep();
      bitmap.close();
    }
    if (ready.length) requestAnimationFrame(upload);
    if (signal.aborted) return;
    prepare();
    draw();
  }

  // the sharp stills begin and end every move; a tiny copy until the file is here
  const stills = new Map<Stop, Picture>();
  const sharp = new Set<Stop>();
  function still(s: Stop): Picture | undefined {
    const keep = (im: TexImageSource) => {
      const had = stills.get(s);
      if (had) view!.drop(had);
      const { cam, asp } = SCENE[dev].stops[s.name];
      stills.set(s, { texture: view!.texture(im), cam, asp });
    };
    if (!sharp.has(s) && s.img.complete && s.img.naturalWidth) {
      sharp.add(s);
      const shown = dev;
      // from the file, not the element: that one is decoded while the scroll waits
      unpack(
        fetch(s.img.currentSrc, { signal }).then((r) => r.blob()),
        (bitmap) => {
          if (shown !== dev) return;
          keep(bitmap);
          return true;
        },
        () => {
          // the element has it all the same
          if (signal.aborted || shown !== dev) return;
          keep(s.img);
          draw();
        },
      );
    }
    if (!stills.has(s) && s.tiny.complete && s.tiny.naturalWidth) keep(s.tiny);
    return stills.get(s);
  }

  // textures of the nearest moves are ready before the camera leaves
  const away = (t: Trip) => Math.max(t.from - scrollY, scrollY - t.to, 0) / V;
  function prepare() {
    const near = [...trips].sort((a, b) => away(a) - away(b));
    for (const trip of near) if (away(trip) < 1) [trip.a, trip.b].forEach(still);
    near.forEach(sketch);
    for (const trip of near) {
      const s = frames(dev, trip.n);
      if (!away(trip)) continue; // the camera itself asks for these
      if (away(trip) < 1) decode(trip, scrollY <= trip.from ? 0 : s.n - 1);
      else if (s.maps.size) decode(trip, -99);
    }
  }

  // where the camera is at t: the curve through all points of the move, as in scripts/room/shots.py
  function camera({ a, b, n }: Trip, t: number): Cam {
    const { stops, path } = SCENE[dev];
    const from = [...stops[a.name].cam];
    from[5] -= from[4] * (stops[a.name].asp - stops.hero.asp); // the lower part of a tall still
    const points = [from, ...path[n].mid, stops[b.name].cam];
    const last = points.length - 1;
    const s = ease(t) * last;
    const share = points.map((_, i) =>
      points.reduce((m, _, j) => (j === i ? m : (m * (s - j)) / (i - j)), 1),
    );
    return from.map((_, k) =>
      points.reduce((sum, point, i) => sum + point[k] * share[i], 0),
    );
  }

  // the move the visitor is in or closest to comes first
  function nextFrame(): [Trip, number] | undefined {
    if (!readable) return;
    const near = [...trips].sort((a, b) => away(a) - away(b));
    for (const [reach, gaps] of AHEAD)
      for (const trip of near) {
        if (away(trip) >= reach) break;
        const s = frames(dev, trip.n);
        for (const gap of gaps)
          for (let i = gap; i < s.n - 1; i += gap)
            // the stills stand in for the first and the last
            if (!s.blobs[i] && !s.busy.has(i) && !s.missing.has(i))
              return [trip, i];
      }
  }

  let workers = 0;
  let pause = 0; // offline: scrolling tries again, but not before this time
  async function work() {
    workers++;
    for (let job; !signal.aborted && moving() && (job = nextFrame());) {
      const [{ n }, i] = job;
      const s = frames(dev, n);
      s.busy.add(i);
      try {
        const file = `${dev}-t${n + 1}-${String(i).padStart(3, "0")}.avif`;
        const r = await fetch(`${files}/${file}`, { signal });
        if (r.status === 404) {
          s.missing.add(i);
          continue;
        }
        if (!r.ok) throw r.status;
        s.blobs[i] = await r.blob();
        prepare();
        draw();
      } catch {
        pause = performance.now() + 3000;
        break;
      } finally {
        s.busy.delete(i);
      }
    }
    workers--;
  }
  function load() {
    if (document.readyState !== "complete") return;
    for (const s of stops)
      if (Math.abs(s.top - scrollY) < 2.5 * V) s.img.loading = "eager";
    const online = performance.now() > pause;
    if (online && rooms[dev] === undefined) {
      const d = dev;
      rooms[d] = null;
      fetch(`${files}/${d}-room.bin`, { signal })
        .then(async (r) => {
          if (!r.ok) return;
          rooms[d] = view!.model(await r.arrayBuffer());
          draw();
        })
        .catch(() => {
          delete rooms[d];
          pause = performance.now() + 3000;
        });
    }
    SCREENS.forEach(([name], k) => {
      // seen first in the move of the same number
      if (!online || screens[k] !== undefined) return;
      if (trips[k].from - scrollY > 2.5 * V) return;
      screens[k] = null;
      fetch(`${files}/${name}.webp`, { signal })
        .then(async (r) => {
          if (!r.ok) return;
          const bitmap = await createImageBitmap(await r.blob());
          screens[k] = view!.texture(bitmap, true);
          bitmap.close();
          draw();
        })
        .catch(() => {
          delete screens[k];
          pause = performance.now() + 3000;
        });
    });
    while (online && workers < 6 && nextFrame()) work();
    prepare();
  }

  // ---- geometry
  // the visitor's place, as a share of the way between two of these points
  let marks: number[] = [];
  let kept: { k: number; f: number } | undefined;
  const width = () => cam.clientWidth || innerWidth;
  const height = () => cam.clientHeight || innerHeight;
  function remember() {
    if (width() !== W || height() !== V) return; // resized, not measured yet
    const k = marks.findLastIndex((m) => m <= scrollY);
    if (k < 0) return;
    const room = marks[k + 1] - marks[k];
    kept = { k, f: room > 0 ? clamp((scrollY - marks[k]) / room) : 0 };
  }

  // enlarged text (a browser setting) can reach the objects
  const tooBig = () =>
    dev === "M" &&
    stops.some((s) => {
      s.el.removeAttribute("data-arriving"); // its words in their own place
      const end = s.head.getBoundingClientRect().bottom;
      const h = s.shot.offsetHeight;
      const w = Math.max(W, h / SCENE.M.stops[s.name].asp);
      const y = parseFloat(getComputedStyle(s.shot).getPropertyValue("--y"));
      const top = ((h - w * SCENE.M.stops[s.name].asp) * y) / 100;
      return (
        end - s.el.getBoundingClientRect().top > top + OBJECT[s.name] * w
      );
    });

  function forget() {
    for (const s of Object.values(sets)) {
      for (const held of [s.maps, s.rough]) {
        held.forEach((picture) => view!.drop(picture));
        held.clear();
      }
    }
    stills.forEach((picture) => view!.drop(picture));
    stills.clear();
    sharp.clear();
  }

  function measure() {
    const next = portrait.matches ? "M" : "D";
    if (next !== dev) forget();
    dev = next;
    W = width();
    V = height();
    delete root.dataset.big;
    root.toggleAttribute("data-big", tooBig());
    root.toggleAttribute(
      "data-move",
      !!view &&
        !view.lost() &&
        !calm.matches &&
        !saving &&
        root.dataset.big === undefined,
    );
    for (const s of stops) {
      const style = getComputedStyle(s.shot);
      s.top = s.el.getBoundingClientRect().top + scrollY;
      s.h = s.shot.offsetHeight;
      s.end = s.top + Math.max(0, Math.max(s.text.offsetHeight, s.h) - V);
      s.a = parseFloat(style.getPropertyValue("--y") || "50") / 100;
      s.tiny.src = style.backgroundImage.slice(5, -2);
    }
    trips = stops.slice(1).map((b, n) => ({
      a: stops[n],
      b,
      from: stops[n].end,
      to: b.top,
      n,
    }));
    marks = stops.flatMap((s) => [s.top, s.end]);
    marks.push(root.scrollHeight - V);
    if (kept) {
      const { k, f } = kept;
      const y = Math.ceil(mix(marks[k], marks[k + 1] ?? marks[k], f));
      if (Math.abs(y - scrollY) > 1) scrollTo(0, y);
    }
    const r = Math.min(devicePixelRatio || 1, 1.5);
    cam.width = Math.round(W * r);
    cam.height = Math.round(V * r);
    if (moving()) {
      load();
      tick();
    } else {
      // motion can end in the middle of a move: nothing it hid may stay hidden
      cam.style.visibility = "hidden";
      now = null;
      words();
    }
    life.reset();
  }

  // where the travel frames must sit to match a stop's still exactly
  function seat(s: Stop, leaving: boolean): Seat {
    const { asp } = SCENE[dev].stops[s.name];
    const w = Math.max(W, s.h / asp);
    const top = (leaving ? V - s.h : 0) + (s.h - w * asp) * s.a;
    return {
      w,
      y: leaving ? top + w * (asp - SCENE[dev].stops.hero.asp) : top,
    };
  }

  // portrait: words never cross a lit screen. The next heading waits at its final place above the device and
  // fades in there; the text left behind ends where the device begins.
  function words(trip?: Trip, c = 0, i = 0, f = 0, seen?: Seat) {
    for (const s of stops) {
      const arriving = dev === "M" && trip?.b === s;
      const edge =
        dev === "M" && trip?.a === s && seen
          ? SCENE[dev].path[trip.n].edge
          : undefined;
      s.el.toggleAttribute("data-arriving", arriving);
      s.el.toggleAttribute("data-leaving", !!edge);
      const shown = arriving ? smooth(0.74, 0.88, c) : 1;
      s.head.style.opacity = shown < 1 ? String(shown) : "";
      // still invisible: clicks belong to the links it covers

      // landscape: the monitor slides to where its words were, so they fade before it gets there
      // on the pane itself: inside a faded parent its glass would lose the room behind it
      (s.text.firstElementChild as HTMLElement).style.opacity =
        dev === "D" && trip?.a === s && s.name === "mac"
          ? String(1 - smooth(0.05, 0.16, c))
          : "";
      if (edge && seen) {
        const cut = seen.y + mix(edge[i], edge[i + 1], f) * seen.w;
        const above = Math.round(scrollY - s.top + cut - s.rest.offsetTop);
        s.text.style.setProperty("--cut", `${above}px`);
        // a paragraph fades as a whole before the edge of the pane dissolves: no line is ever cut
        for (const p of s.parts)
          p.style.opacity = s.rest.matches(":focus-within")
            ? ""
            : String(smooth(28, 72, p.offsetTop - above));
      } else for (const p of s.parts) p.style.opacity = "";
    }
  }

  let raf = 0;
  let last = 0;
  let now: { trip: Trip; p: number } | null = null;
  let before = 0; // the frame of the last refresh
  function draw() {
    if (!raf && !signal.aborted) raf = requestAnimationFrame(tick);
  }

  function tick(t = performance.now()) {
    raf = 0;
    if (!moving()) return;
    const y = scrollY;
    // stops sit at fractions of a pixel, the scroll position may not: within one pixel is there
    const trip = trips.find((p) => y > p.from + 1 && y < p.to - 1);
    if (!trip) {
      cam.style.visibility = "hidden";
      now = null;
      words();
      life.wake();
      return;
    }

    // a wheel moves in steps: let the camera catch up over ~0.1 s
    const goal = clamp((y - trip.from) / (trip.to - trip.from));
    const dt = Math.min(50, t - last);
    last = t;
    if (now?.trip !== trip || stopped || dev === "M") now = { trip, p: goal };
    else if (Math.abs(goal - now.p) < 0.0004) now.p = goal;
    else {
      // never far behind, and level with the scroll at both ends, where the stills take over
      const lag = Math.min(goal, 1 - goal) / 2;
      const p = mix(now.p, goal, 1 - Math.exp(-dt / 70));
      now.p = clamp(p, goal - lag, goal + lag);
    }
    if (now.p !== goal) draw();

    // every frame is one equal step of visible movement, so the pace is set in frames
    const s = frames(dev, trip.n);
    const { t: at } = SCENE[dev].path[trip.n];
    let step = smooth(0, 1, now.p) * (s.n - 1);
    let i = Math.min(s.n - 2, Math.floor(step));
    // full size only once the camera is slow enough for it to be seen
    if (Math.abs(step - before) < 1.5) decode(trip, Math.round(step));
    else draw();
    before = step;

    // the closest pictures behind and ahead; the stills stand at both ends
    let lo = 0;
    let hi = s.n - 1;
    for (const held of [s.maps, s.rough])
      held.forEach((_, k) => {
        if (k <= i) lo = Math.max(lo, k);
        else hi = Math.min(hi, k);
      });
    // a quick scroll is ahead of its pictures: one of them as it is, for two far ones leave shadows of each other.
    // When none will come (offline, no AVIF) the two still have to carry the whole way.
    if (hi - lo > 2 && readable && !s.missing.size && performance.now() > pause) {
      step = step - lo < hi - step ? lo : hi;
      i = Math.min(s.n - 2, step);
    }
    const c = mix(at[i], at[i + 1], step - i);
    const e = ease(c);
    const frame = (k: number) => s.maps.get(k) ?? s.rough.get(k);
    const a = lo ? frame(lo) : still(trip.a);
    const b = hi < s.n - 1 ? frame(hi) : still(trip.b);
    if (!a || !b) return; // not even a tiny still: the page shows its own
    const u = seat(trip.a, true);
    const v = seat(trip.b, false);
    const pos = { w: mix(u.w, v.w, e), y: mix(u.y, v.y, e) };
    const { soft } = SCENE[dev].path[trip.n];
    const lit = SCREENS.flatMap(([, round], k): Lit[] => {
      const texture = screens[k];
      if (!texture || !soft) return [];
      const haze = mix(soft[k][i], soft[k][i + 1], step - i);
      const share = 1 - smooth(SOFT, 2.5 * SOFT, haze);
      const blur = Math.log2(1 + Math.max(0, haze - SOFT) * pos.w);
      const corners = SCENE[dev].screens[k];
      return share ? [{ texture, corners, share, blur, round }] : [];
    });
    const paint = (cam: Cam, pair: [Picture, Picture], f: number, over = 1) =>
      view!.draw(
        cam,
        { ...pos, x: (W - pos.w) / 2 },
        pair,
        f,
        rooms[dev] ?? undefined,
        trip.b.name === "end", // the last stop has its own things on the desk
        [W, V],
        lit,
        over,
      );
    const from = camera(trip, at[lo]);
    const to = camera(trip, at[hi]);
    const apart =
      Math.abs(to[3] - from[3]) * (Math.PI / 180) >
        TURN * Math.min(from[4], to[4]) ||
      Math.hypot(...[0, 1, 2].map((k) => to[k] - from[k])) > MOVE;
    if (apart) {
      const over = smooth(0.3, 0.7, (step - lo) / (hi - lo));
      if (over < 1) paint(from, [a, a], 0);
      if (over > 0) paint(to, [b, b], 1, over);
    } else paint(camera(trip, c), [a, b], smooth(lo, hi, step));
    words(trip, c, i, step - i, pos);
    cam.style.visibility = "visible";
  }

  // ---- start, and everything that can change later
  const setMotion = () => {
    button.hidden = calm.matches;
    measure();
  };
  const on = (
    target: EventTarget,
    type: string,
    run: () => void,
    passive = false,
  ) => target.addEventListener(type, run, { signal, passive });

  on(button, "click", () => {
    stopped = !stopped;
    button.toggleAttribute("data-off", stopped);
    button.title = stopped ? "Play motion" : "Stop motion";
    button.setAttribute("aria-label", button.title);
    life.wake();
    draw();
  });
  on(calm, "change", setMotion);
  on(
    window,
    "scroll",
    () => {
      remember();
      draw();
      if (moving()) load();
      life.wake();
    },
    true,
  );
  // a link reached by keyboard between two stops: go to the stop, where words are fully visible on a calm background
  on(document, "focusin", () => {
    const link = document.activeElement!;
    const s = stops.find((s) => s.text.contains(link));
    if (!s || !moving() || !link.matches(":focus-visible")) return;
    const { top, bottom } = link.getBoundingClientRect();
    const at = clamp(
      (top + bottom) / 2 + scrollY - V / 2 - s.top,
      0,
      s.end - s.top,
    );
    const calmHere =
      scrollY >= s.top && scrollY <= s.end && top > 0 && bottom < innerHeight;
    if (!calmHere)
      scrollTo(0, Math.max(Math.ceil(s.top), Math.floor(s.top + at)));
  });
  on(window, "resize", measure);
  on(window, "load", measure);
  on(document, "visibilitychange", life.wake);
  on(cam, "webglcontextlost", measure); // from here on a column of still pictures
  for (const s of stops) on(s.img, "load", draw);
  const resized = new ResizeObserver(measure);
  resized.observe(document.body);
  for (const s of stops) resized.observe(s.head);
  setMotion();

  return () => {
    off.abort();
    resized.disconnect();
    cancelAnimationFrame(raf);
    life.stop();
    delete root.dataset.move;
    if (view) forget();
  };
}
