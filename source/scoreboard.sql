-- The all-time scoreboard of the Bobby Fischer bot: everyone who has won or lost against him on the website.
-- The page can call two functions and nothing else: finish_game() when a game ends, scoreboard() to show the list.
-- There are no names. A browser makes up a random key once, and the first game it finishes earns it the next player number.
create schema score;

create table score.players(
  no bigint primary key,                                  -- the player number everyone sees
  key uuid not null unique,                               -- known to that browser only, never sent to anybody else
  won int not null default 0, lost int not null default 0, drew int not null default 0,
  won_at timestamptz, lost_at timestamptz,                -- the latest win and the latest loss
  won_in int,                                             -- moves in the quickest win
  lasted int,                                             -- moves in the longest lost game
  joined timestamptz not null default now());
create index players_lost on score.players(lost_at desc) where lost>0;
create index players_won on score.players(won_at desc) where won>0;

create table score.games(
  id uuid primary key,                                    -- made up by the browser, so a game sent twice counts once
  player bigint not null references score.players(no),
  result smallint not null check(result in(-1,0,1)),      -- 1: the visitor beat Fischer
  how text not null, side text not null, n int not null,
  moves text,                                             -- kept only when Fischer did not win
  at timestamptz not null default now());
create index games_player on score.games(player,at desc);

create table score.totals(one bool primary key default true check(one),people bigint not null default 0,won bigint not null default 0,lost bigint not null default 0,drew bigint not null default 0,games bigint not null default 0,since timestamptz not null default now());
insert into score.totals default values;

-- against flooding: a scrambled form of the sender's address, forgotten after a day
create table score.calls(who text not null,at timestamptz not null default now(),new_player bool not null default false,win bool not null default false);
create index calls_who on score.calls(who,at desc);
create index calls_at on score.calls(at);
create table score.salt(one bool primary key default true check(one),v text not null default gen_random_uuid()::text||gen_random_uuid()::text);
insert into score.salt default values;

-- ---- the rules of chess ---- squares 1 to 64 (a1, b1 … h8); pieces 1 to 6 (pawn, knight, bishop, rook, queen, king), black ones negative
-- is square q attacked by side s (1 White, -1 Black)?
create function score.attacked(b int[],q int,s int) returns bool language plpgsql immutable set search_path='' as $$
declare f int:=(q-1)%8;r int:=(q-1)/8;dx int;dy int;x int;y int;p int;k int;
begin
  for k in 0..7 loop
    dx:=(array[1,1,0,-1,-1,-1,0,1])[k+1];dy:=(array[0,1,1,1,0,-1,-1,-1])[k+1];x:=f+dx;y:=r+dy;
    if x between 0 and 7 and y between 0 and 7 and b[y*8+x+1]=6*s then return true;end if;
    while x between 0 and 7 and y between 0 and 7 loop
      p:=b[y*8+x+1]*s;
      if p<>0 then
        if p=5 or (k%2=0 and p=4) or (k%2=1 and p=3) then return true;end if;
        exit;
      end if;
      x:=x+dx;y:=y+dy;
    end loop;
    x:=f+(array[1,2,2,1,-1,-2,-2,-1])[k+1];y:=r+(array[2,1,-1,-2,-2,-1,1,2])[k+1];
    if x between 0 and 7 and y between 0 and 7 and b[y*8+x+1]=2*s then return true;end if;
  end loop;
  y:=r-s;                                                 -- a pawn attacks forward, so look one rank back
  return y between 0 and 7 and ((f>0 and b[y*8+f]=s) or (f<7 and b[y*8+f+2]=s));
end$$;

