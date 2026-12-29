from comfy import *
from PIL import Image
import glob
exec(open("paint_cast.py",encoding="utf8").read().split("C={")[0].replace("from comfy import *",""))
R="a rakshasa demon of ancient Indian myth"
C={
"elite":T+"One of the fourteen chosen guards of Khara, "+R+": tall proud heavily armoured soldier, dark wine red skin, square stern face, short tusks, narrow pale golden eyes, straight black brows, thick black moustache, two horns curving backwards along the head. Black iron scale armour vest with brass rims, round black iron shoulder plates with one brass boss each, open black iron helmet band with a short stiff red horsehair crest, wide brass belt, charcoal black dhoti with a dark red border and dark red front sash, brass and iron bracers and shin guards, bare clawed feet. Simple bold readable shapes.",
"spearman":T+"A spearman, "+R+": lean long limbed quick warrior, dusky violet skin, long narrow face with high cheekbones, two thin fangs, sharp pale green eyes, thin black brows, large pointed ears with bone rings, one single horn curving up from the middle of the forehead, long black hair in several thin braids tied back. Bare chest with a crossed pair of leather straps and a small round bronze chest disc, light quilted ochre yellow dhoti with a violet border and ochre front sash, narrow leather belt, leather forearm wraps, leather wrapped shins, bare clawed feet. Simple bold readable shapes.",
"drummer":T+"A war drummer, "+R+": short round jolly fat demon, rosy magenta pink skin, very big round bare belly, puffed cheeks, wide open shouting mouth with two small lower tusks, round bright orange eyes, bushy black brows, small curled ram horns, bald head with one thick black topknot tied with yellow cloth, big ears with large brass hoop rings. Necklace of big wooden beads, wide yellow cloth belt with tassels, deep plum short dhoti with yellow border, brass bangles on the wrists, brass bells around the ankles, bare clawed feet. Simple bold readable shapes.",
"dushana":T+"Dushana, the mighty general of the demon army and brother of Khara in the ancient Indian epic, "+R+": massive thick necked heavy warrior, cold slate blue skin, broad brutal scarred face, broken nose, heavy jaw with two big upward tusks, small icy white glowing eyes, bald head with heavy brow and a row of three short thick horns over the forehead, grey-black forked beard. One huge layered steel shoulder guard on each side with gold rims, broad steel and gold collar, bare muscular chest and belly, wide steel belt with a square gold buckle, midnight blue dhoti with gold border and front sash, thick steel gauntlets, steel shin guards, bare clawed feet. Simple bold readable shapes.",
"khara":T+"Khara, the fierce demon king of Janasthana in the ancient Indian epic, "+R+": tall powerful proud king, dark ember red-brown skin, savage regal face with long jaw, long pointed ears standing up like a donkey, blazing yellow eyes, sharp black brows, four fangs, thick black mane of hair falling behind the shoulders, short pointed black beard. Tall gold crown with dark rubies between two long straight horns, large gold and black shoulder plates, heavy gold necklace over the bare chest, wide gold belt with a round ruby buckle, black dhoti with a broad gold border and a blood red front sash, gold bracers, gold shin guards, bare clawed feet. Simple bold readable shapes.",
"trishiras":T+"Trishiras, the three headed demon warrior of the ancient Indian epic, "+R+": ONE body with THREE complete heads side by side on three thick necks, the middle head largest and facing front, the left head and the right head turned slightly outwards, all three heads with purple skin, golden eyes, tusks, black brows, black moustache and each head wearing its own small pointed gold crown with an emerald. Strong muscular purple body, two arms only, broad gold collar plate, bare chest, gold upper arm rings, wide gold belt with a round emerald buckle, dark green dhoti with gold border and front sash, gold bracers, gold shin guards, bare clawed feet. Simple bold readable shapes.",
}
if __name__=="__main__":
    ready(); js=[]
    for n,p in C.items():
        g=image(p+ST,[1,2,3],n,1088,1024); g["im"]=N("LoadImage",image="ram_t.png"); g["en"]=N("VAEEncode",pixels=["im",0],vae=["v",0])
        for k in (1,2,3): g[f"k{k}"]["inputs"].update(latent_image=["en",0],denoise=.93,steps=14)
        js.append((n,submit(g)))
    for n,j in js: r=wait(j,500); print(n,r and r["status"]["status_str"],flush=True)
    S=Image.new("RGB",(3*544*2,3*512))
    for i,n in enumerate(C):
        for k in (1,2,3): S.paste(Image.open(sorted(glob.glob(f"cout/{n}_{k}_*.png"))[-1]).convert("RGB").resize((544,512)),((i%2)*1632+(k-1)*544,(i//2)*512))
    S.save("c45.png")
