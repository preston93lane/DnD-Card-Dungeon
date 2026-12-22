// Card content for Scoundrel: Card Dungeon.
// Black suits are monsters (2–14, J=11 Q=12 K=13 A=14), diamonds are weapons (2–10),
// hearts are healing potions (2–10). Red face cards and red aces are removed.

const MONSTERS = {
  // ♠ Spades — the Undead & the Shadow-touched
  S: {
    2:  { name: 'Bone Rat',        art: '🐀', flavor: 'Gnaws on what the last adventurer left behind.' },
    3:  { name: 'Crypt Bat',       art: '🦇', flavor: 'A shriek in the dark, then teeth.' },
    4:  { name: 'Skeleton',        art: '💀', flavor: 'Rattling, relentless, held together by spite.' },
    5:  { name: 'Ghoul',           art: '🧟', flavor: 'Hungers for the warmth it no longer has.' },
    6:  { name: 'Phantom',         art: '👻', flavor: 'Your torch flickers whenever it draws near.' },
    7:  { name: 'Tomb Spider',     art: '🕷️', flavor: 'Its webs are older than the crypt itself.' },
    8:  { name: 'Wraith',          art: '🌑', flavor: 'A hole in the world shaped like a man.' },
    9:  { name: 'Vampire',         art: '🧛', flavor: 'Charming, ancient, and very, very thirsty.' },
    10: { name: 'Necromancer',     art: '🧙', flavor: 'Every fallen foe is a future servant.' },
    11: { name: 'Headless Knight', art: '🎃', flavor: 'Still searching. Still swinging.' },
    12: { name: 'Banshee Queen',   art: '👸', flavor: 'Her wail is the last song you\'ll hear.' },
    13: { name: 'Lich King',       art: '☠️', flavor: 'Death was merely a career change.' },
    14: { name: 'Shadow Dragon',   art: '🐉', flavor: 'The darkness at the bottom of the dungeon breathes.' },
  },
  // ♣ Clubs — Beasts & Brutes
  C: {
    2:  { name: 'Ooze',            art: '🦠', flavor: 'Dissolves boots. Then feet.' },
    3:  { name: 'Goblin',          art: '👺', flavor: 'Small, sneaky, and armed with a rusty fork.' },
    4:  { name: 'Pit Viper',       art: '🐍', flavor: 'Coiled in the bones of the careless.' },
    5:  { name: 'Dire Wolf',       art: '🐺', flavor: 'Where there is one, the pack is listening.' },
    6:  { name: 'Giant Scorpion',  art: '🦂', flavor: 'Its tail has ended a thousand quests.' },
    7:  { name: 'Orc Brute',       art: '👹', flavor: 'Answers every question with a club.' },
    8:  { name: 'Cave Bear',       art: '🐻', flavor: 'You are in its den. It is not pleased.' },
    9:  { name: 'Troll',           art: '🧌', flavor: 'Cut it, and it grows back angrier.' },
    10: { name: 'Kraken',          art: '🦑', flavor: 'The flooded vault was never empty.' },
    11: { name: 'Minotaur',        art: '🐂', flavor: 'Lord of the labyrinth. Hates visitors.' },
    12: { name: 'Basilisk',        art: '🦎', flavor: 'Don\'t look. Don\'t look. Don\'t look.' },
    13: { name: 'Hydra',           art: '🐲', flavor: 'Nine heads, nine grudges.' },
    14: { name: 'Ancient Behemoth',art: '🦖', flavor: 'The dungeon was built to keep it in.' },
  },
};

const WEAPONS = {
  2:  { name: 'Rusty Dagger',   art: '🗡️', flavor: 'Better than bare knuckles. Barely.' },
  3:  { name: 'Hunting Bow',    art: '🏹', flavor: 'Strike first, from a safe distance.' },
  4:  { name: 'Hand Axe',       art: '🪓', flavor: 'Chops wood. Chops goblins.' },
  5:  { name: 'Iron Spear',     art: '🔱', flavor: 'Keeps the teeth at arm\'s length.' },
  6:  { name: 'Spiked Flail',   art: '⛓️', flavor: 'Unwieldy, unpredictable, unforgettable.' },
  7:  { name: 'Knight\'s Sword',art: '⚔️', flavor: 'Forged for heroes. Today, that\'s you.' },
  8:  { name: 'Warhammer',      art: '🔨', flavor: 'Armor is merely a suggestion.' },
  9:  { name: 'Storm Staff',    art: '⚡', flavor: 'Crackles with the fury of the sky.' },
  10: { name: 'Holy Avenger',   art: '✨', flavor: 'A legendary blade that hums near evil.' },
};

