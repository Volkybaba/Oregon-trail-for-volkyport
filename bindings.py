"""Button setup: learn which raw input (keyboard key, pad button, hat direction or stick axis) is each logical button, so the game
works on any handheld whatever gptokeyb / SDL controller mappings do. Raw inputs are strings: key:<sym> cbtn:<n> jbtn:<n> hat:<h>:<DIR> axis:<n>:<+|->."""
import json, os, time
ACTIONS=[('UP','D-pad UP'),('DOWN','D-pad DOWN'),('LEFT','D-pad LEFT'),('RIGHT','D-pad RIGHT'),('A','button A  (select / confirm)'),
         ('B','button B  (back / delete)'),('X','button X'),('Y','button Y'),('START','START  (finish / stop wagon)'),('SELECT','SELECT  (optional: START skips)')]
class Bindings:
    def __init__(self,path=None): self.path=path; self.map={}
    def load(self):
        try:
            d=json.load(open(self.path)); m=d.get('map',{})
            if isinstance(m,dict) and all(v in dict(ACTIONS) for v in m.values()) and len(set(m.values()))>=9: self.map=m; return True
        except Exception: pass
        return False
    def save(self):
        try:
            os.makedirs(os.path.dirname(self.path) or '.',exist_ok=True); json.dump({'version':1,'map':self.map},open(self.path,'w'),indent=1); return True
        except Exception: return False
    def delete(self):
        try: os.remove(self.path)
        except Exception: pass
    def lookup(self,ident): return self.map.get(ident)
    def name_of(self,logical): return ', '.join(k for k,v in self.map.items() if v==logical) or '-'
class Setup:
    """Asks for one press per action in ACTIONS, then a test page where every button can be tried (START = play, SELECT = redo). Pure logic."""
    GAP=0.30; STALE=1.5; NO_INPUT_ABORT=25.0
    def __init__(self,now=None):
        self.t0=self.last=now if now is not None else time.time(); self.i=0; self.map={}; self.down=set(); self.phase='bind'; self.note=''
        self.tested=set(); self.any_input=False; self.aborted=False; self.finished=False; self.redo=False
    @property
    def action(self): return ACTIONS[self.i][0] if self.i<len(ACTIONS) else None
    def tick(self,now):
        if self.phase=='bind' and not self.any_input and now-self.t0>self.NO_INPUT_ABORT: self.aborted=True
    def armed(self,now):
        if self.down and now-self.last>self.STALE: self.down.clear()          # a release was lost: don't stay stuck
        return not self.down and now-self.last>self.GAP
    def feed(self,ident,down,now):
        if not down: self.down.discard(ident); return
        if self.phase=='bind' and ident.startswith('axis') and now-self.t0<1.0: return      # ignore resting triggers reported at start-up
        self.any_input=True
        if ident in self.down: return
        was_armed=self.armed(now); self.down.add(ident)
        if self.phase=='test':
            b=self.map.get(ident)
            if b: self.tested.add(b)
            if b=='START': self.finished=True
            elif b=='SELECT': self.redo=True
            return
        if not was_armed: return                                      # the same physical press arriving from a second source (key + pad)
        self.last=now; act=self.action
        if act=='SELECT' and self.map.get(ident)=='START': self.i+=1  # START pressed again = skip the optional SELECT
        elif ident in self.map: self.note='Already used for %s - try another'%self.map[ident]; return
        else: self.map[ident]=act; self.i+=1; self.note=''
        if self.i>=len(ACTIONS): self.phase='test'
    def result(self): return dict(self.map)
    def lines(self):
        """Text for the setup screen: list of strings or (string,colour)."""
        Y=(255,220,80); G=(120,230,120); D=(150,150,150)
        if self.phase=='bind':
            out=['BUTTON SETUP','','Press each button when asked','']
            for n,(k,label) in enumerate(ACTIONS):
                mark='[x]' if n<self.i else ('>>' if n==self.i else '   ')
                out.append(('%s  %s'%(mark,label),G if n<self.i else (Y if n==self.i else D)))
            if self.note: out+=['',(self.note,(255,120,120))]
            if not self.any_input: out+=['',('No button pressed yet...',D)]
            return out
        out=['BUTTON TEST','','Press every button: it turns green','']
        for k,label in ACTIONS:
            if k=='SELECT' and k not in self.map.values(): continue
            out.append(('%s  %s'%('[x]' if k in self.tested else '[ ]',label.split('  ')[0]),G if k in self.tested else D))
        out+=['','START: play the game','SELECT: redo button setup' if 'SELECT' in self.map.values() else 'In game: hold START+X to redo']
        return out
