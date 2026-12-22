# The networks in this folder

**`big-*.bin`** is Leela BT4, fine-tuned by ChessDS: a modified version of [BT4_FT_ChessDS_Dec_26](https://huggingface.co/ChessDS/BT4_FT_ChessDS_Dec_26) by ChessDS (Albert W. Hamood), which is itself a fine-tune of BT4-it332 from the [Leela Chess Zero](https://lczero.org/) project and its contributors. Licence: GNU GPL, version 3 or later (see `../LICENSE`).

Changed for this site on 22 December 2026: the weights were rounded from 32 bits to between 4 and 8 bits each, the two players' ratings were fixed at 2780 and 2620 and built into the weights, and the file was cut into parts. The programs that did this and that run it are in `../source/nets/` (`gptq.py`, `big.c`, `cut.py`). Neither ChessDS nor the Leela Chess Zero project made, reviewed or endorsed this version.

**`maia-*.bin`** is Maia-3 23M by the [Maia team](https://github.com/CSSLab/maia3). Licence: GNU AGPL, version 3 (see `LICENSE`). Changed for this site on 21 and 22 December 2026: the weights were rounded to 8 bits and cut into parts (`../source/nets/packnets.py`, `nets.c`, `cut.py`).
