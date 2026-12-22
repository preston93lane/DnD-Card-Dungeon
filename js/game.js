// Scoundrel: Card Dungeon — game logic, rendering and card animations.

(() => {
  const MAX_HP = 20;
  const SAVE_KEY = 'scoundrel.save.v1';
  const $ = id => document.getElementById(id);

  const els = {
    app: $('app'), room: $('room'), slots: [...document.querySelectorAll('#room .slot')],
    deck: $('deckPile'), deckCount: $('deckCount'), discard: $('discardPile'), discardCount: $('discardCount'),
    hp: $('hp'), hpNum: $('hpNum'), hpFill: $('hpFill'), hpGhost: $('hpGhost'), heart: $('heartIcon'),
    status: $('status'), roomNo: $('roomNo'), avoid: $('avoidBtn'),
    weaponHolder: $('weaponHolder'), weaponInfo: $('weaponInfo'), flight: $('flightLayer'),
    sheet: $('sheet'), sheetCard: $('sheetCard'), sheetTitle: $('sheetTitle'), sheetType: $('sheetType'),
    sheetFlavor: $('sheetFlavor'), sheetActions: $('sheetActions'),
    menu: $('menu'), endScreen: $('endScreen'),
  };

  const settings = {
    equalAllowed: localStorage.getItem('scoundrel.equal') === 'on',
    quick: localStorage.getItem('scoundrel.quick') === 'on',
    cardTable: localStorage.getItem('scoundrel.view') === 'cards',
  };
  const walking = () => !settings.cardTable;

  let S = null;        // game state
  let busy = false;    // input lock during animations
  let uid = 0;

  // ---------------- Deck ----------------
  function makeCard(suit, value) {
    const type = suit === 'D' ? 'weapon' : suit === 'H' ? 'potion' : 'monster';
    const info = type === 'monster' ? MONSTERS[suit][value] : type === 'weapon' ? WEAPONS[value] : POTIONS[value];
    return { id: ++uid, suit, value, type, ...info, el: null };
  }

  function newDeck() {
    const cards = [];
    for (const s of ['S', 'C']) for (let v = 2; v <= 14; v++) cards.push(makeCard(s, v));
    for (const s of ['D', 'H']) for (let v = 2; v <= 10; v++) cards.push(makeCard(s, v));
    for (let i = cards.length - 1; i > 0; i--) {
      const j = (Math.random() * (i + 1)) | 0;
      [cards[i], cards[j]] = [cards[j], cards[i]];
    }
    return cards;
  }

  // ---------------- Card DOM ----------------
  // One element per card. `form` decides how it is drawn:
  //   (none)   a framed playing card (card table, and the action sheet)
  //   standee  something standing in the corridor ahead of you
  //   held     the weapon in your hand
  //   token    a slain monster tallied on your weapon
  function cardHTML(c) {
    const rank = RANK_LABEL(c.value), sym = SUIT_SYMBOL[c.suit];
    const icon = c.type === 'monster' ? '⚔' : c.type === 'weapon' ? '🛡' : '♥';
    const sheen = c.type === 'weapon' ? '<div class="sheen"></div>' : '';
    return `
      <div class="inner">
        <div class="face front">
          <div class="corner tl"><b>${rank}</b><i>${sym}</i></div>
          <div class="corner br"><b>${rank}</b><i>${sym}</i></div>
          <div class="art ${c.type}-art"><img class="sprite" src="${artSrc(c.suit, c.value)}" alt="" draggable="false">${sheen}</div>
          <div class="name">${c.name}</div>
          <div class="tag tag-${c.type}"><span>${icon}</span>${c.type === 'potion' ? '+' : ''}${c.value}</div>
          <div class="preview"></div>
        </div>
        <div class="face back"><div class="back-art"></div></div>
      </div>`;
  }

  function createCardEl(c, form) {
    const el = document.createElement('div');
    el.className = `card ${c.type} suit-${c.suit} id-${c.suit}${c.value}` + (c.value >= 11 && c.type === 'monster' ? ' boss' : '') + (form ? ' ' + form : '');
    // stronger monsters stand taller
    el.style.setProperty('--size', c.type === 'monster' ? (0.74 + (c.value - 2) / 12 * 0.34).toFixed(2) : c.type === 'weapon' ? '0.74' : '0.72');
    el.style.setProperty('--delay', (-Math.random() * 3).toFixed(2) + 's');
    el.dataset.id = c.id;
    el.innerHTML = cardHTML(c);
    c.el = el;
    return el;
  }
  const roomForm = () => walking() ? 'standee' : '';

  // Move an element to a new parent with a smooth FLIP flight above everything else.
  async function flyTo(el, parent, o = {}) {
    const from = o.fromRect || el.getBoundingClientRect();
    if (o.before !== undefined) parent.insertBefore(el, o.before); else parent.appendChild(el);
    if (o.place) o.place(el);
    const to = el.getBoundingClientRect();
    // lift into flight layer at its destination rect
    const ph = document.createComment('ph');
    el.replaceWith(ph);
    const saved = el.getAttribute('style') || '';
    el.style.cssText = `position:fixed;left:${to.left}px;top:${to.top}px;width:${to.width}px;height:${to.height}px;margin:0;z-index:5;`;
    els.flight.appendChild(el);
    const dx = from.left - to.left, dy = from.top - to.top;
    const sx = from.width / to.width, sy = from.height / to.height;
    const mid = o.arc ? `translate(${dx / 2}px, ${dy / 2 - o.arc}px) scale(${(sx + 1) / 2 * (o.midScale || 1)}) rotate(${o.rotate || 0}deg)` : null;
    const frames = [
      { transform: `translate(${dx}px, ${dy}px) scale(${sx}, ${sy})`, transformOrigin: '0 0' },
      ...(mid ? [{ transform: mid, transformOrigin: '0 0', offset: 0.5 }] : []),
      { transform: 'none', transformOrigin: '0 0' },
    ];
    const anims = [el.animate(frames, { duration: o.duration || 450, easing: o.easing || 'cubic-bezier(.25,.9,.3,1)', delay: o.delay || 0, fill: 'backwards' })];
    if (o.flip) {
      const inner = el.querySelector('.inner');
      anims.push(inner.animate([
        { transform: o.flip === 'in' ? 'rotateY(180deg)' : 'rotateY(0deg)' },
        { transform: o.flip === 'in' ? 'rotateY(0deg)' : 'rotateY(180deg)' },
      ], { duration: o.duration || 450, delay: o.delay || 0, easing: 'ease-in-out', fill: o.flip === 'out' ? 'forwards' : 'backwards' }));
    }
    await Promise.all(anims.map(a => a.finished));
    el.setAttribute('style', saved);
    ph.replaceWith(el);
    if (o.place) o.place(el);
    return el;
  }

  const wait = ms => new Promise(r => setTimeout(r, ms));

  // ---------------- State helpers ----------------
  const roomCards = () => S.room.filter(Boolean);
  const lastKill = () => S.kills.length ? S.kills[S.kills.length - 1] : null;
  function weaponUsable(m) {
    if (!S.weapon) return false;
    const lk = lastKill();
    if (!lk) return true;
    return settings.equalAllowed ? m.value <= lk.value : m.value < lk.value;
  }
  const canAvoid = () => !S.over && !S.avoidedLast && S.resolvedThisRoom === 0 && S.deck.length > 0 && roomCards().length === 4;

  function save() {
    if (!S || S.over) { localStorage.removeItem(SAVE_KEY); return; }
    const ser = c => c && [c.suit, c.value];
    localStorage.setItem(SAVE_KEY, JSON.stringify({
      deck: S.deck.map(ser), room: S.room.map(ser), weapon: ser(S.weapon), kills: S.kills.map(ser),
      hp: S.hp, discard: S.discardCount, potionUsed: S.potionUsed, avoidedLast: S.avoidedLast,
      resolved: S.resolvedThisRoom, roomNo: S.roomNo, last: ser(S.lastResolved),
    }));
  }

  function load() {
    try {
      const d = JSON.parse(localStorage.getItem(SAVE_KEY));
      if (!d) return null;
      const de = a => a && makeCard(a[0], a[1]);
      return {
        deck: d.deck.map(de), room: d.room.map(de), weapon: de(d.weapon), kills: d.kills.map(de),
        hp: d.hp, discardCount: d.discard, potionUsed: d.potionUsed, avoidedLast: d.avoidedLast,
        resolvedThisRoom: d.resolved, roomNo: d.roomNo, lastResolved: de(d.last), over: false,
      };
    } catch { return null; }
  }

  // ---------------- HUD ----------------
  let shownHp = MAX_HP;
  function setHp(hp, animate = true) {
    const from = shownHp;
    shownHp = hp;
    const pct = Math.max(0, hp) / MAX_HP * 100;
    els.hpFill.style.width = pct + '%';
    if (hp < from && animate) {
      // ghost bar lingers then drains
      setTimeout(() => { els.hpGhost.style.width = pct + '%'; }, 450);
    } else {
      els.hpGhost.style.width = pct + '%';
    }
    els.hp.classList.toggle('low', hp <= 6);
    els.hp.classList.toggle('critical', hp <= 3);
    document.body.classList.toggle('danger', hp <= 6 && hp > 0);
    if (!animate) { els.hpNum.textContent = Math.max(0, hp); return; }
    const t0 = performance.now(), dur = 600;
    const step = now => {
      const k = Math.min(1, (now - t0) / dur);
      els.hpNum.textContent = Math.max(0, Math.round(from + (hp - from) * k));
      if (k < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
    els.hp.animate([{ transform: 'scale(1)' }, { transform: `scale(${hp < from ? 1.25 : 1.3})` }, { transform: 'scale(1)' }],
      { duration: 450, easing: 'ease-out' });
  }

  function updateHud() {
    els.deckCount.textContent = S.deck.length;
    els.deck.classList.toggle('empty', S.deck.length === 0);
    els.deck.style.setProperty('--layers', Math.min(6, Math.ceil(S.deck.length / 7)));
    els.discardCount.textContent = S.discardCount;
    els.discard.classList.toggle('empty', S.discardCount === 0);
    els.roomNo.textContent = S.roomNo;
    els.avoid.disabled = !canAvoid() || busy;
    els.avoid.classList.toggle('used', S.avoidedLast);

    const n = roomCards().length;
    let msg;
    const these = walking() ? 'these 4' : 'the 4 cards';
    const things = walking() ? '' : ' card' + (n - 1 === 1 ? '' : 's');
    if (S.over) msg = '';
    else if (S.deck.length === 0) msg = n === 1 ? (walking() ? 'One last thing stands before you…' : 'The final card awaits…') : `Last room! Clear all ${n}${walking() ? '' : ' cards'}`;
    else {
      const left = n - 1;
      msg = S.resolvedThisRoom === 0
        ? (canAvoid() ? `Face 3 of ${these} — or flee` : (S.avoidedLast ? 'You just fled — no running this time!' : `Face 3 of ${these}`))
        : `Face ${left} more${things}`;
    }
    if (S.potionUsed && !S.over) msg += ' · 🧪 used';
    els.status.textContent = msg;

    // weapon info
    if (S.weapon) {
      const lk = lastKill();
      els.weaponInfo.innerHTML = lk
        ? `<b>${S.weapon.name}</b> <span class="pow">${S.weapon.value}</span><br><small>Can slay monsters ${settings.equalAllowed ? '≤' : '<'} <b>${lk.value}</b></small>`
        : `<b>${S.weapon.name}</b> <span class="pow">${S.weapon.value}</span><br><small>Fresh blade — slays anything</small>`;
    } else {
      els.weaponInfo.innerHTML = `<b>Bare hands</b><br><small>Pick up a ♦ weapon</small>`;
    }

    // mark which room cards are dangerous / blocked
    for (const c of roomCards()) {
      c.el.classList.toggle('lethal', c.type === 'monster' && !weaponUsable(c) && c.value >= S.hp);
      c.el.classList.toggle('wasted', c.type === 'potion' && S.potionUsed);
      const pv = c.el.querySelector('.preview');
      if (c.type === 'monster') {
        const armed = weaponUsable(c);
        const dmg = armed ? Math.max(0, c.value - S.weapon.value) : c.value;
        pv.textContent = dmg ? `${armed ? '🗡' : '✊'} −${dmg} HP` : '🗡 no damage';
        pv.classList.toggle('safe', !dmg);
      } else if (c.type === 'weapon') {
        pv.textContent = 'pick up';
      } else {
        pv.textContent = S.potionUsed ? 'no effect' : 'drink';
      }
    }
  }

  function layoutKills() {
    const holder = els.weaponHolder;
    const items = [...holder.querySelectorAll('.card.killed')];
    const wEl = holder.querySelector('.card.equipped');
    if (walking()) {
      // slain foes line up as little trophies beside the weapon
      const hw = holder.getBoundingClientRect().width || 80;
      const tw = hw * 0.5;
      const room = holder.parentElement.getBoundingClientRect().width * 0.5 - hw;
      const gap = items.length > 1 ? Math.min(tw * 0.9, Math.max(6, (room - tw) / (items.length - 1))) : 0;
      items.forEach((el, i) => {
        el.style.left = (hw + 2 + gap * i) + 'px';
        el.style.top = (hw * 0.5) + 'px';
        el.style.zIndex = i + 2;
      });
      return;
    }
    const cardW = (wEl || holder).getBoundingClientRect().width || 80;
    const avail = holder.parentElement.getBoundingClientRect().width - cardW - 8;
    const step = items.length ? Math.min(cardW * 0.34, avail / (items.length + 0.6)) : 0;
    items.forEach((el, i) => {
      el.style.left = (step * (i + 1) + cardW * 0.18) + 'px';
      el.style.top = (i * 3 + 6) + 'px';
      el.style.zIndex = i + 2;
    });
  }

  const EMPTY_HAND = `<div class="weapon-empty"><img src="${FIST_SRC}" alt="Bare hands"></div>`;

  // ---------------- Rendering from state (used on resume) ----------------
  function renderAll() {
    els.slots.forEach(s => s.innerHTML = '');
    els.weaponHolder.innerHTML = EMPTY_HAND;
    S.room.forEach((c, i) => { if (c) els.slots[i].appendChild(createCardEl(c, roomForm())); });
    if (S.weapon) {
      els.weaponHolder.innerHTML = '';
      const w = createCardEl(S.weapon, walking() ? 'held' : ''); w.classList.add('equipped');
      els.weaponHolder.appendChild(w);
      S.kills.forEach(k => { const e = createCardEl(k, walking() ? 'token' : ''); e.classList.add('killed'); els.weaponHolder.appendChild(e); });
    }
    requestAnimationFrame(layoutKills);
    setHp(S.hp, false);
    updateHud();
  }

  // ---------------- Dealing ----------------
  async function dealRoom() {
    const empty = S.room.map((c, i) => c ? -1 : i).filter(i => i >= 0);
    const toDeal = Math.min(empty.length, S.deck.length);
    if (!toDeal) return;
    S.roomNo++;
    S.potionUsed = false;
    S.resolvedThisRoom = 0;
    if (walking()) await advance(empty.slice(0, toDeal));
    else await dealCards(empty.slice(0, toDeal));
    updateHud();
    save();
  }

  async function dealCards(spots) {
    const deckRect = els.deck.getBoundingClientRect();
    const flights = spots.map((i, k) => {
      const c = S.deck.shift();
      S.room[i] = c;
      const el = createCardEl(c);
      el.classList.add('dealing');
      setTimeout(() => FX.Sound.play('deal'), k * 140);
      return flyTo(el, els.slots[i], {
        fromRect: deckRect, flip: 'in', duration: 560, delay: k * 140, arc: 40, rotate: -8,
      }).then(() => {
        el.classList.remove('dealing');
        el.animate([{ transform: 'scale(1.06)' }, { transform: 'scale(1)' }], { duration: 220, easing: 'ease-out' });
        if (c.type === 'monster' && c.value >= 11) bossIntro(c);
      });
    });
    updateHud();
    await Promise.all(flights);
  }

  // ---------------- Walking ----------------
  // Offset from an element to the far end of the corridor.
  function toVanishing(el) {
    const r = el.getBoundingClientRect(), room = els.room.getBoundingClientRect();
    return { x: room.left + room.width / 2 - (r.left + r.width / 2), y: room.top + room.height * 0.2 - (r.top + r.height / 2) };
  }

  // Walk on to the next room: whatever you left behind is still ahead of you,
  // and new shapes loom out of the dark.
  async function advance(spots) {
    const stayed = roomCards();
    const fresh = spots.map(i => {
      const c = S.deck.shift();
      S.room[i] = c;
      const el = createCardEl(c, 'standee');
      el.style.visibility = 'hidden';
      els.slots[i].appendChild(el);
      return c;
    });
    updateHud();
    for (let i = 0; i < 4; i++) setTimeout(() => FX.Sound.play('step'), 80 + i * 250);
    const walk = Scene.walk(1, 1100);
    stayed.forEach(c => c.el.animate([
      { transform: 'none' }, { transform: 'translateY(-10px) scale(.86)', offset: 0.3 }, { transform: 'none' },
    ], { duration: 1100, easing: 'ease-in-out' }));
    await wait(420);
    await Promise.all(fresh.map((c, k) => {
      const el = c.el;
      const v = toVanishing(el);
      el.style.visibility = '';
      return el.animate([
        { transform: `translate(${v.x}px, ${v.y}px) scale(.18)`, opacity: 0, filter: 'brightness(0)' },
        { opacity: 1, filter: 'brightness(.25)', offset: 0.35 },
        { transform: 'none', opacity: 1, filter: 'brightness(1)' },
      ], { duration: 620, delay: k * 120, easing: 'cubic-bezier(.3,.7,.3,1)', fill: 'backwards' }).finished
        .then(() => { if (c.type === 'monster' && c.value >= 11) bossIntro(c); });
    }));
    await walk;
  }

  // A foe (or a flask) closes the distance: bring it to the middle of the view.
  function approach(el, scale, lift = 0.56) {
    const slot = el.parentElement;
    const k = slot.getBoundingClientRect().width / slot.offsetWidth || 1;
    const r = el.getBoundingClientRect(), room = els.room.getBoundingClientRect();
    const x = (room.left + room.width / 2 - (r.left + r.width / 2)) / k;
    const y = (room.top + room.height * lift - (r.top + r.height / 2)) / k;
    slot.style.zIndex = 20;
    els.room.classList.add('focused');
    el.classList.add('active');
    const to = `translate(${x}px, ${y}px) scale(${scale / k})`;
    return { to, done: el.animate([{ transform: 'none' }, { transform: to }],
      { duration: 340, easing: 'cubic-bezier(.3,.8,.3,1)', fill: 'forwards' }).finished };
  }
  function standDown(slot) {
    slot.style.zIndex = '';
    els.room.classList.remove('focused');
  }

  // Your weapon (or fist) sweeps up from below in first person.
  function swing(src, target, punch) {
    const img = document.createElement('img');
    img.src = src;
    img.className = 'swing';
    const size = Math.min(window.innerWidth, 560) * 0.78;
    img.style.width = img.style.height = size + 'px';
    img.style.left = (target.x - size / 2) + 'px';
    img.style.top = (target.y - size / 2) + 'px';
    document.getElementById('fxLayer').appendChild(img);
    const low = window.innerHeight - target.y;
    const frames = punch ? [
      { transform: `translate(30%, ${low}px) scale(1.5)`, opacity: 1 },
      { transform: 'translate(0, 4%) scale(.8)', opacity: 1, offset: 0.45 },
      { transform: `translate(20%, ${low * 0.5}px) scale(1.1)`, opacity: 1, offset: 0.75 },
      { transform: `translate(30%, ${low}px) scale(1.3)`, opacity: 0 },
    ] : [
      { transform: `translate(48%, ${low * 0.7}px) rotate(20deg) scale(1.1)`, opacity: 1 },
      { transform: 'translate(30%, -14%) rotate(10deg) scale(1.12)', opacity: 1, offset: 0.34 },
      { transform: 'translate(-6%, -2%) rotate(-55deg) scale(1.05)', opacity: 1, offset: 0.48 },
      { transform: 'translate(-32%, 16%) rotate(-108deg)', opacity: 1, offset: 0.7 },
      { transform: `translate(-48%, ${low * 0.45}px) rotate(-130deg)`, opacity: 0 },
    ];
    return img.animate(frames, { duration: 700, easing: 'cubic-bezier(.35,.2,.45,1)', fill: 'forwards' })
      .finished.then(() => img.remove());
  }

  function bossIntro(c) {
    const { x, y, r } = FX.center(c.el);
    FX.burst(x, y, { count: 24, colors: c.suit === 'S' ? ['#b388ff', '#7c4dff', '#fff'] : ['#69f0ae', '#ffd740', '#fff'], speed: 5, gravity: 0, life: 40, shape: 'spark' });
    c.el.animate([{ filter: 'brightness(2.2) saturate(1.5)' }, { filter: 'none' }], { duration: 600 });
    FX.Sound.play('roar');
  }

  // ---------------- Resolving cards ----------------
  async function fightMonster(c, useWeapon) {
    const slotIdx = S.room.indexOf(c);
    const dmg = useWeapon ? Math.max(0, c.value - S.weapon.value) : c.value;
    const ashes = c.suit === 'S' ? ['#b388ff', '#6a1b9a', '#e1bee7', '#212121'] : ['#ff9a3c', '#ffcf5c', '#ff5a36', '#2b1a12'];
    if (walking()) return fightInCorridor(c, useWeapon, dmg, slotIdx, ashes);
    const el = c.el;
    el.classList.add('active');
    const mRect = el.getBoundingClientRect();
    const mc = FX.center(el);

    // 1) monster rears up
    FX.Sound.play('roar');
    await el.animate([
      { transform: 'scale(1) rotate(0)' },
      { transform: 'scale(1.12) rotate(-3deg)', offset: 0.5 },
      { transform: 'scale(1.08) rotate(2deg)' },
    ], { duration: 320, easing: 'ease-out', fill: 'forwards' }).finished;

    if (useWeapon) {
      // 2a) weapon lunges at the monster and slashes it
      const wEl = S.weapon.el;
      const wc = FX.center(wEl);
      const lunge = wEl.animate([
        { transform: 'none' },
        { transform: `translate(${(mc.x - wc.x) * 0.55}px, ${(mc.y - wc.y) * 0.55}px) rotate(-25deg) scale(1.15)`, offset: 0.45 },
        { transform: `translate(${(mc.x - wc.x) * 0.5}px, ${(mc.y - wc.y) * 0.5}px) rotate(30deg) scale(1.15)`, offset: 0.65 },
        { transform: 'none' },
      ], { duration: 620, easing: 'cubic-bezier(.4,0,.2,1)' });
      wEl.style.zIndex = 30;
      await wait(260);
      FX.Sound.play('slash');
      FX.slash(mRect, { lines: 1, width: 9 });
      FX.burst(mc.x, mc.y, { count: 40, colors: ['#fff6c2', '#ffd166', '#ff9f1c'], speed: 9, gravity: 0.2, shape: 'spark', life: 35 });
      FX.buzz(30);
      el.animate([
        { transform: 'scale(1.08) translateX(0)', filter: 'brightness(3)' },
        { transform: 'scale(1.02) translateX(-10px)', filter: 'brightness(1.5)', offset: 0.3 },
        { transform: 'scale(1) translateX(6px)', filter: 'none', offset: 0.6 },
        { transform: 'scale(1) translateX(0)', filter: 'none' },
      ], { duration: 380 });
      await lunge.finished;
      wEl.style.zIndex = '';
      if (dmg > 0) await takeHit(c, dmg, true);
      else FX.floatText('Flawless!', mc.x, mc.y, 'ft-gold');
      // 3a) defeated monster joins the weapon's tally
      el.getAnimations().forEach(a => a.cancel());
      el.classList.remove('active', 'lethal');
      S.room[slotIdx] = null;
      S.kills.push(c);
      el.classList.add('killed');
      await flyTo(el, els.weaponHolder, { duration: 520, arc: 60, rotate: 10, place: () => layoutKills() });
      layoutKills();
    } else {
      // 2b) monster lunges at you — claws across the screen
      const hc = FX.center(els.hp);
      await el.animate([
        { transform: 'scale(1.08)' },
        { transform: `translate(${(hc.x - mc.x) * 0.35}px, ${(hc.y - mc.y) * 0.35}px) scale(1.25) rotate(-6deg)`, offset: 0.55 },
        { transform: 'scale(1)' },
      ], { duration: 420, easing: 'cubic-bezier(.5,0,.3,1)' }).finished;
      await takeHit(c, dmg, false);
      // 3b) the beast is beaten, but it cost you — it burns away to the discard
      el.getAnimations().forEach(a => a.cancel());
      S.room[slotIdx] = null;
      await disintegrate(el, ashes);
      S.discardCount++;
    }
    afterResolve(c);
  }

  async function fightInCorridor(c, useWeapon, dmg, slotIdx, ashes) {
    const el = c.el, slot = el.parentElement;
    FX.Sound.play('roar');
    const near = approach(el, 1.45);
    await near.done;
    const mc = FX.center(el);
    const struck = () => el.animate([
      { transform: near.to, filter: 'brightness(3.2)' },
      { transform: near.to + ' translateX(-14px) rotate(-5deg)', filter: 'brightness(1.6)', offset: 0.3 },
      { transform: near.to + ' translateX(8px) rotate(2deg)', filter: 'none', offset: 0.65 },
      { transform: near.to, filter: 'none' },
    ], { duration: 360, fill: 'forwards' });

    if (useWeapon) {
      const swung = swing(artSrc(S.weapon.suit, S.weapon.value), mc);
      await wait(250);
      FX.Sound.play('slash');
      FX.slash(mc.r, { lines: 1, width: 12 });
      FX.burst(mc.x, mc.y, { count: 55, colors: ['#fff6c2', '#ffd166', '#ff9f1c'], speed: 11, gravity: 0.2, shape: 'spark', life: 38 });
      FX.buzz(30);
      struck();
      await swung;
    } else {
      // it lunges; you swing your fist as it hits
      await el.animate([{ transform: near.to }, { transform: near.to + ' scale(1.35)', offset: 0.7 }, { transform: near.to }],
        { duration: 380, easing: 'cubic-bezier(.6,0,.4,1)', fill: 'forwards' }).finished;
      const punched = swing(FIST_SRC, mc, true);
      await wait(270);
      FX.burst(mc.x, mc.y, { count: 30, colors: ['#ffffff', '#ffd6a0'], speed: 9, shape: 'spark', life: 28 });
      struck();
      await punched;
    }
    if (dmg > 0) await takeHit(c, dmg, useWeapon);
    else FX.floatText('Flawless!', mc.x, mc.y, 'ft-gold');

    FX.Sound.play('fizzle');
    S.room[slotIdx] = null;
    await disintegrate(el, ashes);
    standDown(slot);
    if (useWeapon) {
      S.kills.push(c);
      const token = createCardEl(c, 'token');
      token.classList.add('killed');
      els.weaponHolder.appendChild(token);
      layoutKills();
      token.animate([{ transform: 'scale(2.2)', opacity: 0 }, { transform: 'scale(1)', opacity: 1 }], { duration: 300, easing: 'ease-out' });
    } else {
      S.discardCount++;
    }
    afterResolve(c);
  }

  async function takeHit(c, dmg, glancing) {
    const vw = window.innerWidth, vh = window.innerHeight;
    const rect = { left: vw * 0.1, top: vh * 0.15, width: vw * 0.8, height: vh * 0.6 };
    FX.Sound.play('hit');
    FX.slash(rect, { claw: true, lines: 3, color: '#ff5252', glow: '#b71c1c', width: glancing ? 6 : 12, duration: 600 });
    FX.flash(`rgba(220,0,0,${Math.min(0.75, 0.25 + dmg / 20)})`, 500);
    FX.shake(Math.min(22, 4 + dmg * 1.3), 420);
    FX.buzz(Math.min(200, 40 + dmg * 12));
    const hc = FX.center(els.hp);
    FX.burst(hc.x, hc.y, { count: 10 + dmg * 3, colors: ['#ff1744', '#d50000', '#ff8a80'], speed: 6, gravity: 0.3, shape: 'heart', size: 8, minSize: 4 });
    FX.floatText(`-${dmg}`, hc.x, hc.y + 40, 'ft-dmg');
    S.hp -= dmg;
    setHp(S.hp);
    await wait(450);
  }

  async function disintegrate(el, colors) {
    const r = el.getBoundingClientRect();
    FX.dissolve(r, { colors, count: 90 });
    await el.animate([
      { opacity: 1, filter: 'none', transform: 'scale(1)' },
      { opacity: 0.8, filter: 'brightness(2) sepia(1) saturate(4) hue-rotate(-20deg)', transform: 'scale(1.05)', offset: 0.3 },
      { opacity: 0, filter: 'brightness(0.5) blur(6px)', transform: 'scale(0.85) translateY(-20px)' },
    ], { duration: 650, easing: 'ease-in', fill: 'forwards' }).finished;
    // drop a ghost card on the discard pile
    el.remove();
    pulsePile(els.discard);
  }

  function pulsePile(pile) {
    pile.animate([{ transform: 'scale(1)' }, { transform: 'scale(1.15)' }, { transform: 'scale(1)' }], { duration: 300 });
  }

  async function sendToDiscard(el) {
    el.classList.remove('equipped', 'killed', 'active', 'lethal', 'wasted');
    await flyTo(el, els.discard.querySelector('.pile-cards'), { duration: 450, flip: 'out', arc: 30 });
    el.remove();
    S.discardCount++;
    pulsePile(els.discard);
    updateHud();
  }

  function dropToken(el) {
    S.discardCount++;
    el.animate([{ opacity: 1, transform: 'none' }, { opacity: 0, transform: 'translateY(40px) rotate(40deg)' }], { duration: 400, fill: 'forwards' })
      .finished.then(() => { el.remove(); updateHud(); });
  }

  async function equipWeapon(c) {
    const slotIdx = S.room.indexOf(c);
    const el = c.el;
    // old weapon shatters
    if (S.weapon) {
      const old = S.weapon.el;
      const oldKills = S.kills.map(k => k.el);
      const r = old.getBoundingClientRect();
      FX.Sound.play('shatter');
      FX.dissolve(r, { colors: ['#cfd8dc', '#90a4ae', '#ffffff', '#ffd54f'], count: 70, gravity: 0.25, size: 5 });
      old.animate([
        { transform: 'none', opacity: 1, filter: 'none' },
        { transform: 'scale(1.1) rotate(4deg)', opacity: 1, filter: 'brightness(2.5)', offset: 0.25 },
        { transform: 'scale(.6) rotate(-20deg) translateY(30px)', opacity: 0, filter: 'blur(4px)' },
      ], { duration: 500, easing: 'ease-in', fill: 'forwards' }).finished.then(() => old.remove());
      oldKills.forEach((k, i) => setTimeout(() => walking() ? dropToken(k) : sendToDiscard(k), 120 + i * 60));
      S.discardCount++;
      S.kills = [];
      await wait(350);
    }
    els.weaponHolder.querySelector('.weapon-empty')?.remove();
    S.room[slotIdx] = null;
    S.weapon = c;
    const fromRect = el.getBoundingClientRect();
    el.classList.add('equipped');
    if (walking()) { el.classList.remove('standee'); el.classList.add('held'); }
    FX.Sound.play('equip');
    await flyTo(el, els.weaponHolder, { fromRect, duration: 650, arc: 90, rotate: 360, midScale: 1.3, before: els.weaponHolder.firstChild });
    const { x, y } = FX.center(el);
    FX.burst(x, y, { count: 50, colors: ['#ffd700', '#fff59d', '#ffffff', '#ffab00'], speed: 7, gravity: 0, shape: 'spark', life: 45 });
    FX.burst(x, y, { count: 1, colors: ['#ffe082'], speed: 0, size: 18, minSize: 18, life: 30, shape: 'ring', grow: true, shrink: false, fade: true });
    FX.buzz([20, 40, 20]);
    el.animate([
      { filter: 'brightness(2.5) drop-shadow(0 0 20px gold)', transform: 'scale(1.15)' },
      { filter: 'none', transform: 'scale(1)' },
    ], { duration: 700, easing: 'ease-out' });
    layoutKills();
    afterResolve(c);
  }

  async function drinkPotion(c) {
    const slotIdx = S.room.indexOf(c);
    const el = c.el;
    const r = el.getBoundingClientRect();
    const { x, y } = FX.center(el);
    S.room[slotIdx] = null;
    if (S.potionUsed) {
      // second potion in a room: it fizzles away uselessly
      FX.Sound.play('fizzle');
      FX.dissolve(r, { colors: ['#9e9e9e', '#bdbdbd', '#616161', '#e0e0e0'], count: 60, add: false, shape: 'dot', size: 7, gravity: -0.05 });
      FX.floatText('Wasted!', x, y, 'ft-grey');
      await el.animate([
        { opacity: 1, filter: 'none', transform: 'none' },
        { opacity: 1, filter: 'grayscale(1) brightness(.8)', transform: 'rotate(-6deg)', offset: 0.4 },
        { opacity: 0, filter: 'grayscale(1) blur(8px)', transform: 'translateY(-30px) scale(.9)' },
      ], { duration: 800, fill: 'forwards' }).finished;
      el.remove();
      S.discardCount++;
      pulsePile(els.discard);
    } else {
      S.potionUsed = true;
      const heal = Math.min(c.value, MAX_HP - S.hp);
      // potion uncorks, bubbles, and pours its light into your heart
      FX.Sound.play('bubble');
      el.classList.add('drinking');
      const big = c.value >= 8;
      const slot = el.parentElement;
      // in the corridor you raise the flask to your lips first
      let base = '';
      if (walking()) {
        const near = approach(el, 1.35, 0.7);
        base = near.to + ' ';
        await near.done;
      }
      FX.burst(x, y, { count: 20 + c.value * 3, colors: ['#ffffff', '#ffd6e0', '#ff8fab'], speed: 3, gravity: -0.08, minLife: 40, life: 70, size: 4 + c.value / 3 });
      await el.animate([
        { transform: base + 'scale(1) rotate(0)' },
        { transform: base + 'scale(1.12) rotate(-12deg)', offset: 0.3 },
        { transform: base + 'scale(1.12) rotate(12deg)', offset: 0.55 },
        { transform: base + 'scale(1.18) rotate(-4deg) translateY(-10px)' },
      ], { duration: 520, easing: 'ease-in-out', fill: 'forwards' }).finished;
      FX.Sound.play('heal');
      FX.stream(el.getBoundingClientRect(), els.heart, { count: 18 + c.value * 5, colors: big ? ['#ffd166', '#fff3b0', '#ff8fab', '#ffffff'] : ['#ff6b8b', '#ffb3c6', '#ffffff'], shape: 'heart', size: 6 + c.value / 2 });
      el.animate([
        { opacity: 1, filter: 'brightness(1.5)', transform: base + 'scale(1.18) translateY(-10px)' },
        { opacity: 0, filter: 'brightness(3) blur(10px)', transform: base + 'scale(1.4) translateY(-40px)' },
      ], { duration: 600, easing: 'ease-out', fill: 'forwards' }).finished.then(() => { el.remove(); standDown(slot); });
      await wait(700);
      const hc = FX.center(els.hp);
      FX.burst(hc.x, hc.y, { count: 30 + c.value * 2, colors: ['#ff8fab', '#ffffff', '#ffd166'], speed: 5, gravity: 0, shape: 'spark', life: 40 });
      FX.burst(hc.x, hc.y, { count: 1, colors: ['#ff8fab'], speed: 0, size: 14, minSize: 14, life: 35, shape: 'ring', grow: true, shrink: false, fade: true });
      FX.flash(big ? 'rgba(255,215,100,.35)' : 'rgba(255,120,160,.3)', 600);
      FX.floatText(heal > 0 ? `+${heal}` : 'Full HP', hc.x, hc.y + 40, 'ft-heal');
      FX.buzz([15, 30, 15]);
      S.hp += heal;
      setHp(S.hp);
      els.heart.animate([{ transform: 'scale(1)' }, { transform: 'scale(1.5)' }, { transform: 'scale(1)' }], { duration: 500, easing: 'ease-out' });
      S.discardCount++;
      await wait(300);
    }
    afterResolve(c);
  }

  async function flee() {
    if (busy || !canAvoid()) return;
    busy = true; closeSheet();
    FX.Sound.play('flee');
    S.avoidedLast = true;
    const cards = roomCards();
    if (walking()) {
      // turn and run: they shrink into the dark behind you
      const run = Scene.walk(-1, 700);
      await Promise.all(cards.map((c, k) => {
        const v = toVanishing(c.el);
        return c.el.animate([{ transform: 'none', opacity: 1 }, { transform: `translate(${v.x}px, ${v.y}px) scale(.15)`, opacity: 0 }],
          { duration: 450, delay: k * 60, easing: 'ease-in', fill: 'forwards' }).finished.then(() => c.el.remove());
      }));
      await run;
    } else {
      const deckPileCards = els.deck.querySelector('.pile-cards');
      await Promise.all(cards.map((c, k) => flyTo(c.el, deckPileCards, { duration: 480, delay: k * 90, flip: 'out', arc: 30, rotate: 10 }).then(el => el.remove())));
    }
    S.deck.push(...cards);          // to the bottom of the dungeon, in order
    S.room = [null, null, null, null];
    updateHud();
    pulsePile(els.deck);
    await wait(150);
    await dealRoom();
    S.avoidedLast = true;           // dealRoom resets nothing about fleeing; keep the flag for this room
    busy = false;
    updateHud();
    save();
  }

  function afterResolve(c) {
    S.resolvedThisRoom++;
    S.lastResolved = c;
    updateHud();
    if (S.hp <= 0) return gameOver(false);
    const n = roomCards().length;
    if (n === 0 && S.deck.length === 0) return gameOver(true);
    if (n <= 1 && S.deck.length > 0) {
      S.avoidedLast = false;   // you faced this room — fleeing is allowed again
      return dealRoom().then(() => { busy = false; updateHud(); save(); });
    }
    busy = false;
    updateHud();
    save();
  }

  // ---------------- Interaction ----------------
  function onCardTap(c) {
    if (busy || S.over) return;
    FX.Sound.init();
    if (settings.quick) {
      if (c.type === 'weapon') return act(() => equipWeapon(c));
      if (c.type === 'potion') return act(() => drinkPotion(c));
      if (c.type === 'monster' && !weaponUsable(c)) return act(() => fightMonster(c, false));
    }
    openSheet(c);
  }

  function act(fn) {
    closeSheet();
    busy = true;
    updateHud();
    fn();
  }

  function openSheet(c) {
    FX.Sound.play('tap');
    const preview = createCardEl({ ...c }); // a copy, so the real card keeps its own element
    els.sheetCard.innerHTML = '';
    els.sheetCard.appendChild(preview);
    els.sheetTitle.textContent = c.name;
    els.sheetFlavor.textContent = c.flavor;
    const A = els.sheetActions;
    A.innerHTML = '';
    const btn = (label, sub, cls, fn, disabled = false) => {
      const b = document.createElement('button');
      b.className = 'act ' + cls;
      b.innerHTML = `<span>${label}</span>${sub ? `<small>${sub}</small>` : ''}`;
      b.disabled = disabled;
      b.onclick = fn;
      A.appendChild(b);
      return b;
    };
    const hpAfter = d => Math.max(0, S.hp - d);
    if (c.type === 'monster') {
      els.sheetType.innerHTML = `${c.suit === 'S' ? '♠ Undead' : '♣ Beast'} · <b>${c.value}</b> damage`;
      if (S.weapon) {
        const dmg = Math.max(0, c.value - S.weapon.value);
        const ok = weaponUsable(c);
        btn(`⚔️ Attack with ${S.weapon.name}`,
          ok ? (dmg ? `Take ${dmg} damage · HP ${S.hp} → ${hpAfter(dmg)}` : 'Take no damage!') : `Too worn — it can only slay monsters ${settings.equalAllowed ? '≤' : '<'} ${lastKill().value}`,
          'primary' + (ok && dmg >= S.hp ? ' deadly' : ''), () => act(() => fightMonster(c, true)), !ok);
      }
      btn('✊ Fight barehanded', `Take ${c.value} damage · HP ${S.hp} → ${hpAfter(c.value)}` + (S.weapon && weaponUsable(c) ? ' · keeps weapon fresh' : ''),
        (c.value >= S.hp ? 'deadly' : 'danger') + (!S.weapon || !weaponUsable(c) ? ' primary' : ''), () => act(() => fightMonster(c, false)));
    } else if (c.type === 'weapon') {
      els.sheetType.innerHTML = `♦ Weapon · reduces damage by <b>${c.value}</b>`;
      btn(`🗡️ Equip ${c.name}`, S.weapon ? `Discards your ${S.weapon.name} (${S.weapon.value})${S.kills.length ? ' and its kills' : ''}` : 'Arm yourself', 'primary gold', () => act(() => equipWeapon(c)));
    } else {
      els.sheetType.innerHTML = `♥ Potion · heals <b>${c.value}</b>`;
      if (S.potionUsed) {
        btn('🫗 Pour it out', 'You already drank a potion this room — no effect', 'muted', () => act(() => drinkPotion(c)));
      } else {
        const heal = Math.min(c.value, MAX_HP - S.hp);
        btn('🧪 Drink', heal ? `Heal ${heal} · HP ${S.hp} → ${S.hp + heal}` : 'Already at full health — wasted', 'primary heal', () => act(() => drinkPotion(c)));
      }
    }
    btn('Back', '', 'ghost', closeSheet);
    els.sheet.classList.add('open');
    c.el.classList.add('selected');
  }

  function closeSheet() {
    els.sheet.classList.remove('open');
    document.querySelectorAll('.card.selected').forEach(e => e.classList.remove('selected'));
  }

  els.room.addEventListener('click', e => {
    const el = e.target.closest('.card');
    if (!el || !S) return;
    const c = S.room.find(x => x && x.el === el);
    if (c) onCardTap(c);
  });
  $('sheetBackdrop').addEventListener('click', closeSheet);
  els.avoid.addEventListener('click', () => { FX.Sound.init(); flee(); });

  // ---------------- Game flow ----------------
  function score(won) {
    if (won) {
      let s = S.hp;
      if (S.hp === MAX_HP && S.lastResolved && S.lastResolved.type === 'potion') s += S.lastResolved.value;
      return s;
    }
    const left = [...S.deck, ...roomCards()].filter(c => c.type === 'monster').reduce((a, c) => a + c.value, 0);
    return -left;
  }

  async function gameOver(won) {
    S.over = true;
    busy = true;
    const sc = score(won);
    localStorage.removeItem(SAVE_KEY);
    const best = Number(localStorage.getItem('scoundrel.best') ?? -Infinity);
    const isBest = sc > best || localStorage.getItem('scoundrel.best') === null;
    if (isBest) localStorage.setItem('scoundrel.best', sc);
    const stats = JSON.parse(localStorage.getItem('scoundrel.stats') || '{"played":0,"won":0}');
    stats.played++; if (won) stats.won++;
    localStorage.setItem('scoundrel.stats', JSON.stringify(stats));
    updateHud();
    if (won) {
      FX.Sound.play('win');
      FX.confetti();
      setTimeout(FX.confetti, 700);
    } else {
      FX.Sound.play('death');
      document.body.classList.add('dead');
      FX.buzz([100, 80, 300]);
    }
    await wait(won ? 600 : 1400);
    els.endScreen.querySelector('.end-icon').textContent = won ? '🏆' : '💀';
    els.endScreen.querySelector('.end-title').textContent = won ? 'Dungeon Cleared!' : 'You Have Fallen';
    els.endScreen.querySelector('.end-sub').textContent = won
      ? `You escaped with ${S.hp} HP after ${S.roomNo} rooms.`
      : `Slain in room ${S.roomNo}. ${-sc} points of monsters still lurk below.`;
    els.endScreen.querySelector('.end-score').textContent = sc > 0 ? `+${sc}` : sc;
    els.endScreen.querySelector('.end-best').textContent = isBest ? '★ New best score!' : `Best: ${localStorage.getItem('scoundrel.best')}`;
    els.endScreen.querySelector('.end-stats').textContent = `Escapes: ${stats.won} / ${stats.played} delves`;
    els.endScreen.classList.toggle('won', won);
    els.endScreen.classList.add('open');
  }

  async function newGame() {
    closeSheet();
    els.endScreen.classList.remove('open');
    els.menu.classList.remove('open');
    document.body.classList.remove('dead');
    S = {
      deck: newDeck(), room: [null, null, null, null], weapon: null, kills: [], hp: MAX_HP,
      discardCount: 0, potionUsed: false, avoidedLast: false, resolvedThisRoom: 0, roomNo: 0,
      lastResolved: null, over: false,
    };
    busy = true;
    renderAll();
    await wait(250);
    await dealRoom();
    busy = false;
    updateHud();
    save();
  }

  // ---------------- Menu ----------------
  function syncToggles() {
    $('optSound').checked = FX.Sound.on;
    $('optEqual').checked = settings.equalAllowed;
    $('optQuick').checked = settings.quick;
    $('optTable').checked = settings.cardTable;
    const best = localStorage.getItem('scoundrel.best');
    $('menuBest').textContent = best === null ? '—' : best;
  }
  $('menuBtn').addEventListener('click', () => { FX.Sound.init(); syncToggles(); els.menu.classList.add('open'); });
  $('menuClose').addEventListener('click', () => els.menu.classList.remove('open'));
  $('menu').addEventListener('click', e => { if (e.target === els.menu) els.menu.classList.remove('open'); });
  $('optSound').addEventListener('change', e => { FX.Sound.on = e.target.checked; localStorage.setItem('scoundrel.sound', e.target.checked ? 'on' : 'off'); });
  $('optEqual').addEventListener('change', e => { settings.equalAllowed = e.target.checked; localStorage.setItem('scoundrel.equal', e.target.checked ? 'on' : 'off'); if (S) updateHud(); });
  $('optQuick').addEventListener('change', e => { settings.quick = e.target.checked; localStorage.setItem('scoundrel.quick', e.target.checked ? 'on' : 'off'); });
  $('optTable').addEventListener('change', e => {
    if (busy && S && !S.over) { e.target.checked = settings.cardTable; return; }  // mid-animation
    settings.cardTable = e.target.checked;
    localStorage.setItem('scoundrel.view', e.target.checked ? 'cards' : 'walk');
    applyView();
    if (S) renderAll();
  });
  function applyView() {
    document.body.classList.toggle('walk', walking());
    els.avoid.querySelector('small').textContent = walking() ? 'They\'ll be waiting deeper in' : 'Cards go to the bottom of the deck';
    Scene.resize();
    fit();
  }
  $('newGameBtn').addEventListener('click', () => {
    if (S && !S.over && S.resolvedThisRoom + S.roomNo > 1 && !confirm('Abandon this delve and start a new one?')) return;
    newGame();
  });
  $('againBtn').addEventListener('click', newGame);
  $('rulesBtn').addEventListener('click', () => $('rules').classList.toggle('open'));

  document.body.classList.toggle('walk', walking());

  // Size cards from the space actually available, so nothing overlaps
  // (iOS home-screen apps report dvh/vh unreliably).
  function fit() {
    const root = document.documentElement.style;
    const H = els.app.clientHeight;
    const wcw = Math.max(58, Math.min(100, H * 0.105));
    root.setProperty('--wcw', wcw + 'px');
    const r = els.room.getBoundingClientRect();
    const gapY = 12, gapX = 14;
    const byW = Math.min(els.app.clientWidth - 20, 540) / 2 - gapX / 2;
    if (walking()) {
      const sh = Math.floor((r.height - 6) / 2);
      const sw = Math.max(70, Math.floor(Math.min(byW + 4, sh / 1.12, 250)));
      root.setProperty('--cw', sw + 'px');
      root.setProperty('--ch', Math.min(sh, Math.floor(sw * 1.3)) + 'px');
      Scene.setHorizon(r.top + r.height * 0.2);
    } else {
      const byH = (r.height - gapY - 4) / 2 / 1.4;
      root.setProperty('--cw', Math.max(60, Math.floor(Math.min(byH, byW, 210))) + 'px');
      root.removeProperty('--ch');
    }
    layoutKills();
  }
  // Re-fit whenever anything changes size: the screen settling on launch,
  // web fonts loading (which changes the header height), rotation, etc.
  let fitQueued = false;
  const queueFit = () => { if (fitQueued) return; fitQueued = true; requestAnimationFrame(() => { fitQueued = false; fit(); }); };
  if ('ResizeObserver' in window) {
    const ro = new ResizeObserver(queueFit);
    [els.app, els.room, document.querySelector('.hud'), document.querySelector('.room-title'),
     document.querySelector('.controls'), document.querySelector('.weapon-zone')].forEach(e => e && ro.observe(e));
  }
  window.addEventListener('resize', queueFit);
  window.addEventListener('orientationchange', () => setTimeout(fit, 300));
  window.addEventListener('pageshow', queueFit);
  if (window.visualViewport) visualViewport.addEventListener('resize', queueFit);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit);
  fit();
  [100, 400, 1000].forEach(t => setTimeout(fit, t));

  // ---------------- Boot ----------------
  // fetch every sprite up front so nothing pops in mid-fight
  for (const s of ['S', 'C']) for (let v = 2; v <= 14; v++) new Image().src = artSrc(s, v);
  for (const s of ['D', 'H']) for (let v = 2; v <= 10; v++) new Image().src = artSrc(s, v);
  applyView();
  const saved = load();
  if (saved) {
    S = saved;
    renderAll();
  } else {
    newGame();
    if (!localStorage.getItem('scoundrel.seenRules')) {
      localStorage.setItem('scoundrel.seenRules', '1');
      syncToggles();
      $('rules').classList.add('open');
      els.menu.classList.add('open');
    }
  }

  // test hook
  window.__scoundrel = { get state() { return S; }, get busy() { return busy; }, newGame };
})();