const POTIONS = {
  2:  { name: 'Bandage Tonic',     flavor: 'A sip and a prayer.' },
  3:  { name: 'Herbal Draught',    flavor: 'Bitter roots, gentle relief.' },
  4:  { name: 'Minor Vial',        flavor: 'Takes the edge off a bad day.' },
  5:  { name: 'Healing Potion',    flavor: 'Standard issue for any sensible adventurer.' },
  6:  { name: 'Alchemist\'s Brew', flavor: 'Fizzes, smokes, and works wonders.' },
  7:  { name: 'Greater Potion',    flavor: 'Warmth floods your veins.' },
  8:  { name: 'Troll Blood Tonic', flavor: 'Wounds knit closed before your eyes.' },
  9:  { name: 'Phoenix Draught',   flavor: 'Tastes like sunrise and second chances.' },
  10: { name: 'Elixir of Life',    flavor: 'A legend in a bottle. Drink deep.' },
};

const SUIT_SYMBOL = { S: '♠', C: '♣', D: '♦', H: '♥' };
const RANK_LABEL = v => ({ 11: 'J', 12: 'Q', 13: 'K', 14: 'A' }[v] || String(v));

// Potion bottles grow with their value: tiny vial → hulking flask.
function potionSVG(v) {
  const t = (v - 2) / 8;                  // 0 … 1
  const s = 0.5 + 0.5 * t;                // bottle scale
  const fill = 0.35 + 0.55 * t;           // liquid level
  // colour: pale rose → deep crimson → radiant gold-pink for the elixir
  const hues = ['#ff9fb6', '#ff7a98', '#ff5c80', '#f43f6b', '#e62e5c', '#d61f4f', '#c4123f', '#ff3d6e', '#ffd166'];
  const liquid = hues[v - 2];
  const glow = v >= 9 ? '#ffe6a0' : '#ff8fab';
  const id = 'p' + v + Math.random().toString(36).slice(2, 7);
  const bodyTop = 46, bodyBottom = 96;
  const liquidY = bodyBottom - (bodyBottom - bodyTop) * fill;
  const bubbles = Array.from({ length: 3 + Math.round(t * 5) }, (_, i) => {
    const cx = 34 + ((i * 37) % 32);
    const r = 1.2 + (i % 3) * 0.8;
    const dur = (1.6 + (i % 4) * 0.5).toFixed(2);
    const delay = (i * 0.37).toFixed(2);
    return `<circle class="bubble" cx="${cx}" cy="92" r="${r}" style="animation-duration:${dur}s;animation-delay:${delay}s"/>`;
  }).join('');
  return `
<svg class="potion-svg" viewBox="0 0 100 110" style="--ps:${s}">
  <defs>
    <clipPath id="${id}c"><path d="M40 20 h20 v18 q22 10 22 32 a32 32 0 0 1 -64 0 q0 -22 22 -32 z"/></clipPath>
    <radialGradient id="${id}g" cx="50%" cy="65%" r="60%">
      <stop offset="0%" stop-color="${glow}" stop-opacity=".9"/>
      <stop offset="100%" stop-color="${glow}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="${id}l" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="${liquid}" stop-opacity=".95"/>
      <stop offset="100%" stop-color="${liquid}" stop-opacity=".75"/>
    </linearGradient>
  </defs>
  <g class="potion-body">
    <ellipse cx="50" cy="72" rx="46" ry="38" fill="url(#${id}g)" class="potion-glow"/>
    <g clip-path="url(#${id}c)">
      <rect x="0" y="0" width="100" height="110" fill="rgba(255,255,255,.08)"/>
      <path class="liquid" fill="url(#${id}l)" d="M0 ${liquidY} q12 -4 25 0 t25 0 t25 0 t25 0 V110 H0 z"/>
      <g fill="rgba(255,255,255,.75)">${bubbles}</g>
    </g>
    <path d="M40 20 h20 v18 q22 10 22 32 a32 32 0 0 1 -64 0 q0 -22 22 -32 z" fill="none" stroke="rgba(255,255,255,.85)" stroke-width="2.5"/>
    <path d="M30 60 q-4 10 0 22" stroke="rgba(255,255,255,.6)" stroke-width="3" fill="none" stroke-linecap="round"/>
    <rect x="37" y="10" width="26" height="12" rx="3" fill="#8b5a2b" stroke="#5c3a1a" stroke-width="1.5"/>
    ${v >= 8 ? `<path d="M50 4 l2 4 4 1 -4 1 -2 4 -2 -4 -4 -1 4 -1z" fill="#ffe08a" class="twinkle"/>` : ''}
  </g>
</svg>`;
}
