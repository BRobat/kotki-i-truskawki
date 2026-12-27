// Miejsca wakacyjne. Każde ma teren (ground), wodę (water), przeszkody i własne atrakcje.
// Współrzędne x, z są lokalne: środek miejsca to 0, 0. Modele: blender/build_travel.py.
window.TRAVEL = ({ THREE, model, put, X, p, rnd, burst, wave, toast, tone, sfx, fly, tag, say }) => {
  const NONE = -1000; // brak wody

  function heights(name, step) { // wysokości odczytane prosto z siatki zrobionej w Blenderze
    const a = model[name].geometry.attributes.position, box = new THREE.Box3().setFromBufferAttribute(a);
    const { x: x0, z: z0 } = box.min, nx = Math.round((box.max.x - x0) / step) + 1, nz = Math.round((box.max.z - z0) / step) + 1;
    const H = new Float32Array(nx * nz);
    for (let i = 0; i < a.count; i++) H[Math.round((a.getX(i) - x0) / step) + nx * Math.round((a.getZ(i) - z0) / step)] = a.getY(i);
    return (x, z) => {
      const u = Math.max(0, Math.min(nx - 1.001, (x - x0) / step)), v = Math.max(0, Math.min(nz - 1.001, (z - z0) / step));
      const i = Math.floor(u), j = Math.floor(v), s = u - i, t = v - j, k = i + nx * j;
      return (H[k] * (1 - s) + H[k + 1] * s) * (1 - t) + (H[k + nx] * (1 - s) + H[k + nx + 1] * s) * t;
    };
  }
  const seeded = q => () => (q = q * 16807 % 2147483647) / 2147483647;
  const basic = o => { o.traverse(m => { if (m.isMesh) { m.castShadow = false; m.material = new THREE.MeshBasicMaterial({ vertexColors: true }); } }); return o; };
  const noShadow = o => { o.traverse(m => m.castShadow = false); return o; };

  // stawianie rzeczy na terenie; r = promień przeszkody
  const placer = P => (name, x, z, s = 1, rot = 0, r = 0, dy = 0) => {
    if (r) P.solids.push([x, z, r * s]);
    return put(name, X + x, z, s, rot, P.ground(x, z) + dy);
  };
  function sprinkle(P, seed, list, n, area, ok, r = .45) {
    const rr = seeded(seed), at = placer(P); let made = 0;
    for (let t = 0; made < n && t < n * 25; t++) {
      const x = area[0] + rr() * (area[1] - area[0]), z = area[2] + rr() * (area[3] - area[2]);
      if (!ok(x, z, P.ground(x, z)) || P.solids.some(s => Math.hypot(x - s[0], z - s[1]) < s[2] + r + 1.1)) continue;
      at(list[Math.floor(rr() * list.length)], x, z, .85 + rr() * .5, rr() * 6, r); made++;
    }
  }
  const box = (x0, x1, z0, z1) => o => { o.x = Math.max(x0, Math.min(x1, o.x)); o.z = Math.max(z0, Math.min(z1, o.z)); };
  const disc = R => o => { const d = Math.hypot(o.x, o.z); if (d > R) { o.x *= R / d; o.z *= R / d; } };

  // zwierzaki spacerujące wokół swojego miejsca
  function critters(P, name, spots, { speed = .8, s = 1, hop = .12, sideways = false, flee = 0 }) {
    const list = spots.map(([x, z], i) => ({ o: put(name, X + x, z, s), hx: x, hz: z, x, z, dir: i * 2, want: i * 2, turn: 0, t: i }));
    return dt => list.forEach(c => {
      if ((c.turn -= dt) < 0) { c.turn = rnd(1.5, 4); c.want = Math.hypot(c.x - c.hx, c.z - c.hz) > 3 ? Math.atan2(c.hx - c.x, c.hz - c.z) : rnd(0, 6.28); c.go = Math.random() < .65; }
      let v = c.go ? speed : 0; const dx = c.x - (p.x - X), dz = c.z - p.z, d = Math.hypot(dx, dz);
      if (d < flee) { c.want = Math.atan2(dx, dz); c.dir = c.want; v = speed * 3.2; }
      c.dir += Math.atan2(Math.sin(c.want - c.dir), Math.cos(c.want - c.dir)) * Math.min(1, dt * 3);
      const nx = c.x + Math.sin(c.dir) * v * dt, nz = c.z + Math.cos(c.dir) * v * dt, y = P.ground(nx, nz);
      if (y > P.water(nx, nz) + .1 && Math.abs(y - P.ground(c.x, c.z)) < .3) { c.x = nx; c.z = nz; } else c.turn = 0;
      c.t += dt * (v ? 9 : 2);
      c.o.position.set(X + c.x, P.ground(c.x, c.z) + (v ? Math.abs(Math.sin(c.t)) * hop : 0), c.z); c.o.rotation.y = c.dir + (sideways ? Math.PI / 2 : 0);
    });
  }
  const flicker = (f, now) => f.scale.set(1, 1 + Math.sin(now * 11) * .1 + Math.sin(now * 17) * .07, 1);

  // ------------------------------------------------ góry latem
  const gory = {
    name: 'W góry', title: 'Wakacje w górach!', go: 'Na szlak!', tip: 'Idź ścieżką na sam szczyt. Czeka tam flaga!',
    wear: ['HatHike'], start: { x: 1.6, z: 7, dir: .15 }, plane: [-9.5, 6, .7], zoom: 1.12, solids: [], decks: [], bound: box(-26, 26, -31, 13),
    build() {
      this.ground = heights('GroundMount', .8);
      this.water = (x, z) => Math.hypot(x - 11, z - 3) < 5.6 ? -.3 : NONE;
      const at = placer(this), trail = z => 2.6 * Math.sin(z * .42);
      put('GroundMount', X, 0); noShadow(put('LakeWater', X + 11, 3));
      for (const [x, z, s] of [[-46, -62, 1.5], [-12, -72, 1.9], [26, -66, 1.7], [58, -52, 1.5], [-68, -34, 1.4], [74, -24, 1.3]]) noShadow(put('Peak', X + x, z, s, x, -6));
      at('Tent', -4.6, 3, 1, .3, 1.5); at('Campfire', -2, 5.4, 1, 0, .6); this.fire = basic(at('CampFlame', -2, 5.4)); at('Signpost', 3.4, 4.6, 1, -.2, .2);
      this.flag = at('Flag', 0, -20.4, 1.1, 0, .25);
      const free = (x, z, y) => Math.abs(x - trail(z)) > 2.4 && Math.hypot(x - 11, z - 3) > 6 && y < 6.5 && y > 0 && !(z > 2 && Math.abs(x) < 7) && Math.hypot(x + 9.5, z - 6) > 4;
      sprinkle(this, 5, ['Pine', 'Pine', 'Tree'], 46, [-32, 32, -30, 12], free);
      sprinkle(this, 9, ['Rock'], 14, [-24, 24, -28, 11], (x, z) => free(x, z, 1));
      sprinkle(this, 13, ['FlowerWhite', 'FlowerPink', 'FlowerBlue', 'Mushroom'], 60, [-18, 20, -14, 12], (x, z) => Math.hypot(x - 11, z - 3) > 5, 0);
      this.sheep = critters(this, 'Sheep', [[-9, -1], [-12, 1], [7, -6], [-6, -5]], { speed: .9, flee: 1.3 });
      this.won = false;
    },
    enter() { this.won = false; },
    update(dt, now, live) {
      flicker(this.fire, now); this.sheep(dt); this.flag.rotation.y = Math.sin(now * 1.6) * .16;
      if (live && !this.won && Math.hypot(p.x - X, p.z + 20) < 2.2) {
        this.won = true; sfx.end(); toast('Szczyt zdobyty! Brawo, kotku!');
        for (const a of [-1, 0, 1]) burst(X + a * 1.2, p.y + 1.6, -20, ['#e3223a', '#ffd046', '#5cb04a'], 22, 5);
      }
    },
  };

  // ------------------------------------------------ rzeka
  const bed = x => -5 + 2.2 * Math.sin(x * .16);
  const rzeka = {
    name: 'Nad rzekę', title: 'Wakacje nad rzeką!', go: 'Nad wodę!', tip: 'Skocz z pomostu do wody! Uważaj, rzeka ma prąd.',
    wear: ['HatStraw'], start: { x: .6, z: 4.4, dir: .15 }, plane: [-9.5, 6.5, .7], solids: [], bound: box(-27, 27, -15, 13),
    decks: [[-1, 1, -4.1, .6, .42], ...[3.1, 1.05, -1.05, -3.1].map(d => { const x = 9, z = bed(9) + d; return [x - .62, x + .62, z - .62, z + .62, .05]; })],
    build() {
      this.ground = heights('GroundRiver', 1);
      this.water = (x, z) => Math.abs(z - bed(x)) < 5.3 ? -.25 : NONE;
      const at = placer(this);
      put('GroundRiver', X, 0); this.surface = noShadow(put('RiverWater', X, 0)); put('Pier', X, -1.75);
      for (const [x0, x1, z0, z1] of this.decks.slice(1)) put('StepStone', X + (x0 + x1) / 2, (z0 + z1) / 2, 1, z0);
      for (const [x, z, s] of [[-40, -62, 1], [-8, -70, 1.3], [30, -64, 1.1], [62, -56, 1]]) noShadow(put('Peak', X + x, z, s, x, -8));
      at('HouseBlue', -6, -13, 1, .25, 2.1); at('Tent', 5.8, 5, 1, -.4, 1.5); at('Canoe', -5.2, 2.6, 1, 1.2, 1); at('Campfire', 3.2, 7, 1, 0, .6); this.fire = basic(at('CampFlame', 3.2, 7));
      const free = (x, z, y) => Math.abs(z - bed(x)) > 6.4 && y > 0 && !(z > 0 && Math.abs(x) < 8) && Math.hypot(x + 9.5, z - 6.5) > 4 && Math.hypot(x + 6, z + 13) > 4;
      sprinkle(this, 7, ['Tree', 'Tree', 'Pine'], 58, [-36, 36, -30, 12], free);
      sprinkle(this, 11, ['Reed'], 34, [-30, 30, -12, 3], (x, z) => { const d = Math.abs(z - bed(x)); return d > 4.1 && d < 5.4 && Math.abs(x) > 2.4 && Math.abs(x - 9) > 1.8; }, 0);
      sprinkle(this, 15, ['FlowerWhite', 'FlowerPink', 'FlowerBlue', 'Bush'], 50, [-22, 22, -14, 12], (x, z) => Math.abs(z - bed(x)) > 5.8 && !(Math.abs(x) < 4 && z > 0), 0);
      this.ducks = [0, 1, 2, 3].map(i => ({ o: put('Duck', X, 0, 1.15), x: -20 + i * 11, off: [1.8, -2, .6, -1][i], t: i }));
      this.fish = Array.from({ length: 2 }, (_, i) => ({ o: put('Fish', X, 0, 1.1), t: -i * 2, x: 0, z: 0 }));
      this.streaks = Array.from({ length: 26 }, (_, i) => { // smugi pokazujące prąd
        const m = new THREE.Mesh(new THREE.PlaneGeometry(1, .07).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#ffffff', transparent: true, opacity: .6, depthWrite: false }));
        this.group.add(m); return { m, x: rnd(-30, 30), off: rnd(-4, 4), v: rnd(1.6, 2.6), l: rnd(.6, 1.8) };
      });
    },
    drift(o, k, dt) { o.x += 1.9 * k * dt; o.z += 1.9 * .352 * Math.cos(o.x * .16) * k * dt; },
    update(dt, now) {
      flicker(this.fire, now);
      for (const s of this.streaks) {
        s.x += s.v * dt; if (s.x > 30) s.x = -30;
        s.m.position.set(X + s.x, -.235, bed(s.x) + s.off); s.m.rotation.y = -Math.atan(.352 * Math.cos(s.x * .16)); s.m.scale.x = s.l;
      }
      for (const d of this.ducks) {
        d.x += .75 * dt; if (d.x > 30) d.x = -30; d.t += dt;
        d.o.position.set(X + d.x, -.27 + Math.sin(d.t * 2.4) * .025, bed(d.x) + d.off + Math.sin(d.t * .5) * .5); d.o.rotation.set(0, Math.PI / 2 - .352 * Math.cos(d.x * .16), Math.sin(d.t * 2) * .06);
      }
      for (const f of this.fish) { // rybki wyskakujące z wody
        f.t += dt; const k = f.t / .95;
        if (k > 1) { if (f.up) wave(X + f.x + 1.3, f.z, .8, -.25); f.up = false; f.o.visible = false; f.t = -rnd(1, 4); f.x = Math.max(-24, Math.min(24, p.x - X + rnd(-7, 7))); f.z = bed(f.x) + rnd(-2.6, 2.6); continue; }
        if (k < 0) continue;
        if (!f.up) { f.up = true; f.o.visible = true; wave(X + f.x, f.z, .8, -.25); }
        f.o.position.set(X + f.x + k * 1.3, -.4 + Math.sin(k * Math.PI) * 1.25, f.z); f.o.rotation.set(0, Math.PI / 2, 0); f.o.rotateX(-Math.cos(k * Math.PI) * 1.1);
      }
    },
  };

  // ------------------------------------------------ tropikalna wyspa
  const tropiki = {
    name: 'Tropikalna wyspa', title: 'Tropikalne wakacje!', go: 'Na wyspę!', tip: 'Wdrap się na wulkan albo popływaj w lagunie!',
    wear: ['Shades', 'Lei'], start: { x: 0, z: 9.5, dir: .15 }, plane: [-9.5, 7.5, .8], zoom: 1.05, solids: [], decks: [], bound: disc(25),
    build() {
      this.ground = heights('GroundTrop', .65); this.water = () => -.12;
      const at = placer(this);
      put('GroundTrop', X, 0); noShadow(put('Sea', X, 0)); this.lava = basic(put('Lava', X, -9, 1, 0, this.ground(0, -9) + .35));
      at('TikiHut', -5, 2.2, 1, .45, 1.9); at('Totem', 3, 4.6, 1, -.2, .45); at('Totem', -3.4, 6.6, .8, .3, .45); at('Chest', 12, -3, 1, -.7, .7);
      const dry = (x, z, y) => y > .28 && Math.hypot(x, z + 9) > 7.6 && Math.hypot(x - 7.5, z - 5.5) > 4 && Math.hypot(x, z - 9) > 3.2 && Math.hypot(x + 9.5, z - 7.5) > 4 && Math.hypot(x + 5, z - 2.2) > 3.4;
      sprinkle(this, 17, ['PalmA', 'PalmB'], 26, [-15, 15, -15, 13], dry, .3);
      sprinkle(this, 23, ['Bush', 'FlowerPink', 'FlowerWhite', 'Bush'], 34, [-13, 13, -14, 10], (x, z, y) => dry(x, z, y), 0);
      this.crabs = critters(this, 'Crab', [[4, 11], [-6, 11.5], [12, 2], [-13, 1], [9, 10]], { speed: 1.1, hop: .04, sideways: true, flee: 1.8 });
      this.birds = [0, 1, 2].map(i => { const o = put('Parrot', X, 0, 1.5); return { o, l: o.getObjectByName('ParrotWingL'), r: o.getObjectByName('ParrotWingR'), a: i * 2.1, R: 7 + i * 3, y: 6 + i * 1.3 }; });
      this.smoke = Array.from({ length: 6 }, (_, i) => ({ o: noShadow(put('Cloud', X, -9, .3)), t: i / 6 }));
      this.won = false;
    },
    enter() { this.won = false; },
    update(dt, now, live) {
      this.crabs(dt);
      this.lava.scale.setScalar(1 + Math.sin(now * 2.2) * .06); this.lava.rotation.y = now * .15;
      for (const b of this.birds) {
        b.a += dt * 5 / b.R; const f = Math.sin(now * 9 + b.R) * .7;
        b.o.position.set(X + Math.cos(b.a) * b.R, b.y + Math.sin(now + b.R) * .5, Math.sin(b.a) * b.R); b.o.rotation.y = -b.a; b.l.rotation.z = -f; b.r.rotation.z = f;
      }
      for (const s of this.smoke) {
        s.t = (s.t + dt * .13) % 1; s.o.position.set(X + s.t * 2.4 + Math.sin(s.t * 9) * .3, 7.6 + s.t * 6.5, -9); s.o.scale.setScalar(.12 + Math.sin(s.t * Math.PI) * .55);
      }
      const d = Math.hypot(p.x - X, p.z + 9);
      if (live && !this.won && d < 3.5) {
        this.won = true; sfx.end(); toast('Kot obudził wulkan! Na szczęście wypluwa tylko truskawki.');
        for (let i = 0; i < 5; i++) setTimeout(() => { burst(X, 8, -9, ['#e3223a', '#ff8a2a', '#ffd046'], 26, 6.5); tone(90, 50, .35, 'sawtooth', .08); }, i * 260);
      }
    },
  };

  // ------------------------------------------------ narty
  const GATES = Array.from({ length: 15 }, (_, i) => ({ x: Math.sin(i * 1.35 + .4) * 5.2, z: -24 - i * 15.6 })), META = -262;
  const narty = {
    name: 'Na narty', title: 'Zimowe wakacje!', go: 'Na stok!', tip: 'Skręcaj w lewo i prawo, przejeżdżaj między chorągiewkami. Skok w locie to salto!',
    wear: ['HatSki', 'Scarf', 'Skis'], start: { x: 0, z: 1, dir: .2 }, plane: [-8.5, 4.5, .8], winter: true, ski: true, solids: [], decks: [], bound: box(-11.5, 11.5, META - 14, 5),
    build() {
      this.ground = heights('GroundSki', 1); this.water = () => NONE;
      const at = placer(this);
      put('GroundSki', X, 0); at('SkiCable', 0, 0, 1, 0, 0, -this.ground(0, 0));
      for (let z = -4; z > -262; z -= 32) at('LiftPole', -14.5, z);
      this.chairs = Array.from({ length: 14 }, (_, i) => ({ o: noShadow(put('LiftChair', X, 0)), t: i / 14 }));
      at('HouseBlue', 7.5, 3.5, 1, -.5, 2.1); at('Snowman', -4, 2, 1, .5, .55); at('Finish', 0, META);
      for (const s of [-6, 6]) this.solids.push([s, META, .3]);
      for (const g of GATES) g.flags = [-1, 1].map(s => at(s < 0 ? 'GateRed' : 'GateBlue', g.x + s * 1.9, g.z, 1, s < 0 ? Math.PI : 0));
      for (const [x, z] of [[-7, -44], [8, -86], [-8, -118], [7, -141], [-7, -196], [8, -226]]) at('Snowman', x, z, .9, 0, .55);
      const rr = seeded(31);
      for (let z = 6; z > -286; z -= 3.1) for (const s of [-1, 1]) { const x = s * (12.6 + rr() * 6.4); if (s > 0 || x < -16) at('PineSnow', x, z + rr() * 2, .9 + rr() * .7, rr() * 6); }
      for (const [x, z, s] of [[-60, -345, 2.2], [-15, -380, 2.8], [38, -350, 2.3], [85, -330, 2]]) noShadow(put('Peak', X + x, z, s, x, -98));
      const n = 700, pos = new Float32Array(n * 3); for (let i = 0; i < n * 3; i++) pos[i] = rnd(0, 34);
      this.snow = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(pos, 3)), new THREE.PointsMaterial({ color: '#ffffff', size: .11 })); this.snow.frustumCulled = false; this.group.add(this.snow);
    },
    enter() { this.ok = 0; this.t = 0; this.done = false; this.vy = 0; this.next = 0; this.wait = .5; GATES.forEach(g => g.flags.forEach(f => f.rotation.x = 0)); },
    ride(dt, mx, mz, jump) { // zjazd: sam przyspiesza w dół, gracz skręca, hamuje i skacze
      let x = p.x - X; const g0 = this.ground(x, p.z), slope = this.ground(x, p.z + .5) - this.ground(x, p.z - .5), onSnow = p.y <= g0 + .01;
      if ((this.wait -= dt) > 0) return;
      if (!this.done) this.t += dt;
      let v = -p.vz; // prędkość w dół stoku
      if (onSnow) {
        v += 9.5 * slope * dt - v * Math.abs(v) * (mz < -.3 ? .0105 : .0165) * dt;
        if (mz > .3) v -= 11 * mz * dt;
        if (!this.done && v < 3 && mz < .3) v += 5 * dt;
        if (this.done) v -= 9 * dt;
        v = Math.max(0, v);
      }
      p.vz = -v; const want = mx * (this.done && v < 1 ? 0 : 3.5 + v * .45); p.vx += (want - p.vx) * (1 - Math.exp(-(onSnow ? 5 : 1.6) * dt));
      const o = { x: x + p.vx * dt, z: p.z + p.vz * dt };
      for (const [sx, sz, sr] of this.solids) {
        const dx = o.x - sx, dz = o.z - sz, d = Math.hypot(dx, dz) || .001, m = sr + .45;
        if (d < m && p.y < this.ground(sx, sz) + 1.4) {
          o.x = sx + (dx / d || 1) * m * 1.05; o.z = sz + dz / d * m; p.vz *= .3; p.vx = Math.sign(dx || 1) * 5;
          if (!p.hurt) { p.hurt = 1; sfx.hurt(); burst(p.x, p.y + .7, p.z, ['#ffffff'], 18, 4); fly('Bęc!', p.x, p.y + 1.9, p.z, 'bad'); }
        }
      }
      this.bound(o); x = o.x; p.x = X + x;
      for (; this.next < GATES.length && o.z <= GATES[this.next].z; this.next++) {
        const g = GATES[this.next];
        if (Math.abs(x - g.x) < 1.95) { this.ok++; sfx.pick(this.ok); fly('+1', p.x, p.y + 1.8, p.z); } else g.flags.forEach(f => f.rotation.x = .9);
        tag(`Bramki ${this.ok} / ${GATES.length}`);
      }
      p.z = o.z; const g = p.floor = this.ground(x, p.z);
      if (onSnow) {
        const fall = p.y + (this.vy - 19 * dt) * dt; // gdzie byłby kot, gdyby stok nagle zniknął
        if (jump()) { p.vy = Math.max(0, this.vy) + 6.4; p.y = g + .02; sfx.jump(); }
        else if (fall > g + .07) { p.vy = this.vy; p.y = fall; if (this.vy > 1.5) sfx.jump(); }
        else { this.vy = (g - p.y) / Math.max(dt, .004); p.y = g; p.vy = 0; }
        if (v > 4 && Math.abs(p.vx) > 2.5 && Math.random() < dt * 14) burst(p.x, g + .15, p.z + .6, ['#ffffff'], 1, 1.6);
      } else {
        if (jump() && !p.flip && p.y > g + .5) { p.flip = 1; p.flipTime = .72; this.trick = true; tone(500, 900, .2, 'sine', .12); }
        p.vy -= 19 * dt; p.y += p.vy * dt;
        if (p.y <= g) {
          p.y = g; this.vy = 0; p.vy = 0; p.squash = 1; burst(p.x, g + .1, p.z, ['#ffffff'], 9, 2.4);
          if (this.trick && !p.flip) fly('Salto!', p.x, p.y + 1.9, p.z, 'gold'); this.trick = false; p.flip = 0;
        }
      }
      if (!this.done && p.z < META) {
        this.done = true; sfx.end(); say(`Meta! Bramki: ${this.ok} z ${GATES.length}, czas: ${this.t.toFixed(1).replace('.', ',')} s.`);
        for (const s of [-1, 0, 1]) burst(p.x + s * 2, p.y + 2, p.z - 2, ['#e3223a', '#ffd046', '#5cb04a'], 20, 5);
      }
    },
    update(dt, now) {
      for (const c of this.chairs) {
        c.t = (c.t + dt * .012) % 1; const up = c.t < .5, k = up ? c.t * 2 : 2 - c.t * 2, z = -256 + k * 250;
        c.o.position.set(X - 14.5 + (up ? .8 : -.8), this.ground(-14.5, z) + 5.6, z); c.o.rotation.set(Math.sin(now * 1.3 + c.t * 40) * .06, up ? 0 : Math.PI, 0);
      }
      const a = this.snow.geometry.attributes.position; this.snow.position.set(p.x - 17, p.y - 6, p.z - 24);
      for (let i = 0; i < a.count; i++) {
        let y = a.getY(i) - dt * (2 + i % 3 * .6), z = a.getZ(i) - p.vz * dt; if (y < 0) y += 34; if (z > 34) z -= 34; if (z < 0) z += 34;
        a.setY(i, y); a.setZ(i, z);
      }
      a.needsUpdate = true;
    },
  };
  return { gory, rzeka, tropiki, narty };
};
