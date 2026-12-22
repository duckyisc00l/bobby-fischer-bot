# Bobby Fischer bot

A chess bot for your browser that tries to play like Bobby Fischer. Who gets White is decided at random each game.

**Play it:** https://duckyisc00l.github.io/bobby-fischer-bot/

## How it picks a move

1. Each game it is the Fischer of one year, and the page says which. If Fischer ever had the position on the board, it plays one of his real moves there (from 825 of his games, 1955 to 1992). The first two moves are drawn, each as often as Fischer played it around that year, so the openings vary from game to game. After that it plays the one that fits the year best.
2. Otherwise Stockfish 19 looks at the position for about 3 seconds, while two networks say what strong players would do there: a big one from Leela Chess Zero that ChessDS trained further on grandmaster games, and Maia-3.
3. A picker that has studied all of Fischer's own decisions weighs this up and chooses. It also likes positions that lead back to his real games.

It resigns when it is completely lost. There is no fixed limit on what a move may give up. In tests its moves cost 0.07 of a pawn on average by Stockfish's reckoning, and about 1 in 100 cost more than a pawn.

The networks are a 137 MB download, and the board stays shut until all of it has arrived. The browser keeps it, so later visits start within seconds. A broken download carries on where it stopped. If a device can't hold the big network, he plays with Maia-3 alone and the page says so.

You can pre-move while he is thinking, several moves ahead if you like. They are played as soon as he has moved, for as long as they are legal. Tap an empty square to undo them. A pre-moved pawn becomes a queen.

The game you are playing is kept on your device, so you can close or refresh the page and carry on later. Tap Bobby to give up and start a new one.

On a phone you can add the page to your Home Screen, where it opens full screen like an app.

Moves, captures, castling, checks, promotions, pre-moves and the end of the game each have their own sound. The page makes them itself (`source/sfx.js`), so there is nothing extra to download.

At the bottom of the page is everyone who has won or lost against him on the website, since 22 December 2026.

His speech bubble reacts to the game. What he says is the bot's own chatter, apart from the lines in quotation marks, which are sayings attributed to Fischer.

### The scoreboard

When a game ends, the page sends its result and its moves to a small database at Supabase, together with a random key that the browser has made up. There are no names and no accounts. The first game a browser finishes earns it the next player number. Unfinished games are not counted. Giving up counts as a loss from the third move on.

The database does not simply believe the page. It plays the game through itself, and counts it only if every move is legal and the game really ended that way. That keeps out simple cheating, but not somebody who makes up a whole legal game.

The moves are kept only for games that Fischer did not win. Against floods of made-up games, the database also keeps a scrambled form of the sender's IP address, and deletes it with the first game that ends more than a day later. The key and the address are never shown to anybody.

`source/scoreboard.sql` sets all of it up in an empty Supabase project, and `source/wall.js` is the part in the page. A copy of the page on another address shows no scoreboard and sends nothing.

### How close is it?

How often it picks exactly the move Fischer played, on games it was not taught with and with the game itself taken out of its memory:

| | Whole games | After move six |
|---|---|---|
| 165 test games, with the networks as they are on the site | **72.7%** (71.5 to 73.9) | 71.2% |
| All 825 games, each one treated as unseen, full-size network | **71.6%** (71.1 to 72.2) | 69.7% |
| The same, only games where he was White | 72.3% (71.5 to 73.2) | 70.1% |
| The same, only games where he was Black | 70.8% (70.0 to 71.7) | 69.4% |

In brackets: the 95% range. Each game is scored with the bot as the Fischer of that game's year. For a drawn move, what counts is its chance of drawing the right one. The networks never saw any of these games. The second line is the safer estimate, because the 165 test games turned out a little easier than the rest.

## Credits

- [Stockfish 19](https://github.com/nmrugg/stockfish.js) and [Stockfish 10](https://github.com/niklasf/stockfish.js) (GPL v3)
- [Leela BT4, fine-tuned by ChessDS](https://huggingface.co/ChessDS/BT4_FT_ChessDS_Dec_26) (GPL v3 or later), based on BT4-it332 by the [Leela Chess Zero](https://lczero.org/) project. Changed here: squeezed from 736 to 114 MB, see `net/NOTICE.md`
- [Maia-3 23M](https://github.com/CSSLab/maia3) (GNU AGPL v3, see `net/LICENSE`): weights converted to 8 bits
- [Maia 1900](https://github.com/CSSLab/maia-chess) (GPL v3), changed here: retrained on grandmaster games, then on Fischer's
- The lettering in the speech bubble is [Oswald](https://github.com/googlefonts/OswaldFont) (SIL Open Font License, see `source/font/OFL.txt`)
- Game records from [PGN Mentor](https://www.pgnmentor.com/)

The rest of the code is under the GNU GPL v3 (see `LICENSE`), and its source is in `source/`. The licence does not cover the picture, board and piece images or music, which belong to their owners. This is a fan project and is not connected with Bobby Fischer's estate.
