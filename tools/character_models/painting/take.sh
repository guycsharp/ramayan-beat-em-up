# take.sh <hero> <painting> [weapon mask-prefix target]
S=/c/Users/manan/AppData/Local/Temp/claude/s/956441104340/scratchpad/cout; d=sources/$1; mkdir -p $d
l(){ ls -t $S/$1 | head -1; }
cp "$(l t_$1_0*.glb)" $d/body.glb; cp "$(l t_$1_high_*.glb)" $d/body_high.glb; cp "$(l t_$1_ao_*.png)" $d/body_ao.png; cp "$(l t_$1_crop_*.png)" $d/concept_crop.png; cp $S/../cin/m_$1.png $d/concept.png
[ -n "$2" ] && { cp $S/../cin/w_$2.png $d/$2.png; cp "$(l w_$2_mask_*.png)" $d/$2_mask.png; }; ls -la $d
