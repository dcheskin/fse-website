#!/bin/bash
# anim.sh <first> <last> <res> <samples> <local out dir>   renders the clip frames on the MacBook (restartable), pulls them back
set -e -o pipefail
T=/home/ubuntu/.t3/projects/fse-website/tools
ssh macbook 'mkdir -p ~/fse-s/anim'
rsync -q $T/s-loader/scene.py $T/rotor-intro/rotor_scene.py macbook:fse-s/
ssh macbook "cd ~/fse-s && caffeinate -i /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scene.py -- --anim $1 $2 --res $3 --samples $4 --out ~/fse-s/anim 2>&1 | grep -E 'FRAME_SECONDS|Error|rror:|Traceback|line |DONE|WARN' | grep -v Deprec"
mkdir -p "$5"; rsync -q macbook:'fse-s/anim/a*.exr' macbook:fse-s/anim/tracks.json "$5"/
