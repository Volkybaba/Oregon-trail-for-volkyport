import sys,time,os,tempfile,json
sys.path.insert(0,''+__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'')
import app as A, controls, ime
from bindings import Bindings
class Obj: pass
def glyphs(): return {c:(6,0,bytes([0x1F,0x11,0x11,0x11,0x1F,0,0,0])) for c in range(32,128)}
def mkgame():
    g=Obj(); g.font=Obj(); g.font.glyph=glyphs(); g.scr=Obj(); g.scr.scr=bytearray(40*192); g.keys=[]; g.mode='space'; g.quit=False
    g.it=Obj(); g.it.rate=None; g.audio=None; g.travel_delay=0.3; g.saved=[]
    g.save_travel_delay=lambda: g.saved.append(g.travel_delay); g.load_travel_delay=lambda: None
    g.run_program=lambda n: None; g.pending=None; g.ime_cands=[]
    return g
class BE:
    audio_backend=None
    def poll(self): return []
    def present(self,fb): self.last=fb
    def close(self): pass
tmp=tempfile.mkdtemp(); path=os.path.join(tmp,'controls.json')
g=mkgame(); be=BE(); app=A.App(g,be,log=lambda *a:print('LOG',*a),bindings=Bindings(path))
assert app.setup is not None, 'setup should start when no bindings'
# physical buttons as seen on a device where gptokeyb makes keys for some and pad events for others
phys=[('hat:0:UP','key:1073741906'),('hat:0:DOWN',None),('hat:0:LEFT',None),('hat:0:RIGHT',None),('jbtn:0','key:13'),('jbtn:1',None),('jbtn:2',None),('jbtn:3',None),('jbtn:7','key:1073741882'),'START']
def press(*idents,hold=0.05):
    for i in idents:
        if i: app.handle(('raw',i,True))
    time.sleep(hold)
    for i in idents:
        if i: app.handle(('raw',i,False))
    time.sleep(0.35)
    app.setup_step(time.time())
time.sleep(0.4)
for item in phys:
    if item=='START': press('jbtn:7','key:1073741882')            # START pressed again to skip SELECT (dual-source)
    else: press(*item)
print('phase after binding:',app.setup.phase, 'note:',app.setup.note)
assert app.setup.phase=='test'
print(*app.setup.lines(),sep='\n')
frame=app.canvas.plain(app.setup.lines()); assert len(frame)==320*240*3
# test page: press everything
for ident in ('hat:0:UP','hat:0:DOWN','hat:0:LEFT','hat:0:RIGHT','jbtn:0','jbtn:1','jbtn:2','jbtn:3'): press(ident)
assert not app.setup.finished
press('jbtn:7'); 
print('setup after START:',app.setup)
assert app.setup is None and os.path.exists(path)
m=json.load(open(path))['map']; print(m)
assert m['hat:0:UP']=='UP' and m['jbtn:0']=='A' and m['jbtn:7']=='START' and 'SELECT' not in m.values()
# --- in game ---
g.mode='travel'; g.keys[:]=[]
app.handle(('down','A')); assert g.keys==[], 'legacy events must be ignored when bindings exist'
for b in ('jbtn:0','jbtn:1','jbtn:2','jbtn:3','jbtn:7'):
    g.keys[:]=[]; app.handle(('raw',b,True)); app.handle(('raw',b,False)); assert g.keys==[13],(b,g.keys)
d0=g.travel_delay; app.handle(('raw','hat:0:LEFT',True)); app.handle(('raw','hat:0:LEFT',False)); print('delay',d0,'->',g.travel_delay,g.saved); assert g.travel_delay>d0
app.handle(('raw','hat:0:RIGHT',True)); app.handle(('raw','hat:0:RIGHT',False)); assert abs(g.travel_delay-d0)<1e-9
print(controls.hint(g))
g.mode='text'; g.keys[:]=[]; app.held.clear(); app.handle(('raw','hat:0:UP',True)); assert g.keys==[ime.UP]; app.handle(('raw','hat:0:UP',False))
g.mode='space'; g.keys[:]=[]; app.handle(('raw','jbtn:3',True)); assert g.keys==[32]
# saved bindings reload
b2=Bindings(path); assert b2.load() and b2.map==m
# redo combo
app.held.clear(); app.handle(('raw','jbtn:2',True)); app.handle(('raw','jbtn:7',True)); 
for v in app.held.values(): v[0]-=1.5
app.repeat(); assert app.setup is not None; print('redo combo OK')
# no-input abort
app.setup=A.Setup(time.time()-30); app.setup_step(time.time()); assert app.setup is None; print('abort OK')
# resting trigger axis ignored at start, duplicate ident rejected
s=A.Setup(1000.0); s.feed('axis:2:-',True,1000.2); assert not s.any_input
s.feed('hat:0:UP',True,1001); s.feed('hat:0:UP',False,1001.1); s.feed('hat:0:UP',True,1002); print(s.note); assert 'Already' in s.note
print('ALL OK')
