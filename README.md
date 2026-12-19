# Scoundrel: Card Dungeon

A mobile-first web version of **Scoundrel**, the single-player roguelike card game designed by Zach Gage & Kurt Bieg. Fight through a dungeon made from a standard deck of cards.

**Play:** https://preston93lane.github.io/DnD-Card-Dungeon/ (on a phone, use *Add to Home Screen* for a full-screen app)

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
- A "forgiving weapons" house rule that lets a weapon also hit monsters equal to its last kill

## Tech
Plain HTML/CSS/JS with no build step. Animations use the Web Animations API plus a canvas particle system. Sounds are synthesized with WebAudio. Progress is saved to `localStorage`, so a closed tab picks up where you left off. The site deploys to GitHub Pages from `.github/workflows/pages.yml`.
