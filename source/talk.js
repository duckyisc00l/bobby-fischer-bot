// ---- what he says ---- Lines in “quotation marks” are the real Fischer's own words, with the year underneath. The rest is the bot speaking for
// him, and it sticks to what he really did (the README says where all of it comes from). At the board he was polite, so there is no jeering.
// A line is a text, or [text, first year, last year, what stands under it]: he only says what the Fischer of that year could have said.
const ANY=9999,LINES={
 start:["Resign. You're only delaying the inevitable."],
 loading:["One moment. I'm going through my old games."],
 youwhite:["You have White this time.","You're White. Your move."],
 hewhite:["I'm White this time.","White for me. Good."],
 year:[["I'm thirteen. I just won the US Junior.",1956,1956],["I'm fourteen. I just won the US Open.",1957,1957],["I'm fifteen, and I'm a grandmaster now.",1958,1958],["I'm sixteen, and I'm in the Candidates.",1959,1959],
  ["Spassky and I just shared first at Mar del Plata.",1960,1960],["I just played all of Bled without losing a game.",1961,1961],["I won Stockholm without losing a game.",1962,1962],["Seven games in Poughkeepsie. Seven wins.",1963,1963],
  ["Eleven games for the US title. I won all eleven.",1964,1964],["I'm playing Havana from New York. By teleprinter.",1965,1965],["Seventeen games in Havana. Fifteen points.",1966,1966],["That's eight US titles now.",1967,1967],
  ["Netanya and Vinkovci. I was first in both.",1968,1968],["Eighteen and a half out of 23 at Palma.",1970,1970],["Taimanov, six nothing. Larsen, six nothing.",1971,1971],["I came here to play Spassky.",1972,1972],["It's been twenty years. Let's play.",1992,1992]],
 hello:[["“Overtaking the great David Bronstein!”",1958,1958,"1958, on his best moment at Portorož"],["“They have nothing on me, those guys.”",1962,1968,"1962, on the other top players"],["“I am the best player in the world.”",1971,1972,"1971, in Chess Digest"],
  ["“I'm going to crush him!”",1971,1972,"on Spassky, before their match"],["“I'm not afraid of him, he's afraid of me.”",1972,1992,"1972, on Spassky"]],
 late:[["I couldn't get a taxi.",1962,1962],["There was traffic.",1972,1972]],
 quit:["Good game.","Thanks for the game.","All right. Another one?"],
 back:["I've been sitting here the whole time.","I didn't get up.",["“Still, chess is better!”",1962,1968,"1962, after seeing a museum"]],
 noise:[["“Do you hear a noise?”",1972,1992,"1972, to a friend"],"Could it be a bit quieter?","Quiet, please. I'm thinking."],
 e4:[["“Best by test.”",0,ANY,"in his book, on opening with e4"]],
 d4:["Queen's pawn. I hardly ever open that way."],
 never:["Nobody ever played that against me.","That's new to me."],
 sicilian:["The Sicilian. I play that myself."],
 najdorf:["The Najdorf. That's my opening."],
 caro:[["The Caro-Kann. In '59 they all played that against me.",1959,ANY]],
 alekhine:[["Alekhine's Defense. I beat Spassky with that.",1972,ANY]],
 gambit:[["The King's Gambit? I wrote an article to bust that.",1961,ANY]],
 bookwon:["I beat {opp} from here in {yr}.","I had this against {opp} in {yr}. I won.","{opp}, {yr}. I won that one."],
 bookdrew:["{opp} got a draw from here in {yr}.","I had this against {opp} in {yr}. We drew."],
 booklost:["{opp} beat me from here in {yr}.","I had this against {opp} in {yr}. I lost."],
 tookqueen:["I have your queen.","That's your queen."],
 tookpiece:["I'll take that."],
 trade:["I don't mind trading."],
 blunder:["That's a mistake.","That's not the move.","That helps me."],
 busted:["You're busted.","That loses.","That's the end of it."],
 good:["That's a good move.","Good move.","You saw that. Good.","I was hoping you'd miss that."],
 winning:[["“…when you break his ego. That's where it's at.”",1971,1992,"1971, on the best part of chess"],"It's a matter of technique now.","I'm winning this.","This is won for me."],
 mate:["It's mate. It's all forced from here.","You can't stop the mate."],
 losing:["I'm not giving up yet.","This isn't over.",["I'm worse here. I've saved worse.",1970,ANY]],
 bishop:["My bishop against your knight. I like that.","Bishop against knight. That's my kind of ending."],
 promo:["I have a new queen."],
 premove:["That was quick.","You had that ready."],
 idle:["Take your time. I'm not getting up.","I can sit here for hours.","It's your move."],
 general:[["“When I was eleven, I just got good.”",0,ANY,"looking back at 1954"],["“Chess is my whole life.”",1971,1972,"1971, in Life magazine"],["“I don't believe in psychology. I believe in good moves.”",1972,1992,"1972, before the Spassky match"]],
 story:[["They gave me a prize for sacrificing my queen.",1956,1957],["I played two games with Euwe. He used to be world champion.",1957,1957],["I won't play second board behind Reshevsky.",1958,1958],["I learned Russian, so I can read their chess books.",1962,1970],
  ["Buenos Aires went badly. It happens.",1960,1960],["Reshevsky and I were level after eleven games.",1961,1961],["I have three beds, and a chess table next to each one.",1962,1964],["I own seventeen suits.",1962,1964],["The Russians help each other. I put that in print.",1962,1968],
  ["I'm giving talks in more than forty cities this year.",1964,1964],["They won't let me go to Cuba. So the moves go by wire.",1965,1965],["I had three out of eight in Santa Monica. I still came second.",1966,1966],["I was leading in Sousse when I walked out.",1967,1968],
  ["I saw the hall in Lugano and turned around.",1968,1968],["I won the blitz at Herceg Novi. Nineteen out of 22.",1970,1971],["Twenty-two blitz games in New York. I didn't lose one.",1971,1972],["I had my own chair flown in.",1972,1972],["I had them make the squares on the board smaller.",1972,1972],
  ["No cameras. I can hear them.",1972,1972],["My clock gives you time back after every move. I invented it.",1992,1992]],
 noearly:["No. It's much too early.","A draw? We've hardly started."],
 nodraw:["No. Let's play.","No. Play on.",["Petrosian offered me one in '71. I said no, and won.",1971,ANY]],
 better:["No. I'm better here.","No. I'm playing to win."],
 again:["You just asked me that."],
 yesdraw:["All right. A draw.","Yes. It's a draw.",["I said no to Gheorghiu once, and lost. Yes.",1966,ANY]],
 offer:["Draw?","I'd take a draw here. You?"],
 won:["Good game.","Good game. Shall we go over it?",["“I just made the moves I thought were best.”",1956,1958,"1956, after his most famous game"],["“…they can't kid themselves that they're so hot.”",1972,1992,"1972, on people he beats"]],
 beaten:["Congratulations. You played well."],
 resign:["I resign. Congratulations."],
 draw:["A draw. Good fight."],
 wrong:["{at} was the mistake. {better} was the move.","You went wrong with {at}. {better} was better."],
 mywrong:["I went wrong with {at}. {better} was the move."]};
