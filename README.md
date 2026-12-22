# Bobby Fischer bot

A chess bot for your browser that tries to play like Bobby Fischer. You are White.

**Play it:** https://duckyisc00l.github.io/bobby-fischer-bot/

## How it picks a move

1. If Fischer ever had the position on the board, it plays a move he really chose there (825 of his games, 1955 to 1992).
2. Otherwise Stockfish finds the strongest moves, a small network guesses which ones a human would play, and a style model trained on Fischer's games picks between them. It never gives up more than 0.3 of a pawn against Stockfish's best move.

On about 2,050 positions from Fischer games it was not trained on, it chose his exact move about 62% of the time.

## Credits

- [Stockfish 19](https://github.com/nmrugg/stockfish.js) and [Stockfish 10](https://github.com/niklasf/stockfish.js) (GPL v3)
- [Maia 1900](https://github.com/CSSLab/maia-chess) (GPL v3), changed here: retrained on grandmaster games, then on Fischer's
- Game records from [PGN Mentor](https://www.pgnmentor.com/)

The code is under the GNU GPL v3 (see `LICENSE`), and its source is in `source/`. The licence does not cover the picture, board and piece images or music, which belong to their owners. This is a fan project and is not connected with Bobby Fischer's estate.
