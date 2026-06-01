import pygame, random, collections, heapq, math

# PACMAN AI AGENT
# Controls: TAB=Switch Algo | M=Cycle Mode | R=Restart | H=Help | Arrows=Manual

pygame.init()

CELL, COLS, ROWS, SIDE = 30, 19, 15, 280
W = int(COLS * CELL + SIDE)
H = int(ROWS * CELL + 60)
FPS = 8

DARK=(7,7,26); BLUE=(26,26,200); DKBLUE=(10,10,80)
WHITE=(255,255,255); YELLOW=(255,215,0); RED=(220,30,30)
PINK=(255,105,180); CYAN=(0,220,220); ORANGE=(255,160,0)
GREEN=(0,220,136); GREY=(80,80,80); LGREY=(140,140,140); BLACK=(0,0,0)
GCOLS=[RED,PINK,CYAN,ORANGE]; RCOLS=[CYAN,GREEN,ORANGE,PINK]

MAZE=[
 [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
 [1,2,2,2,2,2,2,2,2,1,2,2,2,2,2,2,2,2,1],
 [1,3,1,1,2,1,1,1,2,1,2,1,1,1,2,1,1,3,1],
 [1,2,1,1,2,1,1,1,2,1,2,1,1,1,2,1,1,2,1],
 [1,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,1],
 [1,2,1,1,2,1,2,1,1,1,1,1,2,1,2,1,1,2,1],
 [1,2,2,2,2,1,2,2,2,1,2,2,2,1,2,2,2,2,1],
 [1,1,1,1,2,1,1,1,0,0,0,1,1,1,2,1,1,1,1],
 [1,1,1,1,2,1,0,0,0,0,0,0,0,1,2,1,1,1,1],
 [0,0,0,0,2,0,0,1,1,1,1,1,0,0,2,0,0,0,0],
 [1,1,1,1,2,1,0,1,0,0,0,1,0,1,2,1,1,1,1],
 [1,1,1,1,2,1,0,0,0,0,0,0,0,1,2,1,1,1,1],
 [1,2,2,2,2,2,2,2,2,0,2,2,2,2,2,2,2,2,1],
 [1,3,1,1,2,1,1,1,2,1,2,1,1,1,2,1,1,3,1],
 [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
]

def nbrs(grid,r,c):
    return [(r+dr,c+dc) for dr,dc in [(-1,0),(1,0),(0,-1),(0,1)]
            if 0<=r+dr<ROWS and 0<=c+dc<COLS and grid[r+dr][c+dc]!=1]

def H_(a,b): return abs(a[0]-b[0])+abs(a[1]-b[1])

def bfs(grid,s,g):
    q=collections.deque([(s,[s])]); vis={s}; n=0
    while q:
        (r,c),p=q.popleft(); n+=1
        if (r,c)==g: return p,n
        for nb in nbrs(grid,r,c):
            if nb not in vis: vis.add(nb); q.append((nb,p+[nb]))
    return [],n

def dfs(grid,s,g):
    st=[(s,[s])]; vis={s}; n=0
    while st:
        (r,c),p=st.pop(); n+=1
        if (r,c)==g: return p,n
        for nb in nbrs(grid,r,c):
            if nb not in vis: vis.add(nb); st.append((nb,p+[nb]))
    return [],n

def ucs(grid,s,g):
    heap=[(0,s,[s])]; vis=set(); n=0
    while heap:
        cost,(r,c),p=heapq.heappop(heap)
        if (r,c) in vis: continue
        vis.add((r,c)); n+=1
        if (r,c)==g: return p,n
        for nb in nbrs(grid,r,c):
            if nb not in vis: heapq.heappush(heap,(cost+1,nb,p+[nb]))
    return [],n

def astar(grid,s,g):
    heap=[(H_(s,g),0,s,[s])]; vis=set(); n=0
    while heap:
        f,cost,(r,c),p=heapq.heappop(heap)
        if (r,c) in vis: continue
        vis.add((r,c)); n+=1
        if (r,c)==g: return p,n
        for nb in nbrs(grid,r,c):
            if nb not in vis:
                nc2=cost+1
                heapq.heappush(heap,(nc2+H_(nb,g),nc2,nb,p+[nb]))
    return [],n

def run_algo(name,grid,s,g):
    if name=='BFS': return bfs(grid,s,g)
    if name=='DFS': return dfs(grid,s,g)
    if name=='UCS': return ucs(grid,s,g)
    return astar(grid,s,g)

def csp_moves(grid,pos,vr):
    m=[nb for nb in nbrs(grid,pos[0],pos[1]) if nb not in vr]
    return m if m else nbrs(grid,pos[0],pos[1])

def minimax(grid,pac,gh,depth,mx):
    if depth==0 or pac==gh: return H_(pac,gh)
    if mx:
        best=-math.inf
        for m in nbrs(grid,pac[0],pac[1]):
            best=max(best,minimax(grid,m,gh,depth-1,False))
        return best
    else:
        best=math.inf
        for m in nbrs(grid,gh[0],gh[1]):
            best=min(best,minimax(grid,pac,m,depth-1,True))
        return best

def best_mm(grid,pac,gh):
    bv,bm=-math.inf,pac
    for m in nbrs(grid,pac[0],pac[1]):
        v=minimax(grid,m,gh,3,False)
        if v>bv: bv,bm=v,m
    return bm

def ghost_move(grid,g,pac,fr=False):
    moves=nbrs(grid,g[0],g[1])
    if not moves: return g
    if random.random()<0.8:
        moves.sort(key=lambda m:(-H_(m,pac) if fr else H_(m,pac)))
        return moves[0]
    return random.choice(moves)

def nearest_food(grid,pos):
    q=collections.deque([pos]); vis={pos}
    while q:
        cur=q.popleft()
        if grid[cur[0]][cur[1]] in (2,3): return cur
        for nb in nbrs(grid,cur[0],cur[1]):
            if nb not in vis: vis.add(nb); q.append(nb)
    return None

def draw_maze(screen,grid):
    for r in range(ROWS):
        for c in range(COLS):
            x,y=c*CELL,r*CELL; v=grid[r][c]
            if v==1:
                pygame.draw.rect(screen,BLUE,(x,y,CELL,CELL))
                pygame.draw.rect(screen,DKBLUE,(x+2,y+2,CELL-4,CELL-4))
            else:
                pygame.draw.rect(screen,DARK,(x,y,CELL,CELL))
                if v==2: pygame.draw.circle(screen,WHITE,(x+CELL//2,y+CELL//2),3)
                elif v==3: pygame.draw.circle(screen,YELLOW,(x+CELL//2,y+CELL//2),8)

def draw_pac(screen,pos,mouth):
    r,c=pos; x,y=c*CELL+CELL//2,r*CELL+CELL//2
    pygame.draw.circle(screen,YELLOW,(x,y),CELL//2-3)
    if mouth:
        pygame.draw.polygon(screen,DARK,[(x,y),(x+CELL//2,y-8),(x+CELL//2,y+8)])

def draw_ghost(screen,pos,color,fr):
    r,c=pos; x,y=c*CELL+CELL//2,r*CELL+CELL//2
    col=(80,80,200) if fr else color
    pygame.draw.circle(screen,col,(x,y-3),CELL//2-4)
    pygame.draw.rect(screen,col,(x-CELL//2+4,y-3,CELL-8,CELL//2))
    pygame.draw.circle(screen,WHITE,(x-6,y-5),4)
    pygame.draw.circle(screen,WHITE,(x+6,y-5),4)
    pygame.draw.circle(screen,BLACK,(x-5,y-5),2)
    pygame.draw.circle(screen,BLACK,(x+7,y-5),2)

def draw_help_overlay(screen,fonts,mode):
    fs,fm,fb=fonts
    overlay=pygame.Surface((W,H),pygame.SRCALPHA); overlay.fill((0,0,0,200))
    screen.blit(overlay,(0,0))
    lines=[("HOW TO PLAY",YELLOW,fb),("",WHITE,fs)]
    if mode=='manual':
        lines+=[("MANUAL vs AI MODE",CYAN,fm),("",WHITE,fs),
                ("Arrow Keys = Move Pac-Man",WHITE,fs),
                ("Eat white dots = +10 pts",WHITE,fs),
                ("Eat gold pellets = +50 pts",YELLOW,fs),
                ("  (ghosts turn blue = eat them!)",GREEN,fs),("",WHITE,fs),
                ("If ghost gets close,",RED,fs),("AI AUTO-SAVES you!",RED,fm),
                ("Then control returns to you.",WHITE,fs)]
    elif mode=='ai':
        lines+=[("AI MODE",CYAN,fm),("",WHITE,fs),
                ("Watch the AI play!",WHITE,fs),
                ("Uses A*/BFS/DFS/UCS to find food",WHITE,fs),
                ("Switches to Minimax near ghosts",WHITE,fs),
                ("TAB = switch algorithm",WHITE,fs)]
    else:
        lines+=[("RACE MODE",CYAN,fm),("",WHITE,fs),
                ("All 4 algorithms race at once!",WHITE,fs),
                ("See which finds food fastest.",WHITE,fs)]
    lines+=[("",WHITE,fs),("M = Cycle Mode   R = Restart",LGREY,fs),
            ("",WHITE,fs),("Press any key to continue...",GREY,fs)]
    y=80
    for text,col,font in lines:
        s=font.render(text,True,col)
        screen.blit(s,(W//2-s.get_width()//2,y))
        y+=s.get_height()+6

def draw_panel(screen,fonts,state):
    fs,fm,fb=fonts; px=COLS*CELL+8; pw=SIDE-14; y=6
    def txt(t,col,f):
        nonlocal y; s=f.render(t,True,col); screen.blit(s,(px,y)); y+=s.get_height()+3
    def div():
        nonlocal y; pygame.draw.line(screen,GREY,(px,y),(px+pw,y),1); y+=5
    txt("AI DECISION PANEL",CYAN,fm); div()
    mc=YELLOW if state['mode']=='manual' else CYAN
    txt(f"MODE: {state['mode'].upper()}",mc,fs); div()
    txt(f"SCORE:  {state['score']}",YELLOW,fs)
    txt(f"LIVES:  {'H '*max(0,state['lives'])}",RED,fs)
    txt(f"ALGO:   {state['algo']}",CYAN,fs)
    txt(f"NODES:  {state['nodes']}",WHITE,fs)
    txt(f"PATH:   {state['path_len']}",WHITE,fs)
    txt(f"FOOD:   {state['food_left']}",GREEN,fs)
    sc={'HUNTING':CYAN,'DANGER':RED,'POWER':GREEN,'OVER':LGREY,'RACING':ORANGE}.get(state['status'],WHITE)
    txt(f"STATUS: {state['status']}",sc,fs); div()
    txt("ALGO NODES EXPLORED",LGREY,fs); y+=2
    ast=state['algo_stats']; mn=max(1,max(v['nodes'] for v in ast.values()))
    bw=pw-62
    for algo,stats in ast.items():
        col={'ASTAR':CYAN,'BFS':GREEN,'DFS':ORANGE,'UCS':PINK}[algo]
        screen.blit(fs.render(algo,True,col),(px,y))
        filled=int(bw*stats['nodes']/mn)
        pygame.draw.rect(screen,GREY,(px+50,y+2,bw,7))
        pygame.draw.rect(screen,col,(px+50,y+2,filled,7))
        screen.blit(fs.render(str(stats['nodes']),True,WHITE),(px+50+bw+3,y))
        y+=14
    div()
    txt("AI DECISION LOG",LGREY,fs)
    for msg,col in state['log'][-9:]:
        for chunk in [msg[i:i+24] for i in range(0,len(msg),24)]:
            s=fs.render(chunk,True,col); screen.blit(s,(px,y)); y+=s.get_height()+1
        y+=2
    div()
    txt("CONTROLS",LGREY,fs)
    if state['mode']=='manual':
        txt("Arrow Keys: Move",WHITE,fs)
        txt("AI saves if danger!",YELLOW,fs)
    txt("TAB: Switch Algo",WHITE,fs)
    txt("M:   Cycle Mode",WHITE,fs)
    txt("R:   Restart",WHITE,fs)
    txt("H:   Help / How to Play",WHITE,fs)

RC=15
def make_race(algo):
    return {'grid':[r[:] for r in MAZE],'pac':(12,9),
            'ghosts':[(9,8),(9,9),(9,10),(10,9)],
            'score':0,'lives':3,'fr':False,'ft':0,'path':[],
            'vis':collections.deque(maxlen=5),'algo':algo,'done':False,'won':False}

def step_race(s):
    if s['done']: return
    if s['ft']>0: s['ft']-=1; s['fr']=s['ft']>0
    food=nearest_food(s['grid'],s['pac'])
    if not food: s['done']=True; s['won']=True; return
    ng=min(s['ghosts'],key=lambda g:H_(g,s['pac'])); gd=H_(ng,s['pac'])
    if gd<=4 and not s['fr']:
        bst=max(nbrs(s['grid'],s['pac'][0],s['pac'][1]),
                key=lambda m:H_(m,ng),default=s['pac'])
        s['vis'].append(s['pac']); s['pac']=bst; s['path']=[]
    else:
        if not s['path'] or s['path'][-1]!=food:
            p,_=run_algo(s['algo'],s['grid'],s['pac'],food); s['path']=p
        if len(s['path'])>1:
            nxt=s['path'][1]
            vm=[nb for nb in nbrs(s['grid'],s['pac'][0],s['pac'][1]) if nb not in list(s['vis'])]
            if not vm: vm=nbrs(s['grid'],s['pac'][0],s['pac'][1])
            if nxt in vm: s['vis'].append(s['pac']); s['pac']=nxt; s['path']=s['path'][1:]
            else: s['path']=[]
    pr,pc=s['pac']; cv=s['grid'][pr][pc]
    if cv==2: s['grid'][pr][pc]=0; s['score']+=10
    elif cv==3: s['grid'][pr][pc]=0; s['score']+=50; s['fr']=True; s['ft']=40
    s['ghosts']=[ghost_move(s['grid'],g,s['pac'],s['fr']) for g in s['ghosts']]
    for i,g in enumerate(s['ghosts']):
        if g==s['pac']:
            if s['fr']: s['ghosts'][i]=(9,9); s['score']+=200
            else:
                s['lives']-=1; s['pac']=(12,9); s['path']=[]
                if s['lives']<=0: s['done']=True

def draw_race_board(screen,s,ox,oy,col,label,f):
    cw=RC
    for r in range(ROWS):
        for c in range(COLS):
            x,y=ox+c*cw,oy+r*cw; v=s['grid'][r][c]
            if v==1: pygame.draw.rect(screen,BLUE,(x,y,cw,cw))
            else:
                pygame.draw.rect(screen,DARK,(x,y,cw,cw))
                if v==2: pygame.draw.circle(screen,WHITE,(x+cw//2,y+cw//2),2)
                elif v==3: pygame.draw.circle(screen,YELLOW,(x+cw//2,y+cw//2),4)
    pr,pc=s['pac']
    pygame.draw.circle(screen,col,(ox+pc*cw+cw//2,oy+pr*cw+cw//2),cw//2-1)
    gc=(80,80,200) if s['fr'] else RED
    for g in s['ghosts']:
        pygame.draw.circle(screen,gc,(ox+g[1]*cw+cw//2,oy+g[0]*cw+cw//2),cw//2-1)
    screen.blit(f.render(f"{label}:{s['score']}",True,col),(ox,oy+ROWS*cw+2))
    if s['won']:
        pygame.draw.rect(screen,(0,160,80),(ox,oy+ROWS*cw//2-10,COLS*cw,20))
        screen.blit(f.render("WINNER!",True,BLACK),(ox+COLS*cw//2-28,oy+ROWS*cw//2-8))

def main():
    screen=pygame.display.set_mode((int(W),int(H)))
    pygame.display.set_caption("PACMAN AI Agent")
    clock=pygame.time.Clock()
    fs=pygame.font.SysFont("consolas",11,bold=True)
    fm=pygame.font.SysFont("consolas",14,bold=True)
    fb=pygame.font.SysFont("consolas",22,bold=True)
    fonts=(fs,fm,fb)
    ALGOS=['ASTAR','BFS','DFS','UCS']; MODES=['ai','manual','race']
    algo_stats={a:{'nodes':0,'score':0} for a in ALGOS}
    race_states=[make_race(a) for a in ALGOS]
    grid=None; pac=None; ghosts=[]; score=0; lives=3; fr=False; ft=0
    path=[]; vr=collections.deque(maxlen=5); tick=0
    game_over=False; you_win=False; nodes=0; plen=0; log=[]
    current_algo='ASTAR'; current_mode='ai'; manual_dir=(0,0); ai_take=False
    show_help=True

    def reset():
        nonlocal grid,pac,ghosts,score,lives,fr,ft,path,vr,tick,game_over,you_win,nodes,plen,log,ai_take
        grid=[r[:] for r in MAZE]; pac=(12,9); ghosts=[(9,8),(9,9),(9,10),(10,9)]
        score=0; lives=3; fr=False; ft=0; path=[]; vr=collections.deque(maxlen=5)
        tick=0; game_over=False; you_win=False; nodes=0; plen=0; log=[]; ai_take=False
    reset()

    while True:
        clock.tick(FPS); tick+=1
        for event in pygame.event.get():
            if event.type==pygame.QUIT: pygame.quit(); return
            if event.type==pygame.KEYDOWN:
                if show_help:
                    show_help=False; continue
                if event.key==pygame.K_r:
                    reset(); race_states=[make_race(a) for a in ALGOS]
                elif event.key==pygame.K_h: show_help=True
                elif event.key==pygame.K_TAB:
                    current_algo=ALGOS[(ALGOS.index(current_algo)+1)%len(ALGOS)]; path=[]
                elif event.key==pygame.K_m:
                    current_mode=MODES[(MODES.index(current_mode)+1)%len(MODES)]
                    reset(); race_states=[make_race(a) for a in ALGOS]; show_help=True
                elif event.key==pygame.K_UP: manual_dir=(-1,0)
                elif event.key==pygame.K_DOWN: manual_dir=(1,0)
                elif event.key==pygame.K_LEFT: manual_dir=(0,-1)
                elif event.key==pygame.K_RIGHT: manual_dir=(0,1)

        if current_mode=='race':
            screen.fill(DARK)
            for s in race_states: step_race(s)
            for i,(s,col) in enumerate(zip(race_states,RCOLS)):
                ox=(i%2)*(COLS*RC+8)+4; oy=(i//2)*(ROWS*RC+22)+4
                draw_race_board(screen,s,ox,oy,col,ALGOS[i],fs)
            screen.blit(fm.render("ALGORITHM RACE - M=Mode R=Restart H=Help",True,YELLOW),(4,H-24))
            pygame.draw.rect(screen,(5,5,20),(COLS*CELL,0,SIDE,H))
            pygame.draw.line(screen,BLUE,(COLS*CELL,0),(COLS*CELL,H),2)
            draw_panel(screen,fonts,{'mode':'race','score':max(s['score'] for s in race_states),
                'lives':3,'algo':'RACE','nodes':0,'path_len':0,'food_left':0,'status':'RACING',
                'algo_stats':algo_stats,'log':log[-8:]})
            if show_help: draw_help_overlay(screen,fonts,current_mode)
            pygame.display.flip(); continue

        if game_over or you_win:
            screen.fill(DARK)
            msg="YOU WIN :)" if you_win else "GAME OVER"
            col=GREEN if you_win else RED
            screen.blit(fb.render(msg,True,col),(COLS*CELL//2-80,ROWS*CELL//2-20))
            screen.blit(fm.render(f"Score:{score}",True,WHITE),(COLS*CELL//2-50,ROWS*CELL//2+20))
            screen.blit(fs.render("R=Restart  M=Switch Mode  H=Help",True,LGREY),(10,ROWS*CELL+20))
            pygame.draw.rect(screen,(5,5,20),(COLS*CELL,0,SIDE,H))
            pygame.draw.line(screen,BLUE,(COLS*CELL,0),(COLS*CELL,H),2)
            draw_panel(screen,fonts,{'mode':current_mode,'score':score,'lives':lives,
                'algo':current_algo,'nodes':nodes,'path_len':plen,'food_left':0,
                'status':'OVER','algo_stats':algo_stats,'log':log[-8:]})
            pygame.display.flip(); continue

        mouth=tick%4<2
        if ft>0: ft-=1; fr=ft>0
        food=nearest_food(grid,pac)
        if not food: you_win=True; log.append(("All food eaten! Win!",GREEN)); continue
        ng=min(ghosts,key=lambda g:H_(g,pac)); gd=H_(ng,pac)
        algo_label=current_algo; ai_take=False

        if current_mode=='manual':
            if gd<=3 and not fr:
                ai_take=True; new_pos=best_mm(grid,pac,ng)
                vr.append(pac); pac=new_pos; path=[]; algo_label='AI SAVE'
                if tick%5==0: log.append((f"AI saved! ghost={gd}",RED))
            else:
                dr,dc=manual_dir; nr,nc=pac[0]+dr,pac[1]+dc
                if 0<=nr<ROWS and 0<=nc<COLS and grid[nr][nc]!=1: pac=(nr,nc)
                manual_dir=(0,0); algo_label='MANUAL'
        else:
            if gd<=4 and not fr:
                new_pos=best_mm(grid,pac,ng); vr.append(pac); pac=new_pos; path=[]; algo_label='Minimax'
                if tick%6==0: log.append((f"Minimax dist={gd}",RED))
            else:
                if not path or path[-1]!=food:
                    p,n=run_algo(current_algo,grid,pac,food)
                    path=p; nodes=n; plen=len(p); algo_stats[current_algo]['nodes']=n
                    if tick%8==0: log.append((f"{current_algo} n={n} p={plen}",CYAN))
                if len(path)>1:
                    nxt=path[1]; vm=csp_moves(grid,pac,list(vr))
                    if nxt in vm: vr.append(pac); pac=nxt; path=path[1:]
                    else: path=[]

        pr,pc2=pac; cv=grid[pr][pc2]
        if cv==2: grid[pr][pc2]=0; score+=10; algo_stats[current_algo]['score']=score
        elif cv==3: grid[pr][pc2]=0; score+=50; fr=True; ft=45; log.append(("Power pellet!",YELLOW))
        ghosts=[ghost_move(grid,g,pac,fr) for g in ghosts]
        for i,g in enumerate(ghosts):
            if g==pac:
                if fr: ghosts[i]=(9,9); score+=200; log.append(("Ghost eaten +200",GREEN))
                else:
                    lives-=1; log.append((f"Life lost! {lives} left",RED))
                    pac=(12,9); path=[]; vr.clear()
                    if lives<=0: game_over=True

        food_left=sum(r.count(2)+r.count(3) for r in grid)
        status='POWER' if fr else ('DANGER' if gd<=4 else 'HUNTING')

        screen.fill(DARK); draw_maze(screen,grid)
        if current_mode!='manual':
            for i,step in enumerate(path[1:6]):
                alpha=max(20,100-i*18)
                s=pygame.Surface((CELL-12,CELL-12),pygame.SRCALPHA)
                s.fill((0,200,255,alpha)); screen.blit(s,(step[1]*CELL+6,step[0]*CELL+6))
        if current_mode=='manual':
            for g in ghosts:
                if H_(g,pac)<=4:
                    ds=pygame.Surface((CELL*5,CELL*5),pygame.SRCALPHA); ds.fill((255,30,30,25))
                    screen.blit(ds,(g[1]*CELL-CELL*2,g[0]*CELL-CELL*2))
        draw_pac(screen,pac,mouth)
        for g,col in zip(ghosts,GCOLS): draw_ghost(screen,g,col,fr)
        by=ROWS*CELL
        pygame.draw.rect(screen,BLACK,(0,by,COLS*CELL,60))
        pygame.draw.line(screen,BLUE,(0,by),(COLS*CELL,by),2)
        screen.blit(fm.render(f"Score:{score}",True,YELLOW),(8,by+8))
        mc=YELLOW if current_mode=='manual' else CYAN
        mt='AI SAVED YOU!' if ai_take else current_mode.upper()
        screen.blit(fs.render(f"MODE:{mt}",True,mc),(8,by+32))
        screen.blit(fs.render(f"ALGO:{algo_label}",True,CYAN),(170,by+32))
        screen.blit(fs.render(f"{'H '*max(0,lives)}",True,RED),(340,by+32))
        screen.blit(fs.render("TAB=Algo  M=Mode  R=Restart  H=Help",True,GREY),(170,by+8))
        pygame.draw.rect(screen,(5,5,20),(COLS*CELL,0,SIDE,H))
        pygame.draw.line(screen,BLUE,(COLS*CELL,0),(COLS*CELL,H),2)
        draw_panel(screen,fonts,{'mode':current_mode,'score':score,'lives':lives,
            'algo':algo_label,'nodes':nodes,'path_len':plen,'food_left':food_left,
            'status':status,'algo_stats':algo_stats,'log':log[-8:]})
        if show_help: draw_help_overlay(screen,fonts,current_mode)
        pygame.display.flip()

if __name__=="__main__":
    main()
