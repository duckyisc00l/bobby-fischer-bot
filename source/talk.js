// ---- what he says ---- Lines in “quotation marks” are sayings attributed to the real Fischer. The rest is the bot's own chess chatter.
const LINES={
 start:["Resign. You're only delaying the inevitable."],
 loading:["One moment. I'm going through my old games."],
 youwhite:["Again? Take White. You'll need it.","You get White this time. It won't help.","Your turn to start. Make it a good one."],
 hewhite:["Again? I'll take White.","White for me this time. Watch closely.","I start. Try to keep up."],
 year:["Today you get the {y} me.","It's {y} again. Good year.","Pretend it's {y}. I do."],
 quit:["Wise choice. Next game.","I did tell you to resign.","Finally. Let's try that again."],
 back:["I haven't touched a thing.","Back for more? Where were we.","You came back. I'm impressed."],
 sicilian:["The Sicilian? That's my defence."],
 e4:["“Best by test.”"],
 d4:["Queen's pawn. Playing it safe, I see."],
 odd:["Interesting. And by interesting I mean bad.","Is that an opening or an accident?","Nobody plays that. There's a reason."],
 book:["I know this one. {opp}, {yr}.","I've had this before, against {opp}.","{yr}. {opp} was sitting where you are."],
 check:["Check.","Check. Better look after your king.","Check. Don't panic yet."],
 tookqueen:["Thank you for the queen.","Your queen. How generous.","No queen? This won't take long."],
 tookrook:["I'll take that rook.","One rook less to worry about."],
 tookpiece:["Thank you. I needed that one.","I'll have that.","You weren't using it anyway."],
 tookpawn:["A pawn is a pawn.","Pawns add up, you know."],
 trade:["An even trade. Suits me.","Fewer pieces, fewer places to hide."],
 blunder:["That's the move I was waiting for.","You'll want that one back.","Are you sure? Too late now.","Oh dear.","Thank you. That saves us both some time.","That's a mistake. A big one."],
 good:["Hm. That was actually good.","“My opponents make good moves too.”","Good move. Can you do it again?"],
 winning:["Resign. You're only delaying the inevitable.","You can stop whenever you like.","This part is just technique.","It's over. You're just being polite."],
 mate:["It's mate. You just haven't seen it yet.","Start counting. It won't take long.","Look for a way out. There isn't one.","Every road ends the same way now."],
 losing:["This isn't over.","Don't celebrate yet.","You still have to win it.","I'm only getting started."],
 castle:["King's safe. Now we can start.","Castled. Your turn to worry."],
 promo:["Another queen. One was enough, really."],
 gotcheck:["A check isn't a plan.","Check? I've seen worse.","Is that all you've got?"],
 lost:["Enjoy it while it lasts.","You can have that one.","I've got more."],
 upromo:["A new queen? Look after this one."],
 ucastle:["Hiding already?","Your king won't be safe there either."],
 premove:["You didn't even wait for me. Bold.","Quick hands. Let's see about the head.","So sure of yourself?"],
 idle:["Take your time. It won't help.","Still there?","I can wait all day."],
 general:["“I don't believe in psychology. I believe in good moves.”","“All that matters on the chessboard is good moves.”","Every move costs you a little.","I've seen this end before. It ends badly.","Watch the whole board, not one corner.","You're thinking too much. Or too little.","Simple moves. That's all it takes."],
 won:["Checkmate. Same time tomorrow?","Checkmate. I did say resign.","Checkmate. Good game. For me."],
 beaten:["Well played. I mean that.","You got me. Don't tell anyone."],
 resign:["I resign. Don't let it go to your head."],
 draw:["A draw. I came here to win.","A draw. I'll remember this one."]};
const sy=$('sy'),sayBox=$('say'),told=[];let saidAt=0,saidRank=0,book=null,mood=null,idleT=0,yourCap=0,mating=false,met='';
function fit(){const w=$('hd').clientWidth;let z=.051;do{sy.style.fontSize=w*z+'px';z-=.002}while(z>.024&&(sy.offsetHeight>sayBox.clientHeight||sy.scrollWidth>sayBox.clientWidth))}
function say(kind,rank=1,data={}){
 if(Date.now()-saidAt<2200&&rank<saidRank)return;   // let a line be read before a lesser one takes its place
 const all=LINES[kind],fresh=all.filter(x=>!told.includes(x));let pool=fresh;
 if(!fresh.length){if(all.length>1&&rank<9&&!often(.25))return;pool=all.filter(x=>all.length<2||x!==told[told.length-1])}   // rather nothing new than the same old line
 const l=pool[Math.floor(Math.random()*pool.length)];told.push(l);if(told.length>45)told.shift();saidAt=Date.now();saidRank=rank;
 sy.textContent=l.replace(/\{(\w+)\}/g,(_,k)=>data[k]);fit();sayBox.classList.remove('new');sayBox.offsetWidth;sayBox.classList.add('new')}
const often=p=>Math.random()<p;
// a move was made: by whom, and what it did (cap: captured piece, 1 pawn to 5 queen)
function react(by,x,auto){
 clearTimeout(idleT);const n=moves.length,taken=yourCap;yourCap=by===me?x.cap:0;
 if(over){say(E.legal().length||!E.inCheck()?'draw':by===me?'beaten':'won',9);return}
 if(by===me){const u=moves[n-1];
  if(E.inCheck())say('gotcheck',3);
  else if(x.prom)say('upromo',3);
  else if(n===1&&u==='e2e4')say('e4',3);
  else if(n===1&&u==='d2d4')say('d4',3);
  else if(n===1&&/^(a2a3|a2a4|f2f3|g2g4|h2h3|h2h4|b1a3|g1h3)$/.test(u))say('odd',3);
  else if(n===2&&moves[0]==='e2e4'&&u==='c7c5')say('sicilian',3);
  else if(n===2&&/^(a7a6|a7a5|f7f6|g7g5|h7h6|h7h5|b8a6|g8h6)$/.test(u))say('odd',3);
  else if(x.castle){if(often(.6))say('ucastle',2)}
  else if(x.cap>1){if(often(.6))say('lost',2)}
  else if(auto&&often(.5))say('premove',2);
  return}
 // from his side: how good it looks for him now, and how much your last move changed that (100 = a pawn)
 const top=mood?mood.top:0,d=mood&&mood.before!==null?top-mood.before:0,old=book;mood=book=null;
 if(n===1&&moves[0]==='e2e4')say('e4',3);
 else if(x.prom)say('promo',4);
 else if(top>=2900){if(!mating||often(.3))say('mate',5);mating=true}
 else if(x.cap>1&&taken>=x.cap){if(often(.5))say('trade',2)}
 else if(x.cap===5)say('tookqueen',5);
 else if(d>=220&&top>=80)say('blunder',4);
 else if(E.inCheck())say('check',3);
 else if(x.cap===4)say('tookrook',3);
 else if(d<=-90&&top<400)say('good',3);
 else if(top>=600){if(often(.4))say('winning',3)}
 else if(top<=-250){if(often(.4))say('losing',3)}
 else if(x.cap>1){if(often(.7))say('tookpiece',2)}
 else if(x.castle)say('castle',2);
 else if(old&&old.opp!==met&&often(.45)){met=old.opp;say('book',2,old)}
 else if(x.cap===1&&often(.3))say('tookpawn');
 else if(often(.18))say('general');
 idleT=setTimeout(()=>{if(!over&&canAct())say('idle')},45000)}
addEventListener('resize',fit);if(document.fonts)document.fonts.ready.then(fit);fit();
