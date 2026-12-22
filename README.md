# Bobby Fischer bot

A chess bot for your browser that tries to play like Bobby Fischer. Who gets White is decided at random each game.

**Play it:** https://duckyisc00l.github.io/bobby-fischer-bot/

## How it picks a move

1. Each game it is the Fischer of one year, and the page says which. If Fischer ever had the position on the board, it plays one of his real moves there (from 825 of his games, 1955 to 1992). The first two moves are drawn, each as often as Fischer played it around that year, so the openings vary from game to game. After that it plays the one that fits the year best.
2. Otherwise Stockfish 19 looks at the position for about 3 seconds, while two networks say what strong players would do there: a big one from Leela Chess Zero that ChessDS trained further on grandmaster games, and Maia-3.
3. A picker that has studied all of Fischer's own decisions weighs this up and chooses. It also likes positions that lead back to his real games.

There is no fixed limit on what a move may give up. In tests its moves cost 0.07 of a pawn on average by Stockfish's reckoning, and about 1 in 100 cost more than a pawn.

The networks are a 137 MB download, and the board stays shut until all of it has arrived. The browser keeps it, so later visits start within seconds. A broken download carries on where it stopped. If a device can't hold the big network, he plays with Maia-3 alone and the page says so.

You can pre-move while he is thinking, several moves ahead if you like. They are played as soon as he has moved, for as long as they are legal. Tap an empty square to undo them. A pre-moved pawn becomes a queen.

The game you are playing is kept on your device, so you can close or refresh the page and carry on later. Tap Bobby to give up or offer a draw.

On a phone you can add the page to your Home Screen, where it opens full screen like an app.

Moves, captures, castling, checks, promotions, pre-moves and the end of the game each have their own sound. The page makes them itself (`source/sfx.js`), so there is nothing extra to download.

At the bottom of the page is everyone who has won or lost against him on the website, since 22 December 2026.

### How he behaves

Everything besides his moves follows the real Fischer too, as far as that can be looked up or measured. The code is in `source/bobby.js` and `source/talk.js`, and the measuring in `source/behaviour/`.

**What he says.** Lines in quotation marks are his own words, with the year underneath. The rest is written for the bot and sticks to facts from his life and his games. He only says what the Fischer of that year could have said. He doesn't jeer: Alexander Kotov, who watched him in Stockholm in 1962, [found him reserved and never sarcastic](https://www.chess.com/blog/Spektrowski/quotrobert-fischer-as-he-isquot-an-article-by-alexander-kotov) towards the people he played. One line is neither his nor a fact: the greeting on a first visit, which comes from the video this page is modelled on.

