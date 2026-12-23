#!/bin/bash
# tools/grid.sh cols width out in...  — лист контактов для быстрой проверки
C=$1; W=$2; O=$3; shift 3; python3 - "$C" "$W" "$O" "$@" <<'P'
import sys
from PIL import Image
c,w,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; im=[Image.open(f).convert('RGB') for f in sys.argv[4:]]; im=[i.resize((w,round(i.height*w/i.width)),Image.LANCZOS) for i in im]; h=max(i.height for i in im)
s=Image.new('RGB',(c*w,-(-len(im)//c)*h))
for k,i in enumerate(im): s.paste(i,((k%c)*w,k//c*h))
s.save(o,quality=85)
P
