// Card content for Scoundrel: Card Dungeon.
// Black suits are monsters (2–14, J=11 Q=12 K=13 A=14), diamonds are weapons (2–10),
// hearts are healing potions (2–10). Red face cards and red aces are removed.

const MONSTERS = {
  // ♠ Spades — the Undead & the Shadow-touched
  S: {
    2:  { name: 'Bone Rat',        flavor: 'Gnaws on what the last adventurer left behind.' },
    3:  { name: 'Crypt Bat',       flavor: 'A shriek in the dark, then teeth.' },
    4:  { name: 'Skeleton',        flavor: 'Rattling, relentless, held together by spite.' },
    5:  { name: 'Ghoul',           flavor: 'Hungers for the warmth it no longer has.' },
    6:  { name: 'Phantom',         flavor: 'Your torch flickers whenever it draws near.' },
    7:  { name: 'Tomb Spider',     flavor: 'Its webs are older than the crypt itself.' },
    8:  { name: 'Wraith',          flavor: 'A hole in the world shaped like a man.' },
    9:  { name: 'Vampire',         flavor: 'Charming, ancient, and very, very thirsty.' },
    10: { name: 'Necromancer',     flavor: 'Every fallen foe is a future servant.' },
    11: { name: 'Headless Knight', flavor: 'Still searching. Still swinging.' },
    12: { name: 'Banshee Queen',   flavor: 'Her wail is the last song you\'ll hear.' },
    13: { name: 'Lich King',       flavor: 'Death was merely a career change.' },
    14: { name: 'Shadow Dragon',   flavor: 'The darkness at the bottom of the dungeon breathes.' },
  },
  // ♣ Clubs — Beasts & Brutes
  C: {
    2:  { name: 'Ooze',            flavor: 'Dissolves boots. Then feet.' },
    3:  { name: 'Goblin',          flavor: 'Small, sneaky, and armed with a rusty fork.' },
    4:  { name: 'Pit Viper',       flavor: 'Coiled in the bones of the careless.' },
    5:  { name: 'Dire Wolf',       flavor: 'Where there is one, the pack is listening.' },
    6:  { name: 'Giant Scorpion',  flavor: 'Its tail has ended a thousand quests.' },
    7:  { name: 'Orc Brute',       flavor: 'Answers every question with a club.' },
    8:  { name: 'Cave Bear',       flavor: 'You are in its den. It is not pleased.' },
    9:  { name: 'Troll',           flavor: 'Cut it, and it grows back angrier.' },
    10: { name: 'Kraken',          flavor: 'The flooded vault was never empty.' },
    11: { name: 'Minotaur',        flavor: 'Lord of the labyrinth. Hates visitors.' },
    12: { name: 'Basilisk',        flavor: 'Don\'t look. Don\'t look. Don\'t look.' },
    13: { name: 'Hydra',           flavor: 'Nine heads, nine grudges.' },
    14: { name: 'Ancient Behemoth',art: '🦖', flavor: 'The dungeon was built to keep it in.' },
  },
};

const WEAPONS = {
  2:  { name: 'Rusty Dagger',   flavor: 'Better than bare knuckles. Barely.' },
  3:  { name: 'Hunting Bow',    flavor: 'Strike first, from a safe distance.' },
  4:  { name: 'Hand Axe',       flavor: 'Chops wood. Chops goblins.' },
  5:  { name: 'Iron Spear',     flavor: 'Keeps the teeth at arm\'s length.' },
  6:  { name: 'Spiked Flail',   flavor: 'Unwieldy, unpredictable, unforgettable.' },
  7:  { name: 'Knight\'s Sword',art: '⚔️', flavor: 'Forged for heroes. Today, that\'s you.' },
  8:  { name: 'Warhammer',      flavor: 'Armor is merely a suggestion.' },
  9:  { name: 'Storm Staff',    flavor: 'Crackles with the fury of the sky.' },
  10: { name: 'Holy Avenger',   flavor: 'A legendary blade that hums near evil.' },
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

// Sprites are rendered from tools/art (Blender). File names are suit + value.
const ART_VERSION = 4;
const artSrc = (suit, value) => `assets/art/${suit}${value}.webp?v=${ART_VERSION}`;
const FIST_SRC = `assets/art/FIST.webp?v=${ART_VERSION}`;
