# take45.sh <work name> <game name> [weapon file=target ...]: copies a finished body and weapon pictures into sources/
S=/c/Users/manan/AppData/Local/Temp/claude/s/956441104340/scratchpad; d=sources/$2; mkdir -p $d
l(){ ls -t $S/cout/$1 | head -1; }
cp "$(l t_$1_0*.glb)" $d/body.glb; cp "$(l t_$1_high_*.glb)" $d/body_high.glb; cp "$(l t_$1_ao_*.png)" $d/body_ao.png; cp "$(l t_$1_crop_*.png)" $d/concept_crop.png; cp $S/cin/m_$1.png $d/concept.png
n=$2; shift 2; for p in "$@"; do cp $S/cin/${p%%=*}.png $d/${p##*=}.png; cp "$(l ${p%%=*}_mask_*.png)" $d/${p##*=}_mask.png; done
