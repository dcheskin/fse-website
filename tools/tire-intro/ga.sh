#!/bin/bash
# ga.sh <name> <w> <h> <samples> <frames> [--phone 1 ...]   renders on the MacBook into ~/fse-tire/<name>, copies the EXRs to the scratch folder
set -e -o pipefail
S=$HOME/fse-render; T=/home/ubuntu/.t3/projects/fse-website/tools
n=$1; w=$2; h=$3; sp=$4; f=$5; shift 5
ssh macbook "mkdir -p ~/fse-tire/$n"; rsync -q $T/tire-intro/*.py $T/rotor-intro/rotor_scene.py macbook:fse-tire/; rsync -rq $T/tire-intro/maps/ macbook:fse-tire/maps/
ssh macbook "cd ~/fse-tire && caffeinate -i /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P wheel_scene.py -- --scene anim.py --w $w --h $h --samples $sp --frames $f --out ~/fse-tire/$n $* > ~/fse-tire/$n.log 2>&1" || true
ssh macbook "grep -E 'Error|Traceback|line |DONE' ~/fse-tire/$n.log | grep -v Deprec | tail -8; grep FRAME_SEC ~/fse-tire/$n.log | awk '{s+=\$4;c++} END{print c,s/c}'"
mkdir -p $S/$n; rsync -q macbook:"fse-tire/$n/[fb]*.exr" $S/$n/