const sy=$('sy'),sayBox=$('say'),told=[];let saidAt=0,saidRank=0,book=null,mood=null,idleT=0,yourCap=0,mating=false,met='',liked=false,away=false;   // away: he hasn't come to the board yet
function fit(){const w=$('hd').clientWidth;let z=.051;do{sy.style.fontSize=w*z+'px';z-=.002}while(z>.024&&(sy.offsetHeight>sayBox.clientHeight||sy.scrollWidth>sayBox.clientWidth))}
const can=kind=>LINES[kind].map(x=>Array.isArray(x)?x:[x,0,ANY]).filter(x=>who.y>=x[1]&&who.y<=x[2]);
function say(kind,rank=1,data={}){
 if(away||Date.now()-saidAt<2200&&rank<saidRank)return false;   // let a line be read before a lesser one takes its place
 const all=can(kind),fresh=all.filter(x=>!told.includes(x[0]));let pool=fresh;if(!all.length)return false;
 if(!fresh.length){if(all.length>1&&rank<9&&!often(.25)||all.length<2&&rank<3)return false;pool=all.filter(x=>all.length<2||x[0]!==told[told.length-1])}   // rather nothing new than the same old line
 const l=pool[Math.floor(Math.random()*pool.length)];told.push(l[0]);if(told.length>60)told.shift();saidAt=Date.now();saidRank=rank;
 sy.textContent=l[0].replace(/\{(\w+)\}/g,(_,k)=>data[k]);if(l[3]){const s=document.createElement('small');s.textContent=l[3];sy.append(s)}
 fit();sayBox.classList.remove('new');sayBox.offsetWidth;sayBox.classList.add('new');return true}
