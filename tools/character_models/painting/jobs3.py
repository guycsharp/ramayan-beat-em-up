"""Bodies of the other bosses and the enemies, after the first eight. Tails are painted out; they become separate moving parts."""
from comfy import *
from to3d import model
import shutil,cv2,numpy as np
o=lambda n:f"cout/d_{n}_00001_.png"
B=dict(dhumraksha=("dhumraksha_2",12300),vajra=("vajradamshtra_1",12300),prahasta=("prahasta_2",12300),atikaya=("atikaya_1",12300),makara=("makaradhwaja_1",12000),ahira=("ahiravana_2",12300),mahodara=("mahodara_2",12600),akshaya=("akshayakumara_1",12000),
 soldier=("soldier_2",5100),shield=("shield_1",4500),sorcerer=("sorcerer_1",5100),cave=("cave_1",5500),vscout=("vscout_1",4900),vguard=("vguard_1",4600),
 suvanna=("suvannamaccha3_4",12600),merfolk=("merfolk_2",5000),deer=("maricha_deer_2",5700),beast=("beast_1",5700),buffalo=("buffalo_1",5700),elephant=("elephant_2",5800),bat=("bat_1",5700))
TAIL=dict(makara=[(695,893),(695,780),(735,620),(910,620),(910,893)],vscout=[(676,745),(692,806),(850,806),(850,570),(722,570),(722,640),(690,737)],vguard=[(684,762),(692,808),(850,808),(850,570),(722,570),(722,700),(700,754)])
for n,(f,k) in B.items():
    shutil.copy(o(f),f"cin/m_{n}.png")
    if n in TAIL:
        a=cv2.imread(f"cin/m_{n}.png"); bg=np.median(a[560:900,960:1040].reshape(-1,3),0); cv2.fillPoly(a,[np.array(TAIL[n])],bg.tolist()); cv2.imwrite(f"cin/m_{n}.png",a)
if __name__=="__main__":
    for n,(f,k) in B.items(): submit(model(f"m_{n}.png","t_"+n,faces=k))
