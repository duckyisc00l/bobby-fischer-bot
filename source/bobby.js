// ---- how he behaves ---- Taken from his real games and from people who saw him play. The README has the numbers and where they come from.
const WHO={1956:"He's 13, the youngest US Junior champion ever.",1957:"He's 14 and has just won the US Open.",1958:"He's 15 and has just become a grandmaster.",1959:"He's 16 and in his first Candidates tournament.",
 1960:"He's 17 and has just shared first place with Spassky at Mar del Plata.",1961:"He's 18 and has just gone through Bled without losing a game.",1962:"He's 19 and has just won the Stockholm Interzonal without losing a game.",1963:"He's 20 and has just won all seven games of the New York State Championship.",
 1964:"He's 21 and won the last US Championship with 11 wins out of 11.",1965:"He's 22 and playing a tournament in Havana from New York, by teleprinter.",1966:"He's 23 and has just come second in Santa Monica, half a point behind Spassky.",1967:"He's 24 and has won the US Championship eight times.",
 1968:"He's 25 and has just won both Netanya and Vinkovci.",1970:"He's 27 and has just won the Palma Interzonal with 18½ points out of 23.",1971:"He's 28 and has just beaten Taimanov and Larsen 6–0 each.",1972:"He's 29 and playing Spassky for the world title.",1992:"He's 49 and back after 20 years without a serious game."};
// He thinks longest where the choice is most open (H, the entropy of what the network expects). The real one did too: his clock in Reykjavik,
// written down move by move by somebody in the hall, follows this line with this much scatter. One of his minutes takes 0.8 seconds here.
const rhythm=H=>800*Math.min(15,Math.max(0,Math.exp(.35+.79*H+.74*Math.sqrt(-2*Math.log(1-Math.random()))*Math.cos(6.2832*Math.random()))-1));
// A game that is decided needs no long thinks: nobody timed him there, so this part is a guess
const sofar=e=>Math.abs(e)>=1000?.2:Math.abs(e)>=400?.4:1;
const openness=p=>Object.values(p).reduce((s,x)=>x>0?s-x*Math.log(x):s,0);
// How likely he was to resign at a turn, by how badly he stood (100 = a pawn): from his 91 lost games and what he played on
const GIVEUP=[[-1500,.45],[-1100,.38],[-800,.17],[-600,.13],[-500,.08],[-400,.06],[-300,.03]];
// How likely a level game was to be agreed drawn at a turn of his, by move number. He changed: from 1963 on there is not one short draw
const PEACE=[[[60,.073],[45,.091],[25,.039],[20,.02],[10,.008]],[[60,.117],[45,.089],[35,.049],[30,.038],[25,.025]]];
const peace=(e,n)=>Math.abs(e)>80?0:((PEACE[who.y<1963?0:1].find(x=>n>=x[0])||[0,0])[1])*(Math.abs(e)<=30?1:.33);
let asked=false,offered=false,lastAsk=-99,lastOffer=-99,wasLevel=false;   // you have offered a draw; he has; when; was it level at his last turn
let hint=null,own=null,yours=null,his=null;   // for going over the game afterwards: the best move for you now; his last choice; your worst mistake and his
// Does he take a draw? Your offer counts as much as eight ordinary turns, and somebody who is losing says yes more readily
const agrees=e=>moves.length>=20&&often(e<=-150?.95:e<=-80?.6:Math.min(.95,8*peace(e,moves.length/2)));
const refuse=e=>say(e>80?'better':moves.length<(who.y<1963?20:50)?'noearly':'nodraw',8);
// how he stands right now: from the thinking he does on your time, or else from his last turn
function standing(){const g=bg&&bg.cur&&bg.cur.got,l=g&&g[g.length-1];return l&&l[2]>=8?-l[1]:lastEval?lastEval[1]:0}
function askDraw(){if(over||shut)return;if(moves.length-lastAsk<10){say('again',8);return}
 lastAsk=moves.length;asked=true;st.textContent='You offer a draw. He thinks about it…';if(busy||preT)return;   // if it is his turn, he answers with his move
 const id=reqId,n=moves.length;setTimeout(()=>{if(!asked||over||id!==reqId||moves.length!==n)return;asked=false;const e=standing();if(agrees(e))agree();else{refuse(e);status()}},1300+Math.random()*1300)}
