"""Maps handheld buttons to game keys depending on what the game is waiting for (Game.mode)."""
import ime
ARROW={'UP':11,'DOWN':10,'LEFT':8,'RIGHT':21}              # Apple II arrow key codes
CYCLE={'UP':ime.UP,'DOWN':ime.DOWN,'LEFT':ime.FAST_UP,'RIGHT':ime.FAST_DOWN,'A':ime.ACCEPT,'B':ime.BACK,'X':ime.CLASS,'START':13}
HUNT={'UP':11,'DOWN':10,'LEFT':8,'RIGHT':21,'A':32,'B':13,'X':ord(','),'Y':ord('.'),'START':27}
ANY=('A','B','X','Y','START')                              # D-pad does NOT dismiss 'press a key' screens (accidental presses)
def route(game,button):
    """Translate a logical button press into entries on game.keys."""
    m=game.mode
    if m=='hunt': k=HUNT.get(button)
    elif m=='raft': k=ARROW.get(button)
    elif m=='travel':                                          # wagon is moving: ANY face button / Start stops it and brings up the situation menu
        if button in ('A','B','X','Y','START'): game.keys[:]=[13]; return
        if button in ('LEFT','RIGHT'): adjust_speed(game,0.1 if button=='LEFT' else -0.1)      # LEFT = slower, RIGHT = faster
        k=None
    elif m in ('text','choice','digits'): k=CYCLE.get(button)
    else: k=32 if button in ANY else None                       # 'space' mode: any button continues
    if k is not None: game.keys.append(k)
def adjust_speed(game,d):
    """Change the pause per trail step (seconds). Remembered between sessions."""
    game.travel_delay=round(min(2.0,max(0.0,getattr(game,'travel_delay',0.0)+d)),2)
    try: game.save_travel_delay()
    except Exception: pass
def hint(game):
    """Two short lines for the on-screen help bar."""
    m=game.mode; p=getattr(game,'pending',None)
    cur=('[ %s ]  '%ime.label(p)) if p else ''
    if m in ('text','choice') and getattr(game,'ime_cands',None)==['Y','N']: return [cur+'UP/DOWN: Yes / No   A: select','']
    if m=='text': return [cur+'UP/DOWN: letter   A: add   B: delete','X: next group  L/R: skip 5   START: done']
    if m=='choice': return [cur+'UP/DOWN: choose   A: select','']
    if m=='digits': return [cur+'UP/DOWN: choose   A: select','B: undo   START: confirm']
    if m=='travel':
        dl=getattr(game,'travel_delay',0.0)
        return ['Any button: stop and size up the situation','LEFT: slower  RIGHT: faster  (pause %.1f s/day)'%dl]
    if m=='hunt': return ['D-pad: aim   A: fire   B: walk/stop','X/Y: turn rifle   START: end hunt']
    if m=='raft': return ['D-pad: steer the raft','']
    return ['Press any button to continue','']
