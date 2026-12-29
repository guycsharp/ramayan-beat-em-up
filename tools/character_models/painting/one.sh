# one.sh <name> <yaws> <span> clip@t ...: build, check and draw one character
PY=/c/pinokio/api/open-webui.git/app/env/Scripts/python.exe; T="$(cygpath -m $TMP)"; n=$1; y=$2; s=$3; shift 3
$PY build.py $n 2>&1 | grep -v alignment | tail -3; { $PY check.py $n & $PY painting/look.py $T/$n.png ../../assets/models/$n.glb $y $s 400 "$@" & wait; }
