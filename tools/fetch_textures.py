#!/usr/bin/env python3
"""Скачивает CC0-текстуры Poly Haven и пакует: *_c.webp = albedo, *_n.webp = (nx, ny, height)."""
import urllib.request, io, os, json
from PIL import Image
OUT = os.path.join(os.path.dirname(__file__), '..', 'public', 'tex')
A = {'cliff':'marble_cliff_05','strata':'marble_cliff_03','dirt':'rocky_trail','grass':'withered_grass',
     'asphalt':'asphalt_04','asphalt2':'asphalt_02','stone':'coral_stone_wall','gravel':'gravel_floor_02'}
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent':'sundrift-build'})).read()
for k, a in A.items():
    f = json.loads(get(f'https://api.polyhaven.com/files/{a}'))
    pick = lambda *n: next(f[x]['1k']['jpg']['url'] for x in n if x in f)
    c = Image.open(io.BytesIO(get(pick('Diffuse','diffuse')))).convert('RGB')
    n = Image.open(io.BytesIO(get(pick('nor_gl')))).convert('RGB').split()
    d = Image.open(io.BytesIO(get(pick('Displacement','displacement')))).convert('L').resize(c.size)
    lo, hi = d.getextrema()
    d = d.point(lambda v: int((v-lo)*255/max(1,hi-lo)))
    c.save(f'{OUT}/{k}_c.webp', quality=80, method=6)
    Image.merge('RGB', (n[0], n[1], d)).save(f'{OUT}/{k}_n.webp', quality=84, method=6)
    print(k, os.path.getsize(f'{OUT}/{k}_c.webp')//1024, os.path.getsize(f'{OUT}/{k}_n.webp')//1024, [sum(x)/len(x) for x in [list(b.resize((32,32)).getdata()) for b in c.split()]])
