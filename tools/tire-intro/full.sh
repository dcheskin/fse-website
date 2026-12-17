#!/bin/zsh
# runs on the MacBook, detached; safe to start again (skips finished frames)
cd ~/fse-tire; B=/Applications/Blender.app/Contents/MacOS/Blender
for try in 1 2 3; do
 for v in "full_d 1920 1080 0" "full_p 810 1440 1"; do a=(${=v}); mkdir -p $a[1]
  caffeinate -is $B -b --factory-startup -P run/wheel_scene.py -- --scene anim.py --w $a[2] --h $a[3] --phone $a[4] --samples 110 --frames 0-233 --resume 1 --maps ~/fse-tire/maps --out ~/fse-tire/$a[1] >> $a[1].log 2>&1
 done
done
touch full.done
