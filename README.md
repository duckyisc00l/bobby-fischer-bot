# Bobby Fischer bot: the lab

Working branch. The website is on the `gh-pages` branch.

GitHub's machines study the positions of Fischer's real games here:

1. Stockfish 19 looked at every decision he made (results: branch `lab-results`).
2. A Leela Chess Zero network fine-tuned on grandmaster games by ChessDS ([BT4_FT_ChessDS_Dec_26](https://huggingface.co/ChessDS/BT4_FT_ChessDS_Dec_26), GPL-3.0-or-later) says what it would play (results: branch `lab-results-big`).

The answers teach the bot which of the good moves Fischer would choose.
