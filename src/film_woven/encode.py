"""Apply the same color pipeline, time base and sound mix to the woven edition."""
from pathlib import Path
import os,sys,argparse,importlib.util
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('base_encoder',ROOT/'src_print_functional/film/encode.py')
encoder=importlib.util.module_from_spec(spec)
spec.loader.exec_module(encoder)
tool=encoder.binary()
os.environ.setdefault('FFMPEG',tool)
WORK=encoder.WORK=ROOT/'.qa'/'woven_film'
EXPORT=encoder.EXPORT=WORK/'export'
OUT=encoder.OUT=ROOT/'织物兜片版-演示视频'
FORMATS=encoder.FORMATS={
    key:(*row[:4],row[4].replace('小轮版-垫片接球','织物兜片版'))
    for key,row in encoder.FORMATS.items()
}
FPS=encoder.FPS
binary=encoder.binary
check_frame=encoder.check_frame
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('edit',choices=FORMATS)
    parser.add_argument('--preview',type=int)
    args=parser.parse_args()
    encoder.encode(args.edit,args.preview)
