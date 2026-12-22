# Bobby Fischer bot

A chess bot for your browser that tries to play like Bobby Fischer. You are White.

**Play it:** https://duckyisc00l.github.io/bobby-fischer-bot/

## How it picks a move

1. If Fischer ever had the position on the board, it plays the move he chose most often there (825 of his games, 1955 to 1992).
2. Otherwise Stockfish 19 thinks for about 3 seconds, Maia-3 (a network trained on human games) guesses which moves a person would play, and a style model trained on Fischer's games helps pick between them. It never gives up more than 0.3 of a pawn against Stockfish's best move.
3. In close calls it steers towards positions from Fischer's real games. It resigns when it is completely lost.

Maia-3 is a 23 MB download that is kept for next time. Until it has loaded, a smaller network stands in.

### How close is it?

Tested on Fischer games it was not trained on, with those games removed from its memory:

- After move six: his exact move about 66% of the time (800 positions, give or take 2 points).
- Whole games, openings included: about 69%, estimated from those positions plus the first six moves of the same games.

Steering is not included in either figure.

## Credits

- [Stockfish 19](https://github.com/nmrugg/stockfish.js) and [Stockfish 10](https://github.com/niklasf/stockfish.js) (GPL v3)
- [Maia 1900](https://github.com/CSSLab/maia-chess) (GPL v3), changed here: retrained on grandmaster games, then on Fischer's
- [Maia-3 23M](https://github.com/CSSLab/maia3) (GNU AGPL v3, see `net/LICENSE`): weights converted to 8 bits, run by `source/net.c`
- Game records from [PGN Mentor](https://www.pgnmentor.com/)

The rest of the code is under the GNU GPL v3 (see `LICENSE`), and its source is in `source/`. The licence does not cover the picture, board and piece images or music, which belong to their owners. This is a fan project and is not connected with Bobby Fischer's estate.
