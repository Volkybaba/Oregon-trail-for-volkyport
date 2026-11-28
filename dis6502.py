import sys
# opcode table: (mnemonic, mode)
T={}
def add(m,modes):
    for op,mode in modes.items(): T[op]=(m,mode)
imp,acc,imm,zp,zpx,zpy,ab,abx,aby,ind,inx,iny,rel='imp acc imm zp zpx zpy ab abx aby ind inx iny rel'.split()
for m,ops in {
'ADC':{0x69:imm,0x65:zp,0x75:zpx,0x6D:ab,0x7D:abx,0x79:aby,0x61:inx,0x71:iny},
'AND':{0x29:imm,0x25:zp,0x35:zpx,0x2D:ab,0x3D:abx,0x39:aby,0x21:inx,0x31:iny},
'ASL':{0x0A:acc,0x06:zp,0x16:zpx,0x0E:ab,0x1E:abx},
'BCC':{0x90:rel},'BCS':{0xB0:rel},'BEQ':{0xF0:rel},'BMI':{0x30:rel},'BNE':{0xD0:rel},'BPL':{0x10:rel},'BVC':{0x50:rel},'BVS':{0x70:rel},
'BIT':{0x24:zp,0x2C:ab},'BRK':{0x00:imp},'CLC':{0x18:imp},'CLD':{0xD8:imp},'CLI':{0x58:imp},'CLV':{0xB8:imp},
'CMP':{0xC9:imm,0xC5:zp,0xD5:zpx,0xCD:ab,0xDD:abx,0xD9:aby,0xC1:inx,0xD1:iny},
'CPX':{0xE0:imm,0xE4:zp,0xEC:ab},'CPY':{0xC0:imm,0xC4:zp,0xCC:ab},
'DEC':{0xC6:zp,0xD6:zpx,0xCE:ab,0xDE:abx},'DEX':{0xCA:imp},'DEY':{0x88:imp},
'EOR':{0x49:imm,0x45:zp,0x55:zpx,0x4D:ab,0x5D:abx,0x59:aby,0x41:inx,0x51:iny},
'INC':{0xE6:zp,0xF6:zpx,0xEE:ab,0xFE:abx},'INX':{0xE8:imp},'INY':{0xC8:imp},
'JMP':{0x4C:ab,0x6C:ind},'JSR':{0x20:ab},
'LDA':{0xA9:imm,0xA5:zp,0xB5:zpx,0xAD:ab,0xBD:abx,0xB9:aby,0xA1:inx,0xB1:iny},
'LDX':{0xA2:imm,0xA6:zp,0xB6:zpy,0xAE:ab,0xBE:aby},'LDY':{0xA0:imm,0xA4:zp,0xB4:zpx,0xAC:ab,0xBC:abx},
'LSR':{0x4A:acc,0x46:zp,0x56:zpx,0x4E:ab,0x5E:abx},'NOP':{0xEA:imp},
'ORA':{0x09:imm,0x05:zp,0x15:zpx,0x0D:ab,0x1D:abx,0x19:aby,0x01:inx,0x11:iny},
'PHA':{0x48:imp},'PHP':{0x08:imp},'PLA':{0x68:imp},'PLP':{0x28:imp},
'ROL':{0x2A:acc,0x26:zp,0x36:zpx,0x2E:ab,0x3E:abx},'ROR':{0x6A:acc,0x66:zp,0x76:zpx,0x6E:ab,0x7E:abx},
'RTI':{0x40:imp},'RTS':{0x60:imp},
'SBC':{0xE9:imm,0xE5:zp,0xF5:zpx,0xED:ab,0xFD:abx,0xF9:aby,0xE1:inx,0xF1:iny},
'SEC':{0x38:imp},'SED':{0xF8:imp},'SEI':{0x78:imp},
'STA':{0x85:zp,0x95:zpx,0x8D:ab,0x9D:abx,0x99:aby,0x81:inx,0x91:iny},
'STX':{0x86:zp,0x96:zpy,0x8E:ab},'STY':{0x84:zp,0x94:zpx,0x8C:ab},
'TAX':{0xAA:imp},'TAY':{0xA8:imp},'TSX':{0xBA:imp},'TXA':{0x8A:imp},'TXS':{0x9A:imp},'TYA':{0x98:imp}}.items(): add(m,ops)
SZ={imp:1,acc:1,imm:2,zp:2,zpx:2,zpy:2,inx:2,iny:2,rel:2,ab:3,abx:3,aby:3,ind:3}
LBL={0xFDED:'COUT',0xFC58:'HOME',0xFD8E:'CROUT',0xFDF0:'COUTZ',0xFD0C:'RDKEY',0xFBC1:'BASCALC',0xFCA8:'WAIT',0xE000:'BASIC',0xFFC7:'ZEROD',
 0xDD67:'FRMNUM',0xE752:'GETADR',0xDEBE:'CHKCOM',0xDEC9:'SYNERR',0xDFE3:'PTRGET',0xDD7B:'FRMEVL',0xE6F8:'GETBYT',0xE7A3:'GTBYTC',0xDB3A:'STRPRT',0xD61A:'NEXTSTMT',
 0xBA00:'DOS_BA00',0xA56E:'DOS_A56E',0xC000:'KBD',0xC010:'KBDSTRB',0xC050:'TXTCLR',0xC051:'TXTSET',0xC052:'MIXCLR',0xC053:'MIXSET',0xC054:'LOWSCR',0xC055:'HISCR',0xC056:'LORES',0xC057:'HIRES',0xC030:'SPKR'}
def dis(data,base,start=0,end=None,labels=None):
    end=end or len(data); p=start; out=[]
    labels=labels or {}
    while p<end:
        a=base+p; op=data[p]
        if op not in T: out.append(f"{a:04X}: {op:02X}        .BYTE ${op:02X}"); p+=1; continue
        m,mode=T[op]; n=SZ[mode]
        b=data[p:p+n]
        if len(b)<n: break
        v=b[1] if n==2 else (b[1]|b[2]<<8 if n==3 else 0)
        def nm(x): return LBL.get(x,labels.get(x,f'${x:04X}'))
        if mode==imp: o=m
        elif mode==acc: o=m+' A'
        elif mode==imm: o=f'{m} #${v:02X}'
        elif mode==rel:
            t=a+2+(v-256 if v>127 else v); o=f'{m} {nm(t)}'
        elif mode in(zp,): o=f'{m} ${v:02X}'
        elif mode==zpx: o=f'{m} ${v:02X},X'
        elif mode==zpy: o=f'{m} ${v:02X},Y'
        elif mode==ab: o=f'{m} {nm(v)}'
        elif mode==abx: o=f'{m} {nm(v)},X'
        elif mode==aby: o=f'{m} {nm(v)},Y'
        elif mode==ind: o=f'{m} ({nm(v)})'
        elif mode==inx: o=f'{m} (${v:02X},X)'
        elif mode==iny: o=f'{m} (${v:02X}),Y'
        out.append(f"{a:04X}: {' '.join('%02X'%x for x in b):<9} {o}")
        p+=n
    return '\n'.join(out)
if __name__=='__main__':
    f,base=sys.argv[1],int(sys.argv[2],16); s=int(sys.argv[3],16) if len(sys.argv)>3 else 0; e=int(sys.argv[4],16) if len(sys.argv)>4 else None
    print(dis(open(f,'rb').read(),base,s,e))
