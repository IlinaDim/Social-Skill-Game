# Social-Skill-Game
A browser-based board game where players answer social skills prompts to place pawns on a 7×7 grid. The first player to connect 4 or 5 in a row (horizontally, vertically, or diagonally) wins.

---

## Files

| File | Purpose |
|---|---|
| `index.html` | Main game — open this in a browser to play |
| `styles.css` | All visual styling — must be in the same folder as index.html |
| `server.py` | Optional Python server that adds save/load support |

---

## How to Play

**Option 1 — No setup required**
Just open `index.html` in any modern browser. Make sure `styles.css` is in the same folder.

**Option 2 — With the save/load server**
1. Install Python 3 if you don't have it
2. Open a terminal and navigate to this folder
3. Run: `python server.py`
4. Open your browser and go to: `http://localhost:8080`

---

## Setup Screen

Before the game starts, each player chooses:
- **Win condition** — connect 4 in a row or 5 in a row
- **Number of players** — 2, 3, or 4
- **Name** — or leave blank for a default (Player 1, Player 2, etc.)
- **Color** — Red, Purple, Green, or Blue (each color can only be claimed by one player)

---

## Gameplay

1. On your turn, click any empty cell on the board to read its prompt
2. Answer the prompt out loud with the group
3. Click **"I've answered, please place my pawn"** to place your pawn on that cell
4. Alternatively, drag your pawn from the player panel at the bottom directly onto any empty cell
5. The sidebar on the left lets you jump to any prompt by page (1–10, 11–20, etc.)
6. Answered cells are marked with a strikethrough in the sidebar

The first player to get 4 (or 5) pawns in a row wins — the winning cells will pulse gold to highlight the line.

---

## Customising the Prompts

All 49 prompts are stored in the `PROMPTS` array near the top of the `<script>` section in `index.html`. Replace any of the placeholder values (like `"q2"`, `"q3"`) with your own prompt text.

```js
const PROMPTS = [
    "Your first prompt goes here...",
    "Your second prompt goes here...",
    // ... 47 more
];
```

---

## Browser Support

Works in any modern browser (Chrome, Firefox, Safari, Edge). No internet connection required once the page has loaded, except for loading the Google Fonts.
