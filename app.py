"""Platform-independent application loop: runs the game in a thread, turns backend input events into game input, draws frames.
A backend (frontend_sdl2.py / frontend_pygame.py / a fake one in tests) provides:
   poll() -> list of events: ('down',BUTTON) ('up',BUTTON) ('key',NAME) ('text',str) ('quit',)
   present(rgb_bytes_320x240)   audio_backend (or None)   close()
Buttons: UP DOWN LEFT RIGHT A B X Y START SELECT.  Keys (keyboard): RETURN BACKSPACE SPACE TAB ESCAPE F1."""
import threading, time, traceback, sys
import controls
from bindings import Bindings, Setup
from hgr_rgb import Canvas
DIRS=('UP','DOWN','LEFT','RIGHT')
class App:
    def __init__(self,game,backend,fps=30,log=None,bindings=None,force_setup=False):
        self.bind=bindings or Bindings(None); self.setup=None; self.force_setup=force_setup
        self.game=game; self.b=backend; self.fps=fps; self.canvas=Canvas(game.font); self.held={}; self.pad_mode=True
        self.done=False; self.error=None; self.log=log or (lambda *a:None); self.frames=0
        game.headless=False; game.quit=False
        import os
        sp=float(os.environ.get('OREGON_SPEED','1.0')); game.speed=sp if sp>0 else 1.0
        game.it.rate=(1200.0*sp) if sp>0 else None                 # ~Applesoft speed; per-day pacing comes from USR(26). OREGON_SPEED=0 disables pacing
        if getattr(backend,'audio_backend',None): game.audio.set_backend(backend.audio_backend)
        if hasattr(game,'load_travel_delay'): game.load_travel_delay()
        if self.force_setup or not self.bind.map: self.start_setup()
    # ---- button setup ----
    def start_setup(self):
        self.held.clear(); self.setup=Setup(time.time()); self.log('button setup started')
    def setup_step(self,now):
        st=self.setup; st.tick(now)
        if st.aborted:
            self.log('button setup: no input received - using the default key/pad mapping'); self.setup=None
        elif st.finished:
            self.bind.map=st.result(); ok=self.bind.save(); self.log('button setup saved' if ok else 'button setup: could not save (using it for this session only)',self.bind.map); self.setup=None
        elif st.redo: self.setup=Setup(now)
    def raw(self,ident,down):
        now=time.time()
        if self.setup: self.setup.feed(ident,down,now); return
        b=self.bind.lookup(ident)
        if b: self.button(b,down,now)
    def button(self,b,down,now):
        if down:
            if b not in self.held: self.held[b]=[now,now]; self.press(b)
        else: self.held.pop(b,None)
    # ---- input ----
    def press(self,btn):
        g=self.game
        if g.mode in ('raft','hunt') and len(g.keys)>3: return        # don't let held-direction repeats pile up
        n=getattr(self,'npress',0)
        if n<400 and btn not in ('UP','DOWN','LEFT','RIGHT'): self.npress=n+1; self.log('press',btn,'mode',g.mode)       # diagnostic: shows in log.txt which button did what
        controls.route(g,btn)
    def handle(self,ev):
        k=ev[0]; now=time.time()
        if k=='quit': self.done=True; return
        if k=='raw': return self.raw(ev[1],ev[2])
        if self.setup: return                                          # setup screen is open: only raw events matter
        if k=='text':
            if self.game.mode in ('text','choice'):
                self.pad_mode=False
                for ch in ev[1]:
                    if 32<=ord(ch)<127: self.game.keys.append(ord(ch))
            return
        if self.bind.map: return                                       # saved button setup in use: ignore the older pre-mapped events (avoids double presses)
        if k=='down':
            if ev[1] not in self.held: self.held[ev[1]]=[now,now]; self.press(ev[1])
        elif k=='up': self.held.pop(ev[1],None)
        elif k=='key':
            name=ev[1]
            if name=='ESCAPE': self.held['SELECT']=self.held.get('SELECT',[now,now])
            m={'RETURN':'A' if self.pad_mode else 'START','BACKSPACE':'B','SPACE':'X','TAB':'Y','F1':'START'}.get(name)
            if m: self.press(m)
    def repeat(self):
        now=time.time()
        for b,(t0,tl) in list(self.held.items()):
            if b in DIRS and now-t0>0.40 and now-tl>0.09: self.held[b][1]=now; self.press(b)
        if 'SELECT' in self.held and 'START' in self.held and now-max(self.held['SELECT'][0],self.held['START'][0])>0.6: self.done=True
        if 'X' in self.held and 'START' in self.held and now-max(self.held['X'][0],self.held['START'][0])>1.0: self.start_setup()      # hold START+X: redo button setup
    # ---- game thread ----
    def run_game(self,program='MENU'):
        try: self.game.run_program(program)
        except Exception: self.error=traceback.format_exc(); self.log(self.error)
        self.done=True
    def run(self,program='MENU'):
        th=threading.Thread(target=self.run_game,args=(program,),daemon=True); th.start(); dt=1.0/self.fps
        try:
            while not self.done:
                t0=time.time()
                for ev in self.b.poll(): self.handle(ev)
                if self.setup: self.setup_step(t0)
                else: self.repeat()
                if self.setup: self.b.present(self.canvas.plain(self.setup.lines()))
                else: self.b.present(self.canvas.frame(bytes(self.game.scr.scr),controls.hint(self.game)))
                self.frames+=1
                rest=dt-(time.time()-t0)
                if rest>0: time.sleep(rest)
        finally:
            self.game.quit=True; time.sleep(0.05); self.b.close()
        return self.error
