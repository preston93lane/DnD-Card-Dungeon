# Scoundrel: Card Dungeon

A mobile-first web version of **Scoundrel**, the single-player roguelike card game designed by Zach Gage & Kurt Bieg. Fight through a dungeon made from a standard deck of cards.

**Play:** https://preston93lane.github.io/DnD-Card-Dungeon/ (on a phone, use *Add to Home Screen* for a full-screen app)

## Two ways to view it
- **Walk the dungeon** (default): monsters, weapons and potions stand in the corridor ahead of you. Tap one to fight it, pick it up or drink it, then walk on to the next room.
- **Card table**: the classic layout. Switch in the menu (☰). Both views share the same rules and saved game.

## The original version
The first release, with its emoji card art, is still playable at https://preston93lane.github.io/DnD-Card-Dungeon/classic/ (also linked from the menu). It keeps its own saved game. Its files live in `classic/`.

## The cards
- **♠ Spades: Undead.** Bone Rat (2) up to the Shadow Dragon (A = 14)
- **♣ Clubs: Beasts & Brutes.** Ooze (2) up to the Ancient Behemoth (A = 14)
- **♦ Diamonds: Weapons.** Rusty Dagger (2) up to the Holy Avenger (10)
- **♥ Hearts: Potions.** The bottle grows bigger and fuller with its value, from a tiny Bandage Tonic (2) to the Elixir of Life (10)

## Rules in brief
Start with 20 HP. Each room has 4 cards. Face 3 of them; the 4th carries into the next room. You may flee a room before touching it, but not two rooms in a row. Weapons reduce damage by their value. Once a weapon slays a monster, it can only slay weaker monsters after that. You can drink one potion per room. Clear the deck to win.

Open the in-game menu (☰) for the full rules and options:
- Sound effects
- Quick play
- Card table view
- A "forgiving weapons" house rule that lets a weapon also hit monsters equal to its last kill

## Art
All the art is modelled and rendered by Python scripts that drive [Blender](https://www.blender.org). The rendered images are committed in `assets/art/`, so you only need this to change the art:

```bash
pip install bpy pillow        # Blender as a Python module
cd tools/art
python render.py C9 D10       # re-render some sprites (no arguments = all of them)
python scene.py               # re-render the walking corridor
```

- `monsters.py` has one function per monster, keyed by card (`S14` is the Ace of Spades)
- `items.py` has the weapons, potions and fist
- `scene.py` is the corridor, and `kit.py` holds the shared shapes, materials and lighting

To look at a model in the Blender app and orbit around it:

```bash
blender --python tools/art/view.py -- C8
```

After changing images, bump `ART_VERSION` in `js/data.js` (and the `?v=` in `js/scene.js` for the corridor) so phones fetch the new ones.

## Tech
Plain HTML/CSS/JS with no build step. Animations use the Web Animations API plus a canvas particle system. Sounds are synthesized with WebAudio. Progress is saved to `localStorage`, so a closed tab picks up where you left off. The site deploys to GitHub Pages from `.github/workflows/pages.yml`.