**How long he thinks.** In Reykjavik in 1972 a visitor, Lawrence Stevens, [wrote down his clock](https://en.chessbase.com/post/bobby-fischer-in-iceland-45-years-ago-5) after every move of games 3, 4 and 5. That gives 97 timed moves: 3.2 minutes on average, nearly half within a minute, 1 in 14 ten minutes or longer. He thought longest where the big network finds the choice most open (correlation 0.55). The bot follows that line with the same scatter, and one of his minutes takes 0.8 seconds. Games that are already decided go faster, which is a guess.

**When he resigns.** Measured on 91 lost games. The worse it stands, the likelier he gives up at each turn. The bot does the same from move 13 on, once it has been worse than −3 for two turns running:

| Pawns behind | 3 to 4 | 4 to 5 | 5 to 6 | 6 to 8 | 8 to 11 | 11 to 15 | over 15 |
|---|---|---|---|---|---|---|---|
| Resigns at a turn | 3% | 6% | 8% | 13% | 17% | 38% | 45% |

**When he takes a draw.** Measured on 241 agreed draws. In a level position, this is how often a game was agreed drawn at a turn of his:

| Move | 10 to 19 | 20 to 24 | 25 to 29 | 30 to 34 | 35 to 44 | 45 to 59 | 60 on |
|---|---|---|---|---|---|---|---|
| Up to 1962 | 0.8% | 2.0% | 4.0% | 3.3% | 4.1% | 9.1% | 7.3% |
| 1963 to 1972 | 0% | 0% | 2.5% | 3.8% | 5.0% | 8.9% | 11.7% |

From 1963 on there is not one agreed draw under 20 moves in these records. Offers that were turned down are not recorded, so the bot has to guess there: an offer of yours counts as much as eight ordinary turns, and it says yes more readily when it is losing. It offers a draw itself half as often as the table says.

**His habits.** In 1972 he is often late, as he was [by 7 minutes](https://www.chess.com/article/view/fischer-spassky-1972-highlights), [12](https://vault.si.com/vault/1972/08/14/how-to-cook-a-russian-goose) and [17](https://content.time.com/time/magazine/article/0,9171,906350,00.html), and he turns in the [swivel chair he had flown in](https://content.time.com/time/magazine/article/0,9171,906194,00.html). In 1962 he sometimes can't get a taxi, and in 1965 his moves come by teleprinter. Tapping about while he thinks disturbs him, because noise did. After the game he goes over it with you, as he did for hours with the people he played (Kotov again): he shows the move that cost you most, and what Stockfish would have played.

**Where the facts come from.** Results and events of each year: [Wikipedia](https://en.wikipedia.org/wiki/Bobby_Fischer), and the game records. His 17 suits, three beds with chess tables, learning Russian and the museum: Kotov. The smaller squares: [TIME](https://content.time.com/time/subscriber/article/0,33009,879162,00.html). The cameras: Sports Illustrated, linked above. Petrosian's draw offer in 1971: [The Province](https://bobby-fischer-1971.blogspot.com/2018/04/fischer-refuses-draw-wins-chess-final.html). The King's Gambit article: [American Chess Quarterly](https://en.wikipedia.org/wiki/American_Chess_Quarterly), 1961.

<details><summary>His own words, and where they are from</summary>

| Words | Said or written | Found at |
|---|---|---|
| “I just made the moves I thought were best.” | 1956, to a reporter after the Game of the Century | [Daily Telegraph, reprinted](https://chessdailynews.com/?p=345909) |
| “Overtaking the great David Bronstein!” | 1958, to journalists in Portorož | [ChessBase](https://en.chessbase.com/post/for-bobby-fischer-s-77th-birthday) |
| “They have nothing on me, those guys.” | Harper's Magazine, January 1962 | [Wikiquote](https://en.wikiquote.org/wiki/Bobby_Fischer) |
| “Still, chess is better!” | 1962, in Stockholm (translated from Russian) | Kotov, linked above |
| “When I was eleven, I just got good.” | About 1954, the interview is not dated | [ChessBase](https://en.chessbase.com/newsroom/post/my-70th-memorable-game) |
| “Best by test.” | My 60 Memorable Games, 1969 | Wikiquote |
| “Chess is my whole life.” | Life, 23 July 1971 | [Brad Darrach's article](https://www.chess.com/article/view/mr-fischer-demon-of-the-chess-world) |
| “…when you break his ego. That's where it's at.” | 1971, to Dick Cavett | [Sheila O'Malley](https://www.sheilaomalley.com/?p=43793) |
| “I am the best player in the world.” | Chess Digest, 1971 | Wikiquote |
| “I'm going to crush him!” | About Spassky, to Harry Benson | [Daily Beast](https://www.thedailybeast.com/bobby-fischer-remembered-author-harry-benson-recalls-their-friendship/) |
| “I'm not afraid of him, he's afraid of me.” | 1972, before the match | Wikiquote |
| “I don't believe in psychology. I believe in good moves.” | 1972, to the Washington Post | Sheila O'Malley, quoting a book |
| “…they can't kid themselves that they're so hot.” | CBS, April 1972 | [ChessBase](https://en.chessbase.com/post/bobby-fischer-60-minutes) |
| “Do you hear a noise?” | 1972, to Larry Evans | [Evans's article](https://www.chess.com/article/view/a-mystery-wrapped-in-an-enigma-1) |

The well-known “I like the moment when I break a man's ego” is not among them, because [he doesn't seem to have said it](https://www.chess.com/blog/SamCopeland/bobby-fischer-breaks-boris-spasskys-ego-best-of-the-70s-fischer-vs-spassky-1972-g6) in those words.

</details>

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