-- may the piece on f go to t, castling aside? (the king's safety is looked at afterwards)
create function score.reaches(b int[],f int,t int,s int,ep int) returns bool language plpgsql immutable set search_path='' as $$
declare p int:=b[f]*s;c int:=b[t]*s;fx int:=(f-1)%8;fy int:=(f-1)/8;dx int:=(t-1)%8-fx;dy int:=(t-1)/8-fy;x int;y int;i int;
begin
  if p<=0 or c>0 or f=t then return false;end if;
  if p=1 then
    if dx=0 then return c=0 and (dy=s or (dy=2*s and fy=(case s when 1 then 1 else 6 end) and b[f+8*s]=0));end if;
    return abs(dx)=1 and dy=s and (c<0 or t=ep);
  elsif p=2 then return abs(dx*dy)=2;
  elsif p=6 then return greatest(abs(dx),abs(dy))=1;
  end if;
  if not ((p in(4,5) and dx*dy=0) or (p in(3,5) and abs(dx)=abs(dy))) then return false;end if;
  x:=sign(dx);y:=sign(dy);
  for i in 1..greatest(abs(dx),abs(dy))-1 loop if b[f+i*(8*y+x)]<>0 then return false;end if;end loop;
  return true;
end$$;

-- is his own king safe after this move?
create function score.safe(b int[],f int,t int,s int,ep int) returns bool language plpgsql immutable set search_path='' as $$
begin
  if b[f]*s=1 and t=ep and b[t]=0 and (t-f)%8<>0 then b[t-8*s]:=0;end if;
  b[t]:=b[f];b[f]:=0;
  return not score.attacked(b,array_position(b,6*s),-s);
end$$;

-- plays a game through. Gives null if a move breaks the rules, otherwise how it stands: mate, stalemate, fifty, repeat, bare or open
create function score.replay(m text[],out state text,out turn int) language plpgsql immutable set search_path='' as $$
declare b int[]:=array[4,2,3,5,6,3,2,4,1,1,1,1,1,1,1,1]||array_fill(0,array[32])||array[-1,-1,-1,-1,-1,-1,-1,-1,-4,-2,-3,-5,-6,-3,-2,-4];
  s int:=1;ep int:=0;half int:=0;can bool[]:=array[true,true,true,true];  -- castling: White short, White long, Black short, Black long
  u text;f int;t int;p int;pr int;cap bool;c int;d int;seen text[]:=array['1:'||array_to_string(b,',')];k text;any_move bool:=false;kq int;
begin
  foreach u in array m loop
    if u!~'^[a-h][1-8][a-h][1-8][nbrq]?$' then return;end if;
    f:=ascii(u)-96+8*(ascii(substr(u,2))-49);t:=ascii(substr(u,3))-96+8*(ascii(substr(u,4))-49);pr:=case substr(u,5) when '' then 0 else position(substr(u,5) in 'nbrq')+1 end;p:=b[f]*s;
    if p<=0 then return;end if;
    if (p=1 and (t-1)/8 in(0,7))<>(pr>0) then return;end if;
    if p=6 and abs(t-f)=2 then                            -- castling
      c:=case when s=1 then 1 else 3 end+case when t<f then 1 else 0 end;d:=sign(t-f);
      if not can[c] or f<>(case s when 1 then 5 else 61 end) or b[f+d]<>0 or b[t]<>0 or (d<0 and b[f-3]<>0) or score.attacked(b,f,-s) or score.attacked(b,f+d,-s) or score.attacked(b,t,-s) then return;end if;
      b[t]:=b[f];b[f]:=0;b[f+d]:=4*s;b[case when d>0 then f+3 else f-4 end]:=0;half:=half+1;ep:=0;
    else
      if not score.reaches(b,f,t,s,ep) or not score.safe(b,f,t,s,ep) then return;end if;
      cap:=b[t]<>0;
      if p=1 and t=ep and not cap and (t-f)%8<>0 then b[t-8*s]:=0;cap:=true;end if;
      b[t]:=case when pr>0 then pr*s else b[f] end;b[f]:=0;
      ep:=case when p=1 and abs(t-f)=16 then f+8*s else 0 end;half:=case when p=1 or cap then 0 else half+1 end;
      if half=0 then seen:='{}';end if;
    end if;
    if f=5 or t=5 then can[1]:=false;can[2]:=false;end if;
    if f=61 or t=61 then can[3]:=false;can[4]:=false;end if;
    if f=8 or t=8 then can[1]:=false;end if;
    if f=1 or t=1 then can[2]:=false;end if;
    if f=64 or t=64 then can[3]:=false;end if;
    if f=57 or t=57 then can[4]:=false;end if;
    s:=-s;k:=s||':'||array_to_string(b,',');seen:=seen||k;
  end loop;
  turn:=s;kq:=array_position(b,6*s);
  <<look>> for f in 1..64 loop
    if b[f]*s>0 then for t in 1..64 loop
      if score.reaches(b,f,t,s,ep) and score.safe(b,f,t,s,ep) then any_move:=true;exit look;end if;
    end loop;end if;
  end loop;
  if not any_move then state:=case when score.attacked(b,kq,-s) then 'mate' else 'stalemate' end;
  elsif half>=100 then state:='fifty';
  elsif (select count(*) from unnest(seen) z where z=k)>=3 then state:='repeat';
  elsif not exists(select from unnest(b) z where abs(z) in(1,4,5)) and (select count(*) from unnest(b) z where abs(z) in(2,3))<=1 then state:='bare';
  else state:='open';end if;
end$$;

-- ---- what the page may call ----
-- A game has ended. p_side: the visitor's colour. p_how: mate, draw, agreed (a draw both wanted), quit (the visitor gave up) or resign (Fischer did).
create function public.finish_game(p_key uuid,p_game uuid,p_side text,p_how text,p_moves text) returns jsonb language plpgsql volatile security definer set search_path='' as $$
declare m text[];z record;me int:=case p_side when 'w' then 1 when 'b' then -1 end;res int;n int;w text;ip text;h jsonb;pl score.players;fresh bool:=false;
begin
  if p_key is null or p_game is null or me is null or p_moves is null or length(p_moves)>3600 or p_how is null or p_how not in('mate','draw','agreed','quit','resign') then return '{"ok":false,"why":"odd"}';end if;
  select p.* into pl from score.games g join score.players p on p.no=g.player where g.id=p_game;
  if found then return case when pl.key=p_key then jsonb_build_object('ok',true,'no',pl.no) else '{"ok":false,"why":"odd"}' end;end if;
  -- not too many from one place
  h:=coalesce(nullif(current_setting('request.headers',true),''),'{}')::jsonb;
  ip:=coalesce(h->>'cf-connecting-ip',split_part(coalesce(h->>'x-forwarded-for','?'),',',1));
  if ip~'^[0-9a-fA-F:]+$' and ip like '%:%' then ip:=host(network(set_masklen(ip::inet,64)));end if;  -- one home, not one device
  select md5(v||ip) into w from score.salt;
  delete from score.calls where at<now()-interval '1 day';
  if (select count(*) from score.calls where who=w and at>now()-interval '10 minutes')>=100 or (select count(*) from score.calls where who=w and new_player)>=150 then return '{"ok":false,"why":"busy"}';end if;
  select * into pl from score.players where key=p_key;
  if found and exists(select from score.games g where g.player=pl.no and g.at>now()-interval '5 seconds') then return '{"ok":false,"why":"busy"}';end if;
  -- the page is not simply believed: the game is played through here
  m:=regexp_split_to_array(btrim(p_moves),' +');n:=cardinality(m);z:=score.replay(m);
  if z.state is null then return '{"ok":false,"why":"moves"}';end if;
  res:=case when p_how='mate' and z.state='mate' then case when z.turn=me then -1 else 1 end
            when p_how='draw' and z.state in('stalemate','fifty','repeat','bare') then 0
            when p_how='agreed' and z.state='open' and n>=20 then 0
            when p_how='quit' and z.state='open' and n>=6 then -1
            when p_how='resign' and z.state='open' and n>=24 and z.turn=-me then 1 end;
  if res is null then return '{"ok":false,"why":"end"}';end if;
  if res=1 and (select count(*) from score.calls where who=w and win)>=10 then return '{"ok":false,"why":"busy"}';end if;
  -- write it down, one game at a time, so player numbers have no gaps
  n:=(n+1)/2;perform 1 from score.totals for update;
  select * into pl from score.players where key=p_key;
  if not found then
    fresh:=true;update score.totals set people=people+1 where one;
    insert into score.players(no,key) select people,p_key from score.totals returning * into pl;
  end if;
  insert into score.games(id,player,result,how,side,n,moves) values(p_game,pl.no,res,p_how,p_side,n,case when res>=0 then array_to_string(m,' ') end) on conflict do nothing;
  if not found then return jsonb_build_object('ok',true,'no',pl.no);end if;
  update score.totals set games=games+1,won=won+(res=1 and pl.won=0)::int,lost=lost+(res=-1 and pl.lost=0)::int,drew=drew+(res=0 and pl.drew=0)::int where one;
  update score.players set won=won+(res=1)::int,lost=lost+(res=-1)::int,drew=drew+(res=0)::int,
    won_at=case res when 1 then clock_timestamp() else won_at end,lost_at=case res when -1 then clock_timestamp() else lost_at end,
    won_in=case res when 1 then least(won_in,n) else won_in end,lasted=case res when -1 then greatest(lasted,n) else lasted end where no=pl.no;
  insert into score.calls(who,new_player,win) values(w,fresh,res=1);
  return jsonb_build_object('ok',true,'no',pl.no);
end$$;

-- The totals, the caller's own record, and one page of people: p_list 'lost' (to him) or 'won', latest first, from p_after on
create function public.scoreboard(p_key uuid default null,p_list text default 'lost',p_after timestamptz default null,p_many int default 5) returns jsonb language plpgsql stable security definer set search_path='' as $$
declare k int:=least(greatest(coalesce(p_many,5),1),50);r jsonb;t jsonb;y jsonb;
begin
  if p_list='won' then
    select coalesce(jsonb_agg(x),'[]') into r from(select no,won as times,won_in as moves,extract(epoch from now()-won_at)::int as ago,won_at as at,key is not distinct from p_key as you from score.players where won>0 and (p_after is null or won_at<p_after) order by won_at desc limit k+1) x;
  else
    select coalesce(jsonb_agg(x),'[]') into r from(select no,lost as times,lasted as moves,extract(epoch from now()-lost_at)::int as ago,lost_at as at,key is not distinct from p_key as you from score.players where lost>0 and (p_after is null or lost_at<p_after) order by lost_at desc limit k+1) x;
  end if;
  select to_jsonb(q)-'one' into t from score.totals q;
  if p_key is not null then select jsonb_build_object('no',no,'won',won,'lost',lost,'drew',drew) into y from score.players where key=p_key;end if;
  return t||jsonb_build_object('me',y,'rows',case when jsonb_array_length(r)>k then r-k else r end,'more',jsonb_array_length(r)>k);
end$$;

-- nobody gets at the tables themselves
alter table score.players enable row level security;alter table score.games enable row level security;alter table score.totals enable row level security;alter table score.calls enable row level security;alter table score.salt enable row level security;
revoke all on schema score from public;
revoke all on all tables in schema score from public;
revoke all on all functions in schema score from public;
revoke all on function public.finish_game(uuid,uuid,text,text,text) from public,authenticated;
revoke all on function public.scoreboard(uuid,text,timestamptz,int) from public,authenticated;
grant execute on function public.finish_game(uuid,uuid,text,text,text) to anon;
grant execute on function public.scoreboard(uuid,text,timestamptz,int) to anon;
