#!/bin/bash
# go.sh <shots> <res> <samples> <local out dir>   renders on the MacBook, pulls the EXRs back
set -e -o pipefail
T=/home/ubuntu/.t3/projects/fse-website/tools
ssh macbook 'mkdir -p ~/fse-s/out'
rsync -q $T/s-loader/scene.py $T/rotor-intro/rotor_scene.py macbook:fse-s/
ssh macbook "cd ~/fse-s && caffeinate -i /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scene.py -- --shots $1 --res $2 --samples $3 --out ~/fse-s/out 2>&1 | grep -E 'SECONDS|Error|rror:|Traceback|line |boolean|DONE|WARN|GPU' | grep -v Deprec"
mkdir -p "$4"
for s in ${1//,/ }; do rsync -q macbook:fse-s/out/s$s.exr "$4"/; done
