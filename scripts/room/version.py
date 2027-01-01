# gives the finished pictures a folder named after their contents, so browsers may keep them for good: run after compose.py
import os,glob,hashlib,shutil,json
os.chdir(os.path.dirname(os.path.abspath(__file__))); PUB='../../public/room/'
new=sorted(f for e in ('webp','avif','bin') for f in glob.glob(PUB+'*.'+e)); assert new,'nothing new: run compose.py first'
h=hashlib.sha256()
for f in new: h.update(os.path.basename(f).encode()); h.update(open(f,'rb').read())
v=h.hexdigest()[:8]
for d in glob.glob(PUB+'*/'): shutil.rmtree(d)
os.mkdir(PUB+v)
for f in new: shutil.move(f,PUB+v)
json.dump({'files':'/room/'+v},open('../../src/room/version.json','w')); print(v,len(new),'files')
