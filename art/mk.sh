#!/bin/bash
# art/mk.sh модель [виды] [размер] — собрать и отрендерить проверочный лист
export PATH=/home/murmur/tools/node-v22.24.0-linux-x64/bin:/home/murmur/tools/bin:$PATH
cd "$(dirname "$0")/.."
flt='Error|Trace|line |EXPORT|RENDERED|assert|DBG'
[ -n "$NOBUILD" ] || blender -b -P art/${SCRIPT:-$1}.py -- $FAST 2>&1 | grep -E "$flt"
[ -n "$NORENDER" ] || blender -b -P art/lib/render.py -- ${SUNDRIFT_WORK:-.cache/art}/$1.jpg ${3:-900x560} ${2:-f34,r34,side,front} $1 2>&1 | grep -E "$flt"
