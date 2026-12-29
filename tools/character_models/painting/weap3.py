"""Weapon paintings for the other bosses and the enemies of levels 6 to 20."""
from comfy import *
exec(open("paint_cast.py",encoding="utf8").read().split("C={")[0].replace("from comfy import *",""))
M="One single %s, perfectly vertical, head at the top, flat side view. %s"; S="One single %s, perfectly vertical, point up, flat side view. %s"
W={
"w_dmace":M%("heavy iron war mace of a smoke demon","Big round dark gunmetal head with short blunt studs and thin glowing orange cracks, straight thick dark iron shaft, orange cloth wrapped grip, iron pommel at the bottom."),
"w_vclub":M%("heavy bronze war club","Thick bronze club head widening to the top, set with big shining blue white diamonds, straight thick bronze shaft, dark blue cloth wrapped grip, round bronze pommel at the bottom."),
"w_pclub":M%("long heavy ancient Indian musala pestle war club of an old general","Long thick dark wood and iron pillar shaped club with crimson and gold bands, polished bronze cap at the top, crimson cloth wrapped grip, bronze pommel at the bottom."),
"w_amace":M%("divine golden war mace","Large round fluted polished gold head with emerald gems and a short pointed finial, straight thick gold shaft, emerald green cloth wrapped grip, gold pommel at the bottom."),
"w_mkmace":M%("sea warrior's war mace","Large round silver head like a spiral sea shell with teal gems, straight thick silver shaft, ocean blue cloth wrapped grip, silver pommel at the bottom."),
"w_gmace":M%("bronze guard's war mace","Round fluted bronze head with a purple band and a short finial, straight thick bronze shaft, purple cloth wrapped grip, bronze pommel at the bottom."),
"w_shmace":M%("simple heavy iron and gold flanged war mace","Thick iron flanged head with gold rims, straight thick iron shaft, dark green cloth wrapped grip, gold pommel at the bottom."),
"w_asword":S%("curved ancient Indian sword of a serpent king","Broad dark green steel blade curved like a snake with a bright edge, gold cobra guard with a yellow gem, black wrapped grip, gold pommel."),
"w_aksword":S%("elegant light straight ancient Indian sword of a young prince","Shining pale steel blade with turquoise inlay and bevelled bright edges, gold guard with a peacock blue gem, coral red wrapped grip, gold pommel."),
"w_lsword":S%("simple broad curved ancient Indian soldier's sword","Broad plain steel blade slightly curved, bright bevelled edge, bronze guard, brick red wrapped grip, bronze pommel."),
"w_mtrident":S%("coral and silver sea trident","Three smooth silver prongs, coral red ornaments at the fork, long straight slim teal shaft with silver rings, small silver cap at the bottom."),
"w_staff":M%("dark sorcerer's staff","A glowing magenta crystal held by a gold claw at the top, long straight slim dark wood shaft with gold rings and small bone beads, gold cap at the bottom."),
"w_shield":"One single large round ancient Indian war shield, seen exactly from the front, perfectly circular: thick dark iron with a broad gold rim, a big golden sun boss in the middle, four smaller gold studs, green enamel rays.",
}
if __name__=="__main__":
    for n,p in W.items():
        w,h=(1024,1024) if n=="w_shield" else (512,1152)
        submit(image(p+ST+" Isolated object, centred, whole object visible with margin.",[1,2],n,w,h))