// the game is over without a mate on the board: a draw agreed, or you have resigned
function stop(how,text,line,title){busy=false;over=true;ended=how;asked=offered=false;reqId++;save();if(pre.length||preT)noPre();if(bg)bg.cancel();note='';pick(-1);draw();mark();st.textContent=text;clearTimeout(idleT);sfx('end');saidAt=0;say(line,9);
 clearTimeout(endT);endT=setTimeout(()=>card(title,text,'Play again',true),1300)}
function agree(){tell('agreed');stop('draw','You and Fischer agree a draw.','yesdraw','Draw')}
function giveIn(){tell('quit');stop('lost','You resign. Fischer shakes your hand.','quit','You lost')}
// ---- late for the game ---- 15 minutes in Stockholm in 1962, 7 to 17 in Reykjavik in 1972, where it was nearly every day. A minute is half a second here
let lateT=0;
function comeLate(){clearTimeout(lateT);away=false;const m=who.y===1962&&often(.5)?15:who.y===1972&&often(.8)?7+Math.random()*10:0;if(m){away=true;sy.textContent='';
 lateT=setTimeout(()=>{away=false;busy=false;mark();say('late',9);if(!over&&E.side!==me)botMove();else status()},m*500)}mark();return away}
// what you see of him: leaning in when he thinks, gone when he is late, turning in the chair he had flown to Reykjavik
function mark(){const c=$('hd').classList;c.toggle('gone',away);c.toggle('think',busy&&!over&&!away);c.toggle('chair',who.y===1972);$('ad').hidden=!(offered&&!over)}
// noise disturbed him, and he let people know
let taps=[],leftAt=0,lastNoise=0;
$('bd').addEventListener('pointerdown',()=>{if(!busy||over||away||shut)return;const t=Date.now();taps=taps.filter(x=>t-x<2500);taps.push(t);if(taps.length>6&&t-lastNoise>45000){taps=[];if(say('noise',6)){lastNoise=t;const c=$('hd').classList;c.remove('wince');$('hd').offsetWidth;c.add('wince')}}});
// he stayed in his seat for a long time, whatever the other one did
document.addEventListener('visibilitychange',()=>{if(document.hidden)leftAt=Date.now();else if(leftAt&&Date.now()-leftAt>20000&&moves.length&&!over&&!shut)say('back',6)});
// ---- going over the game afterwards, as he did for hours in Stockholm ---- the position before the mistake that cost most: red what was played, blue what was better
const cap=x=>Math.max(-1000,Math.min(1000,x));
let ended='';   // how the last game went for you: won, lost or draw
function mistake(){const a=yours&&{...yours,k2:'wrong'},b=his&&{...his,k2:'mywrong'};return !over?null:ended==='lost'?a:ended==='won'?b:a&&b?(a.c>=b.c?a:b):a||b}
function goOver(b){const W=second();W.setFen(START);for(const u of moves.slice(0,b.k))W.make(W.fromUci(u));const m=W.fromUci(b.u);if(!m)return false;
 const at=((b.k>>1)+1)+(b.k%2?'…\u00a0':'.\u00a0')+sans[b.k].replace(/[+#]/,''),better=W.san(m).replace(/[+#]/,'');
 E.setFen(START);for(const u of moves.slice(0,b.k))E.make(E.fromUci(u));lastFrom=lastTo=lastBy=-1;sel=-1;targets=[];draw();const q=u=>[E.sqOf(u.charCodeAt(0)-97,+u[1]-1),E.sqOf(u.charCodeAt(2)-97,+u[3]-1)];
 for(const s of q(moves[b.k]))cellOf(s).classList.add('no');for(const s of q(b.u))cellOf(s).classList.add('yes');
 st.textContent=(b.k2==='wrong'?'You':'Fischer')+' played '+at+'. '+better+' was better.';say(b.k2,9,{at,better});return true}
