// Draws the room between two pre-rendered frames. Each frame is projected, from the place it was taken, onto a light
// model of the room, and seen from where the camera is now: near and far things pass each other as they would in life.

export type Cam = number[]; // x, y, z, yaw in degrees, picture width at distance 1, slope of the picture's top edge
export type Picture = {
  texture: WebGLTexture;
  cam: Cam;
  asp: number;
  reach?: { of: Model; late: boolean; map: WebGLTexture }; // how far it saw in every direction
};
export type Model = {
  vao: WebGLVertexArrayObject | null;
  before: number; // triangles
  always: number;
  after: number;
};
export type Lit = {
  texture: WebGLTexture;
  corners: number[][]; // from the top left, clockwise, in metres
  share: number; // how much of it covers the frames
  blur: number; // mip levels
  round: number; // corner radius, in screen widths
};
export type Seat = { x: number; y: number; w: number }; // where the picture sits on screen

const VERTEX = `#version 300 es
layout(location = 0) in vec3 p;
uniform vec3 at[3]; // the camera now, then the two pictures
uniform vec4 lens[3]; // cos, sin, width, slope
uniform vec3 seat;
uniform vec2 screen, asp;
out vec3 a, b;
vec3 look(int i) {
  vec3 d = p / 7000. - at[i];
  float z = d.y * lens[i].x - d.x * lens[i].y;
  return vec3((d.x * lens[i].x + d.y * lens[i].y) / lens[i].z + .5 * z, (z * lens[i].w - d.z) / lens[i].z, z);
}
void main() {
  vec3 q = look(0);
  a = look(1); a.y /= asp.x;
  b = look(2); b.y /= asp.y;
  vec2 s = (seat.xy * q.z + seat.z * q.xy) / screen * 2. - q.z;
  gl_Position = vec4(s.x, -s.y, (q.z * 20.02 - .8) / 19.98, q.z);
}`;
const FRAGMENT = `#version 300 es
precision highp float;
in vec3 a, b;
uniform sampler2D left, right;
uniform highp sampler2DShadow leftReach, rightReach;
uniform float f;
uniform bool known;
out vec4 color;
// how far inside the picture a point lies, 0 at its edge
float depth(vec3 q, vec2 uv) {
  vec2 e = min(uv, 1. - uv);
  return q.z < .01 ? -1. : min(e.x, e.y);
}
// how much of the neighbourhood the picture saw; the rest stood behind something nearer
float saw(highp sampler2DShadow reach, vec2 uv, float z) {
  vec2 px = 2.2 / vec2(textureSize(reach, 0));
  float near = (40. - .8 / (z * .985)) / 39.96, sum = 0.;
  for (int i = 0; i < 4; i++)
    sum += texture(reach, vec3(vec2(uv.x, 1. - uv.y) + px * vec2(i % 2 * 2 - 1, i / 2 * 2 - 1), near));
  return .02 + sum * .245;
}
void main() {
  vec2 u = a.xy / a.z, v = b.xy / b.z;
  float d = depth(a, u), e = depth(b, v);
  // a picture has no say where it ends
  float m = (1. - f) * (smoothstep(0., .03, d) + 1e-4), n = f * (smoothstep(0., .03, e) + 1e-4);
  if (known) {
    m *= saw(leftReach, u, a.z);
    n *= saw(rightReach, v, b.z);
  }
  vec3 seen = (texture(left, u).rgb * m + texture(right, v).rgb * n) / (m + n);
  // beyond both pictures: a dim wall, never their last pixels pulled out into streaks
  float out_ = max(f < 1. ? d : -1., f > 0. ? e : -1.);
  color = vec4(mix(vec3(.15, .135, .11), seen, smoothstep(-.1, -.02, out_)), 1);
}`;