const often=p=>Math.random()<p;
// his bishop against your knight, with nothing else but pawns and perhaps a rook each: the ending he was famous for
function bishopEnding(){let h='',y='';for(let r=0;r<8;r++)for(let f=0;f<8;f++){const p=E.pieceAt(f,r);if(p&&!/[pk]/i.test(p)){if((p===p.toLowerCase())===(me===0))h+=p.toLowerCase();else y+=p.toLowerCase()}}return h.replace('r','')==='b'&&y.replace('r','')==='n'&&h.length===y.length}
// a move was made: by whom, and what it did (cap: captured piece, 1 pawn to 5 queen)
function react(by,x,auto){
 clearTimeout(idleT);const n=moves.length,taken=yourCap;yourCap=by===me?x.cap:0;
 if(over){say(E.legal().length||!E.inCheck()?'draw':by===me?'beaten':'won',9);return}
 const line=moves.slice(0,n).join(' ');
 if(by===me){
  if(line==='e2e4')say('e4',3);
  else if(line==='d2d4')say('d4',3);
  else if(line==='e2e4 c7c5')say('sicilian',3);
  else if(line==='e2e4 c7c6')say('caro',3);
  else if(line==='e2e4 g8f6')say('alekhine',3);
  else if(line==='e2e4 e7e5 f2f4')say('gambit',3);
  else if(line==='e2e4 c7c5 g1f3 d7d6 d2d4 c5d4 f3d4 g8f6 b1c3 a7a6')say('najdorf',3);
  else if(n<3&&!MEM.get(E.side+':'+E.hash))say('never',3);
  else if(auto&&often(.4))say('premove',2);
  return}
 // from his side: how good it looks for him now, and how much your last move changed that (100 = a pawn)
 const top=mood?mood.top:0,d=mood&&mood.before!==null?top-mood.before:0,old=book;mood=book=null;
 if(line==='e2e4')say('e4',3);
 else if(x.prom)say('promo',4);
 else if(top>=2900){if(!mating||often(.3))say('mate',5);mating=true}
 else if(d>=220&&top>=500&&d>=top*.4)say('busted',4);
 else if(d>=220&&top>=80)say('blunder',4);
 else if(x.cap===5&&taken<5)say('tookqueen',5);
 else if(d<=-90&&top<400)say('good',3);
 else if(!liked&&bishopEnding())liked=say('bishop',4);
 else if(top>=600&&often(.4))say('winning',3);
 else if(top<=-250&&often(.4))say('losing',3);
 else if(old&&+old.yr<=who.y&&old.opp!==met&&often(.6)){met=old.opp;say(old.res==='1'?'bookwon':old.res==='0'?'bookdrew':'booklost',2,old)}
 else if(x.cap>1&&taken>=x.cap&&often(.3))say('trade',2);
 else if(x.cap>1&&taken<x.cap&&often(.5))say('tookpiece',2);
 else if(n>4&&often(.3))say(often(.6)?'story':'general');
 idleT=setTimeout(()=>{if(!over&&canAct())say('idle')},45000)}
addEventListener('resize',fit);if(document.fonts)document.fonts.ready.then(fit);fit();
