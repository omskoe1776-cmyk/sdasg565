import json,struct,glob
for f in sorted(glob.glob('public/models/*.glb')):
    b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n])
    print(f.split('/')[-1],len(b)//1024,'K',[x.get('name') for x in j['nodes']],[ m['name']+(':'+m['alphaMode'] if 'alphaMode' in m else '') for m in j['materials']],len(j.get('images',[])))