// A lit screen in the room: the exact picture on its plane, so its words stay readable while the camera moves.
const SCREEN_VERTEX = `#version 300 es
in vec3 p;
in vec2 st;
uniform vec3 at, seat;
uniform vec4 lens;
uniform vec2 screen;
out vec2 uv;
void main() {
  vec3 d = p - at;
  float z = d.y * lens.x - d.x * lens.y;
  vec3 q = vec3((d.x * lens.x + d.y * lens.y) / lens.z + .5 * z, (z * lens.w - d.z) / lens.z, z);
  vec2 s = (seat.xy * q.z + seat.z * q.xy) / screen * 2. - q.z;
  // a hair nearer than the glass it lies on
  gl_Position = vec4(s.x, -s.y, (q.z * .997 * 20.02 - .8) / 19.98, q.z);
  uv = st;
}`;
const SCREEN_FRAGMENT = `#version 300 es
precision highp float;
in vec2 uv;
uniform sampler2D left;
uniform float share, blur, round_, tall;
out vec4 color;
void main() {
  vec2 e = abs(uv - .5) * vec2(1, tall) - vec2(.5, .5 * tall) + round_;
  float d = length(max(e, 0.)) + min(max(e.x, e.y), 0.) - round_;
  color = vec4(texture(left, uv, blur).rgb, share * clamp(.5 - d / fwidth(d), 0., 1.));
}`;

// before the model arrives, and wherever it has a gap: the bare walls
const BOX = new Int16Array(
  [0, 1, 2, 3, 4, 5, 6, 7].flatMap((i) =>
    [i & 1 ? 2.8 : -4.3, i & 2 ? 3 : -3.4, i & 4 ? 2 : -0.75].map(
      (v) => v * 7000,
    ),
  ),
);
const WALLS = [
  0, 1, 3, 2, 4, 5, 7, 6, 0, 1, 5, 4, 2, 3, 7, 6, 0, 2, 6, 4, 1, 3, 7, 5,
];

