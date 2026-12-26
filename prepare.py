"""Project the original Jinling scenic plates, derive depth and assemble the title negative."""
from pathlib import Path
import os
here=Path(__file__).resolve().parent
stock=Path(os.getenv('JINLING_STOCK',here/'input'))
assets=Path(os.getenv('JINLING_ASSETS',here/'assets'))
work=Path(os.getenv('JINLING_BUILD',here/'work'))
out=Path(os.getenv('JINLING_OUT',here/'release'))
sheets=[stock/name for name in ('10-street.png','09-roofs.png','10-qinhuai.png','pagoda.png','panorama.png')]
import numpy as np
from PIL import Image,ImageFont,ImageDraw
def prepare():
    import cv2 as cv,onnxruntime as rt
    assets.mkdir(exist_ok=True,parents=True)
    options=rt.SessionOptions()
    options.intra_op_num_threads=4
    s=rt.InferenceSession(str(stock/'depth.onnx'),sess_options=options,providers=['CPUExecutionProvider'])
    for i,path in enumerate(sheets):
        im=Image.open(path).convert('RGB')
        width,height=im.size
        if width>height*2:im=im.crop(((width-2*height)//2,0,(width-2*height)//2+2*height,height))
        else:im=im.resize((width,width//2),Image.Resampling.LANCZOS)
        im.save(assets/f'plate{i}.jpg',quality=97,subsampling=0)
        a=np.asarray(im.resize((840,420),Image.Resampling.LANCZOS))/255.
        t=((a-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)
        d=s.run(None,{s.get_inputs()[0].name:np.ascontiguousarray(t[None],np.float32)})[0].squeeze()
        a,b=np.percentile(d,[.6,99.7])
        d=np.clip((d-a)/(b-a),0,1)
        # Soft low frequency term prevents disocclusion on branches and balustrades
        d=.7*cv.GaussianBlur(d,(0,0),10)+.30*cv.GaussianBlur(d,(0,0),3.2)
        Image.fromarray(np.uint8(255*d)).save(assets/f'depth{i}.png')
        print(i,im.size,flush=True)
    titles()
def titles():
    font=Path(os.getenv('JINLING_BRUSH',stock/'brush.ttf'))
    latin=Path(os.getenv('JINLING_SERIF',stock/'georgia.ttf'))
    title=Image.new('RGBA',(3840,1920))
    pen=ImageDraw.Draw(title)
    cream='#f8edcf';gilt='#ddb574'
    for i,ch in enumerate('雪落金陵'):
        f=ImageFont.truetype(str(font),[320,282,321,312][i])
        pen.text((422+i*284,790+[20,-9,23,0][i]),ch,font=f,fill=cream,anchor='mm')
    pen.rounded_rectangle((1448,820,1511,935),6,fill='#ab3822')
    seal=ImageFont.truetype(str(font),53)
    for y,word in [(850,'秦'),(901,'淮')]:
        pen.text((1479,y),word,font=seal,fill=cream,anchor='mm')
    title.crop((206,564,1598,1000)).save(assets/'mark.png')
    pen.text((860,1102),'Snowfall in Jinling',fill=cream,anchor='mm',font=ImageFont.truetype(str(latin),116))
    pen.line((756,1230,961,1230),gilt,width=3)
    pen.text((860,1334),'N A N J I N G     /     C H I N A',fill=gilt,anchor='mm',font=ImageFont.truetype(str(latin),37))
    title.save(assets/'title.png')
if __name__=='__main__':
    if assets.resolve()==(here/'assets').resolve():
        raise SystemExit("Set JINLING_ASSETS to a separate directory before regenerating textures.")
    prepare()
