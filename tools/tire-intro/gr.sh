#!/bin/bash
cd $(dirname $0); uv run -q --with numpy --with opencv-python-headless --with openexr python grade_anim.py "$@"
