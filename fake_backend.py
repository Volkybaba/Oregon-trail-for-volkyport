"""Fake backend for headless tests of app.App: scripted events, captures frames."""
import time
class FakeBackend:
    audio_backend=None
    def __init__(self,script): self.script=list(script); self.frames=[]; self.t0=time.time(); self.closed=False
    def poll(self):
        out=[]
        while self.script and self.script[0][0]<=time.time()-self.t0: out.append(self.script.pop(0)[1])
        return out
    def present(self,fb): self.frames.append(fb)
    def close(self): self.closed=True
