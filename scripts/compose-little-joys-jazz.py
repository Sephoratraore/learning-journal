"""Original Everinward instrumental: Window Seat. No borrowed music."""
import struct, random
from pathlib import Path

TPQ = 480
tempo = 72
rng = random.Random(1063)
events = []
def vlq(n):
    b=[n&127]; n >>=7
    while n: b.insert(0,(n&127)|128); n >>=7
    return bytes(b)
def event(beat,data):
    events.append((round(max(0,beat)*TPQ),bytes(data)))
def note(ch,p,beat,duration,vel):
    event(beat,[0x90+ch,p,max(1,min(127,vel))])
    event(beat+duration,[0x80+ch,p,0])
def cc(ch,n,v): event(0,[0xb0+ch,n,v])
def prog(ch,p): event(0,[0xc0+ch,p])
# Acoustic piano, upright bass, very quiet brush kit.
prog(0,0); prog(1,32); prog(9,40)
for ch,vol,pan in [(0,86,57),(1,76,69),(9,34,64)]:
    cc(ch,7,vol); cc(ch,10,pan); cc(ch,91,33 if ch==0 else 14)
event(0,[0xff,0x51,3,*round(60000000/tempo).to_bytes(3,'big')])
# 16 bars, a gentle original melody and extended jazz harmony.
bars=[
 (41,[57,60,64,67,69],[41,48,45,47],[(.18,72,.9),(1.67,69,.47),(2.35,67,1.12)]),
 (46,[57,60,62,65,69],[46,53,50,55],[(.30,69,.65),(1.5,72,.40),(2.10,74,1.42)]),
 (45,[55,60,64,67,71],[45,52,48,49],[(.05,71,1.05),(1.8,67,.43),(2.46,64,.92)]),
 (38,[54,60,63,69,72],[38,45,42,42],[(.13,69,.55),(1.08,66,.61),(2.18,63,1.1)]),
 (43,[53,58,62,65,69],[43,50,46,49],[(.03,65,1.35),(2.12,69,.45),(2.79,70,.56)]),
 (48,[52,58,62,69],[48,55,52,52],[(.10,72,.95),(1.46,69,.78),(2.95,67,.55)]),
 (41,[52,57,60,64,67],[41,48,45,47],[(.12,69,1.62),(2.65,64,.88)]),
 (40,[53,56,62,67],[40,47,44,44],[(.09,67,.8),(1.55,68,.65),(2.46,71,.53)]),
 (45,[55,60,64,67,71],[45,52,48,47],[(.05,72,1.17),(1.77,71,.50),(2.43,67,.97)]),
 (38,[53,57,60,64,69],[38,45,41,41],[(.24,65,1.39),(2.14,69,.76)]),
 (43,[53,58,62,65,69],[43,50,46,47],[(.17,74,.82),(1.54,72,.60),(2.51,69,.85)]),
 (48,[52,58,62,65,69],[48,55,51,52],[(.08,67,1.2),(1.89,65,.51),(2.6,64,.82)]),
 (39,[55,58,62,65,69],[39,46,43,45],[(.16,70,.72),(1.25,69,.63),(2.1,65,1.14)]),
 (46,[53,57,60,62,65],[46,53,50,50],[(.10,69,1.11),(2.05,72,.72)]),
 (43,[53,58,62,65,69],[43,50,46,47],[(.11,74,.70),(1.36,70,.51),(2.12,69,1.17)]),
 (48,[52,58,61,65,69],[48,55,49,40],[(.05,67,1.02),(1.8,65,.62),(2.48,61,.86)]),
]
# Duplicate the whole score so the final audio can be cut from the second pass
# with the tails from the preceding harmony naturally present.
for cycle in range(3):
    for i,(root,voicing,bass,melody) in enumerate(bars):
        base=(cycle*len(bars)+i)*4
        for off,dur,vel in [(0.04,1.40,41),(1.72,1.4,36)] if i%2==0 else [(.31,1.22,41),(2.05,1.30,38)]:
            for j,pitch in enumerate(voicing):
                note(0,pitch,base+off+j*.018,dur+j*.028,vel+rng.randrange(-3,4))
        for beat,pitch in enumerate(bass):
            note(1,pitch,base+beat+.023,.82 if beat!=3 else .7,46+rng.randrange(-4,5))
        for off,pitch,dur in melody:
            note(0,pitch,base+off,dur,56+rng.randrange(-4,5))
        # Sparse brush strokes and light hi-hat; no hard snare hits.
        for beat in (0,1,2,3):
            note(9,42,base+beat+.035,.10,18+rng.randrange(5))
        for beat in (1,3):
            note(9,38,base+beat+.03,.13,20+rng.randrange(5))
        note(9,36,base+.03,.14,22)
events.sort(key=lambda e:(e[0],0 if e[1][0]&0xf0==0x80 else 1))
track=b''; last=0
for tick,data in events:
    track+=vlq(tick-last)+data; last=tick
track+=vlq(4*TPQ)+b'\xff\x2f\x00'
Path('/tmp/everinward-jazz.mid').write_bytes(b'MThd'+struct.pack('>IHHH',6,0,1,TPQ)+b'MTrk'+struct.pack('>I',len(track))+track)
