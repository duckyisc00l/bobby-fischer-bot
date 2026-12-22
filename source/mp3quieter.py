# turns an MP3 down in steps of 1.5 dB without encoding it again (nothing is lost): python3 mp3quieter.py IN OUT STEPS
import sys
d=bytearray(open(sys.argv[1],'rb').read());k=int(sys.argv[3]);i=0;n=0
if d[:3]==b'ID3':i=10+((d[6]&127)<<21|(d[7]&127)<<14|(d[8]&127)<<7|d[9]&127)
BR=[0,32,40,48,56,64,80,96,112,128,160,192,224,256,320];SR=[44100,48000,32000]
def change(at):
    global d
    B=at//8;s=at%8;v=(d[B]<<8|d[B+1]);g=v>>(8-s)&255;g2=max(0,g-k) if g else 0;v=v&~(255<<(8-s))|g2<<(8-s);d[B]=v>>8;d[B+1]=v&255
while i+4<len(d):
    if d[i]!=255 or d[i+1]&0xFE!=0xFA:i+=1;continue   # MPEG-1 layer III frames only
    br=BR[d[i+2]>>4] if d[i+2]>>4<15 else 0;sr=d[i+2]>>2&3
    if not br or sr==3:i+=1;continue
    size=144000*br//SR[sr]+(d[i+2]>>1&1);ch=1 if d[i+3]>>6==3 else 2;side=(i+4+(0 if d[i+1]&1 else 2))*8;assert d[i+1]&1,'frames with a checksum are not supported'
    head=9+(5 if ch==1 else 3)+4*ch
    for gr in range(2):
        for c in range(ch):change(side+head+59*(gr*ch+c)+21)
    n+=1;i+=size
open(sys.argv[2],'wb').write(d);print('frames',n)
