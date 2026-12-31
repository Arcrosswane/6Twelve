from panda3d.core import PNMImage,Filename
from pathlib import Path
files=sorted(Path('qa_out/characters/clips').glob('*.png'))
out=PNMImage(960,((len(files)+2)//3)*180);out.fill(.1)
for i,p in enumerate(files):
 im=PNMImage(); im.read(Filename.fromOsSpecific(str(p)))
 small=PNMImage(320,180);small.quickFilterFrom(im)
 out.copySubImage(small,(i%3)*320,(i//3)*180)
out.write(Filename('qa_out/characters/clip_contact.png'))
