/* La mascotte animée : portage de l'application (Meal-App-mobile, mascot/MascotRig.kt et
   MascotMotion.kt, 25 décembre 2026). Mêmes points, mêmes temps, même ordre de dessin ; seulement
   la saveur d'origine, sans accessoire. Repère du dessin : 1024 × 1024.

   <canvas data-mascotte="happy"> : happy, sad, thinking, cooking, celebrating, running.
   window.Mascotte.etat(canvas, 'cooking') change d'état ; Mascotte.toucher(canvas) la fait sursauter.
   Attributs : data-joie="celebrating" (l'état joué un instant quand on la touche). */
(function () {
  'use strict';

  const INK = '#0A0A0A', CAKE = '#FDDB69', RIDGE = '#B38108', LIPS = '#FDB787', WATER = '#6FC8F7', STAR = '#FFDD33', WHITE = '#FFFFFF';
  const LINE = 13, PI = Math.PI, CHANGE = 0.3, POKE = 0.9;
  const { sin, cos, min, max, sqrt, atan2, acos } = Math;

  const BOX = {
    happy: [130, 100, 760, 825], sad: [130, 100, 760, 825], thinking: [130, 100, 760, 825],
    cooking: [120, -30, 800, 955], celebrating: [95, 60, 830, 865], running: [80, 26, 840, 909],
  };

  // ---------- le temps ----------
  const mod = (a, n) => ((a % n) + n) % n;
  const mix = (a, b, w) => a + (b - a) * w;
  const wave = (t, period) => sin(t / period * 2 * PI);
  const breath = (t, period, depth) => 1 + depth * wave(t, period);
  const twinkle = (t, period, shift) => 0.72 + 0.28 * wave(t + shift * period, period);
  /** Des valeurs clés (temps, valeur…) reliées en douceur ; constantes avant et après. */
  function keys(t, ...k) {
    if (t <= k[0]) return k[1];
    for (let i = 2; i < k.length; i += 2) if (t < k[i]) {
      const w = (t - k[i - 2]) / (k[i] - k[i - 2]);
      return mix(k[i - 1], k[i + 1], w * w * (3 - 2 * w));
    }
    return k[k.length - 1];
  }
  /** Une courbe lisse par tous les points (Catmull-Rom). */
  function smooth(p, closed) {
    const n = p.length / 2, spans = closed ? n : n - 1, out = [p[0], p[1]];
    const at = (k) => closed ? mod(k, n) : min(max(k, 0), n - 1);
    for (let s = 0; s < spans; s++) for (let axis = 0; axis < 2; axis++) {
      const v = (k) => p[at(k) * 2 + axis];
      out[2 + s * 6 + axis] = v(s) + (v(s + 1) - v(s - 1)) / 6;
      out[4 + s * 6 + axis] = v(s + 1) - (v(s + 2) - v(s)) / 6;
      out[6 + s * 6 + axis] = v(s + 1);
    }
    return out;
  }
  /** Une ligne brisée écrite en courbes. */
  function straight(p) {
    const out = [p[0], p[1]];
    for (let s = 0; s < p.length / 2 - 1; s++) for (let axis = 0; axis < 2; axis++) {
      const from = p[s * 2 + axis], to = p[s * 2 + 2 + axis];
      out[2 + s * 6 + axis] = mix(from, to, 1 / 3);
      out[4 + s * 6 + axis] = mix(from, to, 2 / 3);
      out[6 + s * 6 + axis] = to;
    }
    return out;
  }

  // ---------- le dessin, relevé sur les originaux ----------
  const BODY = smooth([
    532, 118, 555, 120, 576, 127, 597, 139, 617, 160, 634, 181, 642, 202, 652, 219,
    667, 218, 689, 217, 709, 220, 730, 226, 752, 239, 770, 259, 786, 275, 804, 296,
    812, 318, 813, 338, 815, 359, 811, 381, 804, 401, 798, 421, 789, 441, 781, 461,
    774, 481, 766, 501, 758, 521, 750, 541, 744, 561, 735, 582, 726, 601, 720, 621,
    713, 641, 707, 661, 697, 682, 691, 701, 684, 721, 675, 741, 670, 760, 663, 782,
    643, 803, 622, 809, 600, 813, 580, 812, 561, 813, 541, 817, 521, 821, 500, 822,
    480, 820, 460, 820, 440, 819, 419, 816, 399, 814, 379, 810, 357, 806, 335, 788,
    326, 767, 315, 746, 311, 726, 301, 706, 296, 686, 289, 667, 283, 645, 274, 627,
    266, 606, 259, 586, 254, 566, 245, 546, 241, 526, 232, 507, 225, 486, 219, 466,
    212, 446, 206, 425, 204, 404, 206, 383, 215, 360, 235, 342, 244, 325, 252, 304,
    263, 284, 273, 263, 289, 243, 309, 225, 329, 219, 350, 209, 373, 209, 394, 212,
    407, 212, 416, 194, 430, 173, 449, 152, 470, 136, 491, 128, 512, 123], true);
  const RIDGES = [
    [346, 300, 336, 360, 334, 420, 342, 480, 352, 540, 366, 600, 379, 660, 390, 720, 396, 750],
    [704, 315, 676, 375, 663, 435, 646, 495, 630, 555, 618, 615, 606, 675, 600, 735, 598, 750],
    [530, 225, 516, 285, 508, 345, 500, 405, 500, 448],
    [494, 632, 492, 692, 496, 755],
  ].map((p) => smooth(p, false));
  const MOUTH = {
    SMILE: [457, 522, 452, 513, 464, 512, 474, 516, 496, 524, 530, 522, 548, 515, 560, 512, 566, 520, 562, 530, 554, 556, 532, 563, 510, 563, 484, 563, 462, 548, 457, 522],
    LIPS: [434, 538, 434, 516, 464, 514, 496, 515, 532, 516, 562, 524, 562, 539, 562, 555, 532, 558, 496, 558, 464, 557, 434, 558, 434, 538],
    LAUGH: [421, 496, 470, 502, 530, 503, 582, 500, 584, 548, 548, 584, 501, 584, 454, 584, 420, 548, 421, 496],
    SAD: [456, 553, 450, 547, 462, 516, 501, 517, 538, 517, 552, 547, 547, 554, 541, 560, 520, 544, 500, 545, 480, 545, 464, 560, 456, 553],
  };
  const EYES = [419, 601], FINGERS = [-48, 0, 48], SLOTS = [-18, 0, 18], BLINKS = [1.4, 5.3, 5.6, 8.2];

  // Un bras : épaule, point qui le courbe, main, direction des doigts (degrés).
  const armTo = (a, b, w) => a.map((v, i) => mix(v, b[i], w));
  const moved = (a, dx, dy, turn = 0) => [a[0], a[1], a[2] + dx * 0.4, a[3] + dy * 0.4, a[4] + dx, a[5] + dy, a[6] + turn];
  const REST_L = [250, 572, 210, 588, 194, 636, 135], REST_R = [754, 564, 806, 584, 830, 624, 45];
  const DOWN_L = [266, 618, 238, 660, 238, 712, 92], DOWN_R = [728, 612, 756, 660, 762, 706, 88];
  const UP_L = [236, 520, 190, 460, 150, 400, -128], UP_R = [758, 535, 815, 468, 874, 402, -52];
  const WAVE_R = [754, 560, 834, 548, 862, 456, -72], CHIN_L = [314, 640, 352, 736, 437, 596, -42];

  // ---------- le crayon ----------
  class Pen {
    constructor(thick) { this.thick = thick; this.out = []; this.m = [1, 0, 0, 1, 0, 0]; }
    /** Dessine `block` déplacé, tourné et étiré autour de (px, py). */
    at(px, py, { dx = 0, dy = 0, degrees = 0, scaleX = 1, scaleY = 1 }, block) {
      const kept = this.m, [a, b, c, d, e, f] = kept, r = degrees * PI / 180;
      const na = cos(r) * scaleX, nb = sin(r) * scaleX, nc = -sin(r) * scaleY, nd = cos(r) * scaleY;
      const ne = px + dx - na * px - nc * py, nf = py + dy - nb * px - nd * py;
      this.m = [a * na + c * nb, b * na + d * nb, a * nc + c * nd, b * nc + d * nd, a * ne + c * nf + e, b * ne + d * nf + f];
      block();
      this.m = kept;
    }
    path(points, closed, width = LINE, stroke = INK, fill = null) {
      const [a, b, c, d, e, f] = this.m, p = new Array(points.length);
      for (let i = 0; i < points.length; i += 2) {
        p[i] = a * points[i] + c * points[i + 1] + e;
        p[i + 1] = b * points[i] + d * points[i + 1] + f;
      }
      this.out.push({ p, closed, width: width * this.thick, stroke, fill });
    }
    line(p, width = LINE, stroke = INK) { this.path(straight(p), false, width, stroke); }
    oval(cx, cy, rx, ry, width = 0, stroke = null, fill = INK) {
      const k = 0.5523;
      this.path([cx + rx, cy, cx + rx, cy + ry * k, cx + rx * k, cy + ry, cx, cy + ry,
        cx - rx * k, cy + ry, cx - rx, cy + ry * k, cx - rx, cy,
        cx - rx, cy - ry * k, cx - rx * k, cy - ry, cx, cy - ry,
        cx + rx * k, cy - ry, cx + rx, cy - ry * k, cx + rx, cy], true, width, stroke, fill);
    }
    arm([sx, sy, cx, cy, hx, hy, angle]) {
      this.path([sx, sy, mix(sx, cx, 0.66), mix(sy, cy, 0.66), mix(hx, cx, 0.66), mix(hy, cy, 0.66), hx, hy], false);
      for (const spread of FINGERS) {
        const r = (angle + spread) * PI / 180;
        this.line([hx, hy, hx + cos(r) * 38, hy + sin(r) * 38], 11);
      }
    }
    star(cx, cy, size, degrees) {
      if (size < 1) return;
      this.at(cx, cy, { degrees }, () => {
        const q = size * 0.3;
        this.path([cx, cy - size, cx + q * 0.5, cy - q, cx + q, cy - q * 0.5, cx + size, cy,
          cx + q, cy + q * 0.5, cx + q * 0.5, cy + q, cx, cy + size,
          cx - q * 0.5, cy + q, cx - q, cy + q * 0.5, cx - size, cy,
          cx - q, cy - q * 0.5, cx - q * 0.5, cy - q, cx, cy - size], true, 8, INK, STAR);
      });
    }
    cloud(cx, cy, s) {
      if (s < 0.08) return;
      this.at(cx, cy, { scaleX: s, scaleY: s }, () => {
        this.path([cx - 44, cy + 22, cx - 72, cy + 18, cx - 68, cy - 18, cx - 40, cy - 14,
          cx - 34, cy - 48, cx + 14, cy - 50, cx + 22, cy - 20,
          cx + 56, cy - 30, cx + 70, cy + 8, cx + 40, cy + 16,
          cx + 32, cy + 42, cx - 6, cy + 40, cx - 10, cy + 22,
          cx - 20, cy + 34, cx - 38, cy + 34, cx - 44, cy + 22], true, 9, INK, WHITE);
      });
    }
    cake() { this.path(BODY, true, LINE, INK, CAKE); for (const r of RIDGES) this.path(r, false, 11, RIDGE); }
    eyes(kind, dx, dy, open) {
      for (const cx of EYES) {
        if (kind === 'JOY') { this.path([cx - 25, 461, cx - 15, 438, cx + 15, 438, cx + 25, 461], false, 11); continue; }
        const drop = kind === 'DROOPY' ? 12 : 0, r = 11.5 * min(this.thick, 1.6);
        this.oval(cx + dx, 456 + drop + dy, r * mix(1.25, 1, open), max(r * open, 3.2 * min(this.thick, 1.6)));
        if (kind === 'DROOPY' && open > 0.5) {
          const out = cx < 500 ? -1 : 1;
          this.line([cx + dx + 13 * out, 463 + dy, cx + dx - 11 * out, 454 + dy], 7);
        }
      }
    }
    face(p, t, lookX, lookY, joy) {
      // le doigt l'emporte sur son regard à elle ; tout le visage suit un peu les yeux
      const follows = min(1, sqrt(lookX * lookX + lookY * lookY) * 2);
      const gx = mix(p.gazeX || 0, lookX, follows), gy = mix(p.gazeY || 0, lookY, follows);
      this.at(505, 490, { dx: 7 * gx, dy: 5 * gy, degrees: p.faceTilt || 0 }, () => {
        this.eyes(joy ? 'JOY' : p.eyes || 'DOTS', 11 * gx, 9 * gy, eyesOpen(t));
        this.path(MOUTH[joy && p.mouth !== 'LAUGH' ? 'SMILE' : p.mouth], true, 11, INK, LIPS);
      });
    }
    hat(sway, hop) {
      this.at(528, 125, { dy: 3 * hop, degrees: 2.4 * sway }, () => {
        this.path([466, 134, 466, 120, 466, 100, 466, 86, 425, 92, 408, 40, 446, 22,
          460, 15, 474, 17, 482, 22, 490, -20, 562, -22, 574, 16,
          614, 0, 642, 60, 612, 80, 604, 86, 596, 87, 590, 86,
          590, 100, 590, 120, 590, 134], true, LINE, INK, WHITE);
        this.line([498, 60, 506, 85], 9);
        this.line([562, 58, 553, 85], 9);
      });
    }
    spatula(stir, late) {
      const hx = 815 + 6 * stir, hy = 590 - 12 * stir;
      this.path([718, 590, 736, 622, 780, 632, hx, hy], false);
      this.at(hx, hy, { degrees: 24 + 13 * late }, () => {
        this.path(straight([hx - 9, hy + 42, hx - 9, hy - 80, hx + 9, hy - 80, hx + 9, hy + 42, hx - 9, hy + 42]), true, 9, INK, WHITE);
        this.path([hx - 28, hy - 80, hx - 42, hy - 84, hx - 44, hy - 96, hx - 43, hy - 108,
          hx - 42, hy - 130, hx - 42, hy - 140, hx - 41, hy - 152,
          hx - 40, hy - 168, hx - 32, hy - 172, hx - 20, hy - 172,
          hx - 6, hy - 173, hx + 6, hy - 173, hx + 20, hy - 172,
          hx + 32, hy - 172, hx + 40, hy - 168, hx + 41, hy - 152,
          hx + 42, hy - 140, hx + 42, hy - 130, hx + 43, hy - 108,
          hx + 44, hy - 96, hx + 42, hy - 84, hx + 28, hy - 80,
          hx + 10, hy - 78, hx - 10, hy - 78, hx - 28, hy - 80], true, 11, INK, WHITE);
        for (const dx of SLOTS) this.line([hx + dx, hy - 146, hx + dx, hy - 108], 8);
        this.oval(hx, hy - 9, 19, 9, 8, INK, WHITE);
        this.oval(hx, hy + 9, 17, 8, 8, INK, WHITE);
      });
    }
    /** Les deux hanches, portées par le corps (les pieds, eux, restent au sol). */
    static hips(x1, x2, options) {
      const pen = new Pen(1);
      pen.at(500, 815, options, () => pen.path([x1, 806, x2, 806], false));
      return pen.out[0].p;
    }
    standing(p, t, lookX, lookY, poke, squash) {
      const touched = pokeAt(poke), tall = (p.tall || 1) * squash * touched.tall, wide = 1 + (1 - tall) * 0.6;
      const lift = (p.lift || 0) + touched.lift, body = { degrees: p.lean || 0, scaleX: wide, scaleY: tall };
      if (p.around) p.around(this);
      this.at(0, 0, { dy: -lift }, () => {
        const h = Pen.hips(396, 598, body);
        this.line([h[0], h[1], 387, 901, 343, 905]);
        this.line([h[2], h[3], 606, 903, 650, 904]);
        this.at(500, 815, body, () => {
          if (!p.thinking) this.arm(p.armL);
          if (p.armR) this.arm(p.armR);
          if (p.behind) p.behind(this);
          this.cake();
          this.face(p, t, lookX, lookY, touched.joy);
          if (p.thinking) this.arm(p.armL);
          if (p.props) p.props(this);
        });
      });
    }
    /** La course, dessinée vers la gauche puis retournée ; un tour de jambes dure 0,62 s. */
    running(t, lookY, poke, squash) {
      const turn = t / 0.62 * 2 * PI, bob = cos(turn * 2), touched = pokeAt(poke);
      const tall = (1 + 0.022 * bob) * squash * touched.tall, wide = 1 + (1 - tall) * 0.6;
      this.at(510, 0, { dy: -touched.lift, scaleX: -1 }, () => {
        for (let i = 0; i < 2; i++) {
          const k = mod(t / 0.62 + i * 0.5, 1);
          this.cloud(735 + 130 * k, 890 - 40 * k, 0.95 * sin(PI * k));
        }
        const body = { dy: -54 - 13 * bob, degrees: -4.5 + 1.2 * sin(turn), scaleX: wide, scaleY: tall };
        const h = Pen.hips(425, 575, body);
        this.leg(h[2], h[3], turn + PI);
        this.leg(h[0], h[1], turn);
        this.at(500, 815, body, () => {
          const swing = sin(turn);
          this.arm([262, 606, 196 - 8 * swing, 640 - 22 * swing, 178 - 20 * swing, 566 - 46 * swing, -115 - 14 * swing]);
          this.arm([736, 590, 806 + 10 * swing, 556 + 8 * swing, 836 - 10 * swing, 618 + 40 * swing, 62 + 14 * swing]);
          this.cake();
          this.face({ mouth: 'LIPS', gazeX: -0.7 }, t, 0, lookY * 0.6, touched.joy);
        });
      });
    }
    leg(hx, hy, turn) {
      const raised = max(0, sin(turn)), fx = hx + 172 * cos(turn), fy = 908 - 88 * raised;
      const upper = 126, lower = 154, dx = fx - hx, dy = fy - hy, d = min(sqrt(dx * dx + dy * dy), upper + lower - 1);
      const bend = acos(min(1, max(-1, (upper * upper + d * d - lower * lower) / (2 * upper * d))));
      const knee = atan2(dy, dx) + bend, kx = hx + upper * cos(knee), ky = hy + upper * sin(knee);
      this.path([hx, hy, mix(hx, kx, 0.55), mix(hy, ky, 0.55), mix(hx, kx, 0.8), mix(hy, ky, 0.8), kx, ky,
        mix(kx, fx, 0.2), mix(ky, fy, 0.2), mix(kx, fx, 0.6), mix(ky, fy, 0.6), fx, fy], false);
      this.line([fx, fy, fx - 52, fy + 3 + 30 * raised * cos(turn)]);
    }
  }

  function pokeAt(poke) {
    if (!(poke >= 0 && poke <= POKE)) return { tall: 1, lift: 0, joy: false };
    return { tall: keys(poke, 0, 1, 0.1, 0.89, 0.26, 1.05, 0.42, 1, 0.54, 0.93, 0.74, 1.01, 0.9, 1),
      lift: 42 * keys(poke, 0.1, 0, 0.29, 1, 0.5, 0), joy: poke >= 0.06 && poke <= 0.86 };
  }
  /** Les yeux : 1 ouverts, 0 fermés. Quatre clignements en 11 s, dont un double. */
  function eyesOpen(t) {
    const loop = mod(t, 11);
    let open = 1;
    for (const at of BLINKS) { const k = (loop - at) / 0.17; if (k >= 0 && k <= 1) open = min(open, 1 - sin(PI * k)); }
    return open;
  }

  // ---------- les états au temps t ----------
  function poseOf(state, t) {
    const sway = wave(t, 5.2);
    if (state === 'sad') {
      const fall = mod(t, 3.6);
      return { mouth: 'SAD', eyes: 'DROOPY', armL: moved(DOWN_L, 3 * sway, 0), armR: moved(DOWN_R, 3 * sway, 0),
        lean: -1.2 + 0.9 * sway, tall: 0.985 + (breath(t, 4.6, 0.014) - 1), props: (pen) => {
          const grown = keys(fall, 0.2, 0, 1.0, 1, 2.5, 1, 2.9, 0), y = 505 + 130 * keys(fall, 1.2, 0, 2.9, 1);
          if (grown > 0.05) pen.at(604, y, { scaleX: grown, scaleY: grown }, () => pen.path([604, y, 612, y + 16, 620, y + 24, 619, y + 34,
            617, y + 50, 590, y + 50, 589, y + 34, 588, y + 24, 597, y + 16, 604, y], true, 8, INK, WATER));
        } };
    }
    if (state === 'thinking') {
      const loop = mod(t, 6.4), side = keys(loop, 2.6, 0, 3.1, 1, 5.8, 1, 6.4, 0);
      const tap = max(0, sin(loop * 2 * PI * 1.6)) * keys(loop, 0.2, 0, 0.5, 1, 1.7, 1, 2.1, 0);
      return { mouth: 'LIPS', armL: moved(CHIN_L, 0, 11 * tap, -8 * tap), armR: armTo(DOWN_R, REST_R, 0.5), thinking: true,
        lean: mix(-1.6, 2.2, side), tall: breath(t, 3.8, 0.013), faceTilt: mix(6, -3, side), gazeX: mix(-0.7, 0.8, side), gazeY: -0.8 };
    }
    if (state === 'cooking') {
      const beat = 0.9, stir = wave(t, 2 * beat), hop = wave(t, beat);
      return { mouth: 'LIPS', armL: moved(REST_L, 4 * stir, 8 * stir), armR: null, lean: 1.8 * stir, tall: 1 + 0.013 * hop,
        behind: (pen) => pen.hat(wave(t - 0.18, 2 * beat), wave(t - 0.1, beat)),
        props: (pen) => pen.spatula(stir, wave(t - 0.14, 2 * beat)) };
    }
    if (state === 'celebrating') {
      const loop = mod(t, 1.5), jump = keys(loop, 0.22, 0, 0.46, 1, 0.72, 0), swing = wave(t, 0.75);
      return { mouth: 'LAUGH', eyes: 'JOY', armL: moved(UP_L, -10 * swing, -12 * jump, -7 * swing), armR: moved(UP_R, -10 * swing, -12 * jump, -7 * swing),
        lean: 1.6 * wave(t, 3), lift: 34 * jump,
        tall: keys(loop, 0, 1, 0.2, 0.92, 0.36, 1.045, 0.56, 1.01, 0.74, 0.93, 0.98, 1.012, 1.2, 1),
        around: (pen) => {
          pen.star(172, 232, 52 * twinkle(t, 1.5, 0), 12 * wave(t, 3));
          pen.star(862, 208, 60 * twinkle(t, 1.5, 0.5), -12 * wave(t, 3));
          pen.star(272, 128, 34 * twinkle(t, 1.5, 0.75), 10 * wave(t, 2));
        } };
    }
    // happy : elle se balance, fait coucou, puis plisse les yeux de plaisir
    const loop = mod(t, 14), hello = keys(loop, 2.2, 0, 2.7, 1, 4.5, 1, 5.1, 0), joy = keys(loop, 8.6, 0, 8.9, 1, 10.1, 1, 10.5, 0);
    const shake = hello * sin((loop - 2.7) * 2 * PI * 1.7);
    return { mouth: 'SMILE', eyes: joy > 0.5 ? 'JOY' : 'DOTS', armL: moved(REST_L, -6 * joy, -26 * joy + 5 * sway),
      armR: armTo(moved(REST_R, 6 * joy, -26 * joy - 5 * sway), moved(WAVE_R, 22 * shake, 0, 16 * shake), hello),
      lean: 1.3 * sway - 1.6 * hello, tall: breath(t, 3.4, 0.016) + 0.02 * joy };
  }
  function paths(state, t, lookX, lookY, poke, squash, thick) {
    const pen = new Pen(thick);
    if (state === 'running') pen.running(t, lookY, poke, squash);
    else pen.standing(poseOf(state, t), t, lookX, lookY, poke, squash);
    return pen.out;
  }

  // ---------- une mascotte sur la page ----------
  const calme = matchMedia('(prefers-reduced-motion: reduce)');
  // Le choix de figer Madeleine est gardé sur cet appareil ; sans stockage (navigation privée), il vaut pour la page.
  const CLE_FIGEE = 'madeleine.figee';
  let figee = false;
  try { figee = localStorage.getItem(CLE_FIGEE) === '1'; } catch { /* stockage refusé */ }
  const immobile = () => calme.matches || figee;
  const toutes = new Map();
  let boucle = 0, pointeur = null;

  class Vivante {
    constructor(canvas, etat) {
      this.canvas = canvas; this.ctx = canvas.getContext('2d');
      this.state = this.before = BOX[etat] ? etat : 'happy';
      this.start = this.last = this.changedAt = this.pokedAt = NaN;
      this.lookX = this.lookY = 0; this.visible = false;
      new ResizeObserver(() => { this.taille(); this.dessiner(performance.now() / 1000); }).observe(canvas);
      new IntersectionObserver((vues) => { this.visible = vues[vues.length - 1].isIntersecting; lancer(); }, { rootMargin: '80px' }).observe(canvas);
      canvas.addEventListener('click', () => this.toucher());
      this.taille(); this.dessiner(performance.now() / 1000);
    }
    taille() {
      const r = min(devicePixelRatio || 1, 2);
      this.w = this.canvas.clientWidth; this.h = this.canvas.clientHeight; this.r = r;
      const W = Math.round(this.w * r), H = Math.round(this.h * r);
      if (this.canvas.width !== W || this.canvas.height !== H) { this.canvas.width = W; this.canvas.height = H; }
    }
    devenir(etat) {
      if (!BOX[etat] || etat === this.state) return;
      this.before = this.state; this.state = etat;
      this.changedAt = performance.now() / 1000;
      this.dessiner(this.changedAt); lancer();
    }
    toucher() {
      this.pokedAt = performance.now() / 1000;
      const joie = this.canvas.dataset.joie;
      if (joie && !this.retour && this.state !== joie) {
        const avant = this.state;
        this.devenir(joie);
        this.retour = setTimeout(() => { this.retour = 0; if (this.state === joie) this.devenir(avant); }, 3000);
      }
      lancer();
    }
    viser() {
      if (!pointeur) return [0, 0];
      const b = this.canvas.getBoundingClientRect();
      const dx = pointeur.x - (b.left + b.width / 2), dy = pointeur.y - (b.top + b.height * 0.45);
      const d = Math.hypot(dx, dy) || 1, force = min(1, d / 160);
      return [dx / d * force, dy / d * force];
    }
    dessiner(now) {
      const { ctx } = this;
      if (!this.w || !this.h) return;
      const fixe = immobile();
      if (isNaN(this.start)) this.start = now;
      const dt = isNaN(this.last) ? 0 : min(max(now - this.last, 0), 0.1);
      this.last = now;
      const [aimX, aimY] = fixe ? [0, 0] : this.viser(), step = 1 - Math.exp(-dt / 0.09);
      this.lookX += (aimX - this.lookX) * step; this.lookY += (aimY - this.lookY) * step;
      const change = fixe || isNaN(this.changedAt) ? CHANGE : now - this.changedAt;
      const squash = keys(change, 0, 1, CHANGE / 2, 0.86, CHANGE, 1), early = change < CHANGE / 2, w = keys(change, 0, 0, CHANGE, 1);
      const a = BOX[this.before], b = BOX[this.state], box = a.map((v, i) => mix(v, b[i], w));
      const unit = min(this.w / box[2], this.h / box[3]);
      const thick = min(max(1, 1.2 / (13 * max(unit, 0.001))), 1.9);
      const t = fixe ? (this.state === 'sad' ? 1.1 : 0) : now - this.start;
      const poke = fixe || isNaN(this.pokedAt) ? -1 : now - this.pokedAt;
      const k = unit * this.r;
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
      // les pieds posés en bas, au milieu
      ctx.setTransform(k, 0, 0, k, (this.canvas.width - box[2] * k) / 2 - box[0] * k, this.canvas.height - (box[1] + box[3]) * k);
      ctx.lineCap = ctx.lineJoin = 'round';
      for (const f of paths(early ? this.before : this.state, t, this.lookX, this.lookY, poke, squash, thick)) {
        ctx.beginPath(); ctx.moveTo(f.p[0], f.p[1]);
        for (let i = 2; i < f.p.length; i += 6) ctx.bezierCurveTo(f.p[i], f.p[i + 1], f.p[i + 2], f.p[i + 3], f.p[i + 4], f.p[i + 5]);
        if (f.closed) ctx.closePath();
        if (f.fill) { ctx.fillStyle = f.fill; ctx.fill(); }
        if (f.stroke && f.width) { ctx.strokeStyle = f.stroke; ctx.lineWidth = f.width; ctx.stroke(); }
      }
    }
  }

  // Une seule boucle, arrêtée quand aucune mascotte n'est à l'écran.
  function tour(ms) {
    boucle = 0;
    let une = false;
    for (const [canvas, m] of toutes) {
      if (!canvas.isConnected) { toutes.delete(canvas); continue; }
      if (m.visible) { m.dessiner(ms / 1000); une = true; }
    }
    if (une) lancer();
  }
  function lancer() { if (!boucle && !immobile() && !document.hidden) boucle = requestAnimationFrame(tour); }

  function monter(canvas, etat) {
    if (!toutes.has(canvas)) toutes.set(canvas, new Vivante(canvas, etat || canvas.dataset.mascotte || 'happy'));
    return toutes.get(canvas);
  }
  addEventListener('pointermove', (e) => { pointeur = { x: e.clientX, y: e.clientY }; }, { passive: true });
  document.documentElement.addEventListener('pointerleave', () => { pointeur = null; });
  document.addEventListener('visibilitychange', lancer);
  const redessiner = () => { for (const m of toutes.values()) m.dessiner(performance.now() / 1000); lancer(); };
  calme.addEventListener('change', redessiner);

  /** En pied de page : figer ou animer Madeleine (WCAG 2.2.2). Inutile quand l'appareil demande déjà moins de mouvement. */
  function boutonFiger() {
    const pied = document.querySelector('.pied-marque');
    if (!pied || calme.matches) return;
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'figer';
    const dire = () => { b.textContent = figee ? 'Animer la mascotte' : 'Figer la mascotte'; };
    b.addEventListener('click', () => {
      figee = !figee;
      try { localStorage.setItem(CLE_FIGEE, figee ? '1' : '0'); } catch { /* le choix vaut pour cette page */ }
      dire(); redessiner();
    });
    dire(); pied.append(b);
  }

  window.Mascotte = {
    monter,
    etat: (canvas, etat) => { if (canvas) monter(canvas).devenir(etat); },
    toucher: (canvas) => { if (canvas) monter(canvas).toucher(); },
  };
  const chercher = () => { document.querySelectorAll('canvas[data-mascotte]').forEach((c) => monter(c)); boutonFiger(); };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', chercher); else chercher();
})();
