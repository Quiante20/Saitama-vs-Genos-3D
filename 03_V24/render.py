"""Render a shot, a range, or isolated frames from the V24 scene. No source video needed."""
from pathlib import Path
import argparse,csv,os,sys,shutil,subprocess
from scene import ROOT,verify

SHOTS=list(csv.DictReader((ROOT/'shots.csv').read_text('utf-8-sig').splitlines()))
OUT=ROOT/'out'

def branch(f):
    if 106<=f<196:return 'dust23'
    if 196<=f<263:return 'render21'
    return 'render24'

def render(part,frames,width,samples,clip,folder):
    import numpy as np,importlib
    sys.path[:0]=[str(ROOT/'project'/v/'src') for v in ('V24','V23','V22','V21','V20')]
    mod=importlib.import_module(part)
    mod.out23=mod.out21=folder
    if clip:
        os.environ['VIDEO']=part+'.mp4'
    mod.main(width,width*9//16,np.array(frames,dtype=float)/30.,ss=samples,video=clip)

def parse():
    p=argparse.ArgumentParser(description=__doc__)
    group=p.add_mutually_exclusive_group(required=True)
    group.add_argument('--frames',nargs='+',type=int,metavar='F')
    group.add_argument('--shot',type=int,choices=range(1,108),metavar='1..107')
    group.add_argument('--range',nargs=2,type=int,metavar=('START','END'))
    group.add_argument('--list',action='store_true')
    p.add_argument('--width',default=960,type=int)
    p.add_argument('--samples',default=4,type=int,choices=[1,2,3,4,6])
    p.add_argument('--name',default='preview')
    a=p.parse_args()
    if a.list:
        for x in SHOTS:print(x['shot'],x['name'],x['start30'],x['end30_exclusive'])
        sys.exit()
    if a.width<320 or a.width%32:p.error('width must be >=320 and divisible by 32')
    if not a.name or not a.name.replace('-','').replace('_','').isalnum():p.error('use letters, digits, - or _ for name')
    if a.shot:
        x=SHOTS[a.shot-1];a.range=[int(x['start30']),int(x['end30_exclusive'])]
    if a.range:
        lo,hi=a.range
        if not 0<=lo<hi<=5976:p.error('expected 0 <= START < END <= 5976')
        if not shutil.which('ffmpeg'):p.error('FFmpeg is required for MP4 output')
    elif any(f<0 or f>=5976 for f in a.frames):p.error('frame numbers must be in [0,5976)')
    return a

def main():
    args=parse()
    verify(False)
    for name in ['TRIAL14','CAPE13','CLOTH_FIX','EFFECTS','UNIT16','FORCED','STILLDIR','FLAT15']:
        os.environ.pop(name,None)
    os.environ.update(PASS='18',MOVIE_SAMPLES=str(args.samples))
    folder=OUT/args.name
    if folder.exists():raise SystemExit('Output exists. Choose another --name.')
    folder.mkdir(parents=True)
    times=sorted(set(args.frames)) if args.frames else [i/2 for i in range(2*args.range[0],2*args.range[1])]
    parts={}
    from itertools import groupby
    for i,(part,chunk) in enumerate(groupby(times,key=branch)):
        segment=folder/f'part-{i}'
        segment.mkdir()
        render(part,list(chunk),args.width,args.samples,not args.frames,segment)
        if args.frames:
            for f in segment.glob('v*.png'):f.rename(folder/f.name)
        else:parts[i]=f"file 'part-{i}/{part}.mp4'"
    if parts:
        (folder/'cuts.txt').write_text(chr(10).join(parts.values()),'utf8')
        subprocess.run(['ffmpeg','-nostdin','-v','error','-n','-f','concat','-safe','1','-i','cuts.txt','-map','0:v','-c','copy','-movflags','+faststart','render.mp4'],cwd=folder,check=True)
    print('Output:',folder)
if __name__=='__main__':main()
