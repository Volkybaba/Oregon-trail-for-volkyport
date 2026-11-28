"""SDL2 backend (PySDL2) for PortMaster handhelds. UNTESTED on real hardware: written without PySDL2 available in the authoring sandbox."""
import ctypes, os
import sdl2
W,H=320,240
class SDLAudio:
    """Queues 22050 Hz mono S16 PCM. The device is opened allowing ANY format change, and the PCM is converted here to whatever the device
    really is (rate / channels / sample format), so music can never play at the wrong speed because the conversion was skipped."""
    SRC_RATE=22050
    def __init__(self,log=print):
        spec=sdl2.SDL_AudioSpec(self.SRC_RATE,sdl2.AUDIO_S16LSB,1,1024); got=sdl2.SDL_AudioSpec(0,0,0,0)
        self.dev=sdl2.SDL_OpenAudioDevice(None,0,spec,ctypes.byref(got),sdl2.SDL_AUDIO_ALLOW_ANY_CHANGE)
        if self.dev==0: raise RuntimeError('audio: '+sdl2.SDL_GetError().decode())
        self.rate=got.freq or self.SRC_RATE; self.chan=got.channels or 1; self.fmt=got.format
        log('audio device: %d Hz, %d ch, format 0x%04x'%(self.rate,self.chan,self.fmt))
        sdl2.SDL_PauseAudioDevice(self.dev,0)
    def convert(self,pcm):
        from array import array
        a=array('h'); a.frombytes(pcm[:len(pcm)//2*2])
        if self.rate!=self.SRC_RATE:                                   # nearest-neighbour resample (the tunes are square waves)
            n=int(len(a)*self.rate/self.SRC_RATE); r=self.SRC_RATE/self.rate; last=len(a)-1
            a=array('h',[a[min(last,int(i*r))] for i in range(n)])
        if self.chan>1:
            o=array('h',bytes(2*len(a)*self.chan))
            for c in range(self.chan): o[c::self.chan]=a
            a=o
        if self.fmt in (sdl2.AUDIO_S16MSB,) : a.byteswap()
        if self.fmt==sdl2.AUDIO_F32SYS if hasattr(sdl2,'AUDIO_F32SYS') else False:
            f=array('f',[v/32768.0 for v in a]); return f.tobytes()
        if self.fmt in (sdl2.AUDIO_U16LSB,sdl2.AUDIO_U16MSB): a=array('H',[(v+32768)&0xFFFF for v in a])
        if self.fmt in (sdl2.AUDIO_U8,): return bytes(((v>>8)+128)&0xFF for v in a)
        if self.fmt in (sdl2.AUDIO_S8,): return bytes((v>>8)&0xFF for v in a)
        return a.tobytes()
    def play(self,pcm,sustain):
        if sustain: sdl2.SDL_ClearQueuedAudio(self.dev)
        sdl2.SDL_QueueAudio(self.dev,pcm,len(pcm))
    def prepare(self,pcm): return self.convert(pcm)
    def busy(self): return sdl2.SDL_GetQueuedAudioSize(self.dev)>0
    def stop(self): sdl2.SDL_ClearQueuedAudio(self.dev)
KEYS={sdl2.SDLK_UP:'UP',sdl2.SDLK_DOWN:'DOWN',sdl2.SDLK_LEFT:'LEFT',sdl2.SDLK_RIGHT:'RIGHT'}
KEYBTN={sdl2.SDLK_ESCAPE:'SELECT',sdl2.SDLK_F1:'START',sdl2.SDLK_F2:'B',sdl2.SDLK_F3:'X',sdl2.SDLK_F4:'Y'}
KEYNAME={sdl2.SDLK_RETURN:'RETURN',sdl2.SDLK_KP_ENTER:'RETURN',sdl2.SDLK_BACKSPACE:'BACKSPACE',sdl2.SDLK_SPACE:'SPACE',sdl2.SDLK_TAB:'TAB'}
CBTN={sdl2.SDL_CONTROLLER_BUTTON_A:'A',sdl2.SDL_CONTROLLER_BUTTON_B:'B',sdl2.SDL_CONTROLLER_BUTTON_X:'X',sdl2.SDL_CONTROLLER_BUTTON_Y:'Y',
      sdl2.SDL_CONTROLLER_BUTTON_START:'START',sdl2.SDL_CONTROLLER_BUTTON_BACK:'SELECT',sdl2.SDL_CONTROLLER_BUTTON_DPAD_UP:'UP',
      sdl2.SDL_CONTROLLER_BUTTON_DPAD_DOWN:'DOWN',sdl2.SDL_CONTROLLER_BUTTON_DPAD_LEFT:'LEFT',sdl2.SDL_CONTROLLER_BUTTON_DPAD_RIGHT:'RIGHT'}
JBTN={0:'A',1:'B',2:'X',3:'Y',6:'SELECT',7:'START'}            # fallback for joysticks without an SDL controller mapping
class SDL2Backend:
    name='sdl2'
    def __init__(self,fullscreen=True,log=print,input_mode='sdl'):
        self.log=log; self.stick={}; self.pads={}; self.input_mode=input_mode; self.gc_ids=set(); self.diag=0; self.axseen=set()
        if sdl2.SDL_Init(sdl2.SDL_INIT_VIDEO|sdl2.SDL_INIT_AUDIO|sdl2.SDL_INIT_JOYSTICK|sdl2.SDL_INIT_GAMECONTROLLER)!=0: raise RuntimeError('SDL init: '+sdl2.SDL_GetError().decode())
        sdl2.SDL_SetHint(sdl2.SDL_HINT_RENDER_SCALE_QUALITY,b'0')
        err=lambda: sdl2.SDL_GetError().decode(errors='ignore')
        self.win=None
        for fs in ([True,False] if fullscreen else [False]):                 # fullscreen-desktop first, then a plain window
            flags=sdl2.SDL_WINDOW_SHOWN|(sdl2.SDL_WINDOW_FULLSCREEN_DESKTOP if fs else 0)
            self.win=sdl2.SDL_CreateWindow(b'The Oregon Trail',sdl2.SDL_WINDOWPOS_CENTERED,sdl2.SDL_WINDOWPOS_CENTERED,640,480,flags)
            if self.win: break
            self.log('window creation failed (fullscreen=%s): %s'%(fs,err()))
        if not self.win: raise RuntimeError('SDL_CreateWindow failed: '+err())
        self.ren=None
        for rflags,label in ((sdl2.SDL_RENDERER_ACCELERATED|sdl2.SDL_RENDERER_PRESENTVSYNC,'accelerated+vsync'),(sdl2.SDL_RENDERER_ACCELERATED,'accelerated'),(sdl2.SDL_RENDERER_SOFTWARE,'software')):
            self.ren=sdl2.SDL_CreateRenderer(self.win,-1,rflags)
            if self.ren: self.log('renderer:',label); break
            self.log('renderer %s failed: %s'%(label,err()))
        if not self.ren: raise RuntimeError('SDL_CreateRenderer failed: '+err())
        sdl2.SDL_RenderSetLogicalSize(self.ren,W,H)
        self.tex=sdl2.SDL_CreateTexture(self.ren,sdl2.SDL_PIXELFORMAT_RGB24,sdl2.SDL_TEXTUREACCESS_STREAMING,W,H)
        if not self.tex: raise RuntimeError('SDL_CreateTexture failed: '+err())
        self._warned=False
        sdl2.SDL_ShowCursor(0); sdl2.SDL_StartTextInput()
        self.axseen=set()
        for i in range(sdl2.SDL_NumJoysticks()): self._open(i)                  # always open pads: the button setup learns whichever source really works
        try: self.audio_backend=SDLAudio(self.log)
        except Exception as e: self.log('audio disabled:',e); self.audio_backend=None
    def _open(self,i):
        if i in self.pads: return
        try:
            name=sdl2.SDL_JoystickNameForIndex(i); name=name.decode(errors='ignore') if name else '?'
            if sdl2.SDL_IsGameController(i):
                pad=sdl2.SDL_GameControllerOpen(i); self.pads[i]=pad
                self.gc_ids.add(sdl2.SDL_JoystickInstanceID(sdl2.SDL_GameControllerGetJoystick(pad))); self.log('pad %d: %s (SDL game controller)'%(i,name))
            else:
                j=sdl2.SDL_JoystickOpen(i); self.pads[i]=j
                self.log('pad %d: %s (raw joystick: %d axes, %d buttons, %d hats)'%(i,name,sdl2.SDL_JoystickNumAxes(j),sdl2.SDL_JoystickNumButtons(j),sdl2.SDL_JoystickNumHats(j)))
        except Exception as e: self.log('pad open failed',i,e)
    def _dir(self,out,nm,on):
        if on and not self.stick.get(nm): self.stick[nm]=True; out.append(('down',nm))
        elif not on and self.stick.get(nm): self.stick[nm]=False; out.append(('up',nm))
    def poll(self):
        """Events: ('raw',ident,down) for EVERY key / pad button / hat / axis (used by the button setup), plus the older pre-mapped
        ('down'|'up',BUTTON) / ('key',NAME) / ('text',str) events (used only until a button setup has been saved)."""
        out=[]; ev=sdl2.SDL_Event(); legacy=self.input_mode!='keys'
        raw=lambda i,d: out.append(('raw',i,d))
        while sdl2.SDL_PollEvent(ctypes.byref(ev)):
            t=ev.type
            if t==sdl2.SDL_QUIT: out.append(('quit',))
            elif t in (sdl2.SDL_KEYDOWN,sdl2.SDL_KEYUP):
                sym=ev.key.keysym.sym; down=(t==sdl2.SDL_KEYDOWN)
                if ev.key.repeat: continue
                raw('key:%d'%sym,down)
                if sym in KEYS: out.append(('down' if down else 'up',KEYS[sym]))
                elif sym in KEYBTN: out.append(('down' if down else 'up',KEYBTN[sym]))
                elif down and sym in KEYNAME: out.append(('key',KEYNAME[sym]))
            elif t==sdl2.SDL_TEXTINPUT: out.append(('text',ev.text.text.decode('utf8','ignore')))
            elif t in (sdl2.SDL_CONTROLLERBUTTONDOWN,sdl2.SDL_CONTROLLERBUTTONUP):
                d=(t==sdl2.SDL_CONTROLLERBUTTONDOWN); raw('cbtn:%d'%ev.cbutton.button,d)
                b=CBTN.get(ev.cbutton.button)
                if b and legacy: out.append(('down' if d else 'up',b))
            elif t==sdl2.SDL_CONTROLLERAXISMOTION:
                ax,val=ev.caxis.axis,ev.caxis.value
                names={sdl2.SDL_CONTROLLER_AXIS_LEFTX:('LEFT','RIGHT'),sdl2.SDL_CONTROLLER_AXIS_LEFTY:('UP','DOWN')}.get(ax)
                if names and legacy: self._dir(out,names[0],val<-16000); self._dir(out,names[1],val>16000)
            elif t in (sdl2.SDL_JOYBUTTONDOWN,sdl2.SDL_JOYBUTTONUP):
                d=(t==sdl2.SDL_JOYBUTTONDOWN); raw('jbtn:%d'%ev.jbutton.button,d)
                if self.diag<80: self.diag+=1; self.log('joy button',ev.jbutton.button,'down' if d else 'up')
                if legacy and ev.jbutton.which not in self.gc_ids:
                    b=JBTN.get(ev.jbutton.button)
                    if b: out.append(('down' if d else 'up',b))
            elif t==sdl2.SDL_JOYHATMOTION:
                v=ev.jhat.value
                if self.diag<80: self.diag+=1; self.log('joy hat',ev.jhat.hat,v)
                for nm,mask in (('UP',sdl2.SDL_HAT_UP),('DOWN',sdl2.SDL_HAT_DOWN),('LEFT',sdl2.SDL_HAT_LEFT),('RIGHT',sdl2.SDL_HAT_RIGHT)):
                    on=bool(v&mask); k=('hat',ev.jhat.hat,nm)
                    if on!=self.stick.get(k,False): self.stick[k]=on; raw('hat:%d:%s'%(ev.jhat.hat,nm),on)
                    if legacy and ev.jhat.which not in self.gc_ids: self._dir(out,nm,on)
            elif t==sdl2.SDL_JOYAXISMOTION:
                ax,val=ev.jaxis.axis,ev.jaxis.value
                if self.diag<80 and abs(val)>16000: self.diag+=1; self.log('joy axis',ax,val)
                first=ax not in self.axseen; self.axseen.add(ax)
                for sg,on in (('-',val<-16000),('+',val>16000)):
                    k=('axis',ax,sg)
                    if on!=self.stick.get(k,False):
                        self.stick[k]=on
                        if not (first and on): raw('axis:%d:%s'%(ax,sg),on)       # a stick/trigger already deflected at start-up is not a press
                if legacy and ev.jaxis.which not in self.gc_ids:
                    if ax in (0,6): self._dir(out,'LEFT',val<-16000); self._dir(out,'RIGHT',val>16000)
                    elif ax in (1,7): self._dir(out,'UP',val<-16000); self._dir(out,'DOWN',val>16000)
            elif t in (sdl2.SDL_CONTROLLERDEVICEADDED,sdl2.SDL_JOYDEVICEADDED): self._open(ev.cdevice.which)
        return out
    def present(self,fb):
        if sdl2.SDL_UpdateTexture(self.tex,None,fb,W*3)!=0 and not self._warned:
            self._warned=True; self.log('SDL_UpdateTexture failed:',sdl2.SDL_GetError().decode(errors='ignore'))
        sdl2.SDL_RenderClear(self.ren)
        sdl2.SDL_RenderCopy(self.ren,self.tex,None,None); sdl2.SDL_RenderPresent(self.ren)
    def close(self):
        try:
            sdl2.SDL_DestroyTexture(self.tex); sdl2.SDL_DestroyRenderer(self.ren); sdl2.SDL_DestroyWindow(self.win); sdl2.SDL_Quit()
        except Exception: pass