export function createView(canvas: HTMLCanvasElement) {
  const gl = canvas.getContext("webgl2", { alpha: false });
  if (!gl) return;
  const link = (vertex: string, fragment: string) => {
    const program = gl.createProgram()!;
    for (const [type, source] of [
      [gl.VERTEX_SHADER, vertex],
      [gl.FRAGMENT_SHADER, fragment],
    ] as const) {
      const shader = gl.createShader(type)!;
      gl.shaderSource(shader, source);
      gl.compileShader(shader);
      gl.attachShader(program, shader);
    }
    gl.linkProgram(program);
    return gl.getProgramParameter(program, gl.LINK_STATUS) ? program : null;
  };
  const program = link(VERTEX, FRAGMENT);
  const glow = link(SCREEN_VERTEX, SCREEN_FRAGMENT);
  const measure = link(VERTEX, "#version 300 es\nvoid main() {}");
  if (!program || !glow || !measure) return;
  gl.useProgram(program);
  gl.enable(gl.DEPTH_TEST);
  const uniform = (name: string, of = program) =>
    gl.getUniformLocation(of, name);
  const at = uniform("at");
  const lens = uniform("lens");
  const seat = uniform("seat");
  const screen = uniform("screen");
  const asp = uniform("asp");
  const f = uniform("f");
  const known = uniform("known");
  ["left", "right", "leftReach", "rightReach"].forEach((name, i) =>
    gl.uniform1i(uniform(name), i),
  );

  function shape(points: Int16Array, faces: Uint16Array) {
    const vao = gl!.createVertexArray();
    gl!.bindVertexArray(vao);
    gl!.bindBuffer(gl!.ARRAY_BUFFER, gl!.createBuffer());
    gl!.bufferData(gl!.ARRAY_BUFFER, points, gl!.STATIC_DRAW);
    gl!.enableVertexAttribArray(0);
    gl!.vertexAttribPointer(0, 3, gl!.SHORT, false, 0, 0);
    gl!.bindBuffer(gl!.ELEMENT_ARRAY_BUFFER, gl!.createBuffer());
    gl!.bufferData(gl!.ELEMENT_ARRAY_BUFFER, faces, gl!.STATIC_DRAW);
    return vao;
  }
  const quads = [0, 1, 2, 3, 4, 5].flatMap((i) =>
    [0, 1, 2, 0, 2, 3].map((j) => WALLS[i * 4 + j]),
  );
  const box = shape(BOX, new Uint16Array(quads));

  const face = gl.createVertexArray();
  const corner = gl.createBuffer();
  gl.bindVertexArray(face);
  gl.bindBuffer(gl.ARRAY_BUFFER, corner);
  for (const [name, size, from] of [
    ["p", 3, 0],
    ["st", 2, 12],
  ] as const) {
    const a = gl.getAttribLocation(glow, name);
    gl.enableVertexAttribArray(a);
    gl.vertexAttribPointer(a, size, gl.FLOAT, false, 20, from);
  }
  const solid = ({ vao, before, always, after }: Model, late: boolean) => {
    gl.bindVertexArray(vao);
    gl.drawElements(
      gl.TRIANGLES,
      (always + (late ? after : before)) * 3,
      gl.UNSIGNED_SHORT,
      late ? before * 6 : 0,
    );
  };

  const side = gl.createFramebuffer();
  gl.bindFramebuffer(gl.FRAMEBUFFER, side);
  gl.drawBuffers([gl.NONE]);
  gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  // draws the room's depth from where the picture was taken, once
  function reach(picture: Picture, of: Model, late: boolean) {
    const { cam, asp, reach: had } = picture;
    if (had?.of === of && had.late === late) return had.map;
    if (had) gl!.deleteTexture(had.map);
    const map = gl!.createTexture()!;
    const w = asp > 1 ? 400 : 700;
    const h = Math.round(w * asp);
    gl!.activeTexture(gl!.TEXTURE2);
    gl!.bindTexture(gl!.TEXTURE_2D, map);
    gl!.texStorage2D(gl!.TEXTURE_2D, 1, gl!.DEPTH_COMPONENT24, w, h);
    for (const key of [gl!.TEXTURE_MIN_FILTER, gl!.TEXTURE_MAG_FILTER])
      gl!.texParameteri(gl!.TEXTURE_2D, key, gl!.LINEAR);
    gl!.texParameteri(
      gl!.TEXTURE_2D,
      gl!.TEXTURE_COMPARE_MODE,
      gl!.COMPARE_REF_TO_TEXTURE,
    );
    gl!.bindFramebuffer(gl!.FRAMEBUFFER, side);
    gl!.framebufferTexture2D(
      gl!.FRAMEBUFFER,
      gl!.DEPTH_ATTACHMENT,
      gl!.TEXTURE_2D,
      map,
      0,
    );
    gl!.useProgram(measure);
    gl!.viewport(0, 0, w, h);
    gl!.clear(gl!.DEPTH_BUFFER_BIT);
    const set = (name: string) => uniform(name, measure!);
    const turn = (cam[3] * Math.PI) / 180;
    gl!.uniform3fv(set("at"), cam.slice(0, 3));
    gl!.uniform4f(set("lens"), Math.cos(turn), Math.sin(turn), cam[4], cam[5]);
    gl!.uniform3f(set("seat"), 0, 0, 1);
    gl!.uniform2f(set("screen"), 1, asp);
    solid(of, late);
    gl!.bindFramebuffer(gl!.FRAMEBUFFER, null);
    picture.reach = { of, late, map };
    return map;
  }

  const fine = gl.getExtension("EXT_texture_filter_anisotropic");

  return {
    lost: () => gl.isContextLost(),
    /** The room's model, written by scripts/room/mesh.py: points, then triangles seen until the last move, always, only from it on. */
    model(file: ArrayBuffer): Model {
      const [n, before, always, after] = Array.from(
        new Uint32Array(file, 0, 4),
      );
      const start = 16 + n * 6 + (n % 2) * 2;
      const vao = shape(
        new Int16Array(file, 16, n * 3),
        new Uint16Array(file, start, (before + always + after) * 3),
      );
      return { vao, before, always, after };
    },
    texture(source: TexImageSource, smaller = false) {
      const texture = gl.createTexture()!;
      gl.activeTexture(gl.TEXTURE0);
      gl.bindTexture(gl.TEXTURE_2D, texture);
      gl.texImage2D(
        gl.TEXTURE_2D,
        0,
        gl.RGB8,
        gl.RGB,
        gl.UNSIGNED_BYTE,
        source,
      );
      for (const [key, value] of [
        [gl.TEXTURE_MIN_FILTER, gl.LINEAR],
        [gl.TEXTURE_MAG_FILTER, gl.LINEAR],
        [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE],
        [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE],
      ])
        gl.texParameteri(gl.TEXTURE_2D, key, value);
      if (smaller) {
        gl.generateMipmap(gl.TEXTURE_2D);
        gl.texParameteri(
          gl.TEXTURE_2D,
          gl.TEXTURE_MIN_FILTER,
          gl.LINEAR_MIPMAP_LINEAR,
        );
        if (fine)
          gl.texParameteri(gl.TEXTURE_2D, fine.TEXTURE_MAX_ANISOTROPY_EXT, 4);
      }
      return texture;
    },
    drop(picture: Picture) {
      gl.deleteTexture(picture.texture);
      if (picture.reach) gl.deleteTexture(picture.reach.map);
    },
    /** The room seen from `cam`, coloured by two pictures; `share` is the second one's weight, `over` lays it on what is already drawn, `lit` are the sharp screens. */
    draw(
      cam: Cam,
      { x, y, w }: Seat,
      [a, b]: [Picture, Picture],
      share: number,
      room: Model | undefined,
      late: boolean,
      [W, V]: [number, number],
      lit: Lit[],
      over = 1,
    ) {
      const maps = room && [a, b].map((picture) => reach(picture, room, late));
      gl.useProgram(program);
      gl.uniform1i(known, maps ? 1 : 0);
      maps?.forEach((map, i) => {
        gl.activeTexture(gl.TEXTURE2 + i);
        gl.bindTexture(gl.TEXTURE_2D, map);
      });
      gl.viewport(0, 0, canvas.width, canvas.height);
      gl.clearColor(0.043, 0.063, 0.09, 1);
      gl.clear(gl.DEPTH_BUFFER_BIT | (over < 1 ? 0 : gl.COLOR_BUFFER_BIT));
      if (over < 1) {
        gl.enable(gl.BLEND);
        gl.blendColor(0, 0, 0, over);
        gl.blendFunc(gl.CONSTANT_ALPHA, gl.ONE_MINUS_CONSTANT_ALPHA);
      } else gl.disable(gl.BLEND);
      const cams = [cam, a.cam, b.cam];
      gl.uniform3fv(
        at,
        cams.flatMap((c) => c.slice(0, 3)),
      );
      gl.uniform4fv(
        lens,
        cams.flatMap(([, , , yaw, width, slope]) => {
          const angle = (yaw * Math.PI) / 180;
          return [Math.cos(angle), Math.sin(angle), width, slope];
        }),
      );
      gl.uniform3f(seat, x, y, w);
      gl.uniform2f(screen, W, V);
      gl.uniform2f(asp, a.asp, b.asp);
      gl.uniform1f(f, share);
      [a, b].forEach((picture, i) => {
        gl.activeTexture(gl.TEXTURE0 + i);
        gl.bindTexture(gl.TEXTURE_2D, picture.texture);
      });
      const paint = () => {
        gl.bindVertexArray(box);
        gl.drawElements(gl.TRIANGLES, 36, gl.UNSIGNED_SHORT, 0);
        if (room) solid(room, late);
      };
      if (over < 1) {
        // depth first, so that hidden walls do not shine through
        gl.colorMask(false, false, false, false);
        paint();
        gl.colorMask(true, true, true, true);
        gl.depthFunc(gl.EQUAL);
      }
      paint();
      gl.depthFunc(gl.LESS);

      if (!lit.length) return;
      gl.useProgram(glow);
      gl.bindVertexArray(face);
      gl.bindBuffer(gl.ARRAY_BUFFER, corner);
      gl.activeTexture(gl.TEXTURE0);
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
      const set = (name: string) => uniform(name, glow);
      const turn = (cam[3] * Math.PI) / 180;
      gl.uniform3fv(set("at"), cam.slice(0, 3));
      gl.uniform4f(set("lens"), Math.cos(turn), Math.sin(turn), cam[4], cam[5]);
      gl.uniform3f(set("seat"), x, y, w);
      gl.uniform2f(set("screen"), W, V);
      for (const { texture, corners: c, share, blur, round } of lit) {
        const long = (i: number, j: number) =>
          Math.hypot(...c[i].map((v, k) => v - c[j][k]));
        gl.bindTexture(gl.TEXTURE_2D, texture);
        gl.bufferData(
          gl.ARRAY_BUFFER,
          new Float32Array([
            ...[...c[0], 0, 0, ...c[1], 1, 0],
            ...[...c[3], 0, 1, ...c[2], 1, 1],
          ]),
          gl.DYNAMIC_DRAW,
        );
        gl.uniform1f(set("share"), share * over);
        gl.uniform1f(set("blur"), blur);
        gl.uniform1f(set("round_"), round);
        gl.uniform1f(set("tall"), long(0, 3) / long(0, 1));
        gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      }
    },
  };
}
export type View = NonNullable<ReturnType<typeof createView>>;
