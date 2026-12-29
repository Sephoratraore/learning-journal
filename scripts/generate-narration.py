import json, os, sys, pathlib, subprocess, re, tempfile
import numpy as np
import soundfile as sf
import onnxruntime as ort
from kokoro_onnx import Kokoro
root=pathlib.Path(__file__).resolve().parent.parent
data=json.loads((root/'scripts/narration-text.json').read_text())
shard=int(sys.argv[1])
options=ort.SessionOptions()
options.intra_op_num_threads=2
options.inter_op_num_threads=1
model=ort.InferenceSession(os.environ['MODEL'],sess_options=options,providers=['CPUExecutionProvider'])
voice=Kokoro.from_session(model,os.environ['VOICES'])
dir=root/'audio/natural'
dir.mkdir(parents=True,exist_ok=True)
for key,text in data[shard].items():
    dst=dir/(key+'.mp3')
    if dst.exists() and dst.stat().st_size>512: continue
    # Speech is rendered only from the public study text in this repository.
    text=re.sub(r'\s+',' ',text).strip()
    chunks=[]
    while text:
        if len(text)<=310:
            chunks.append(text);break
        split=max(text.rfind('. ',0,310),text.rfind('? ',0,310),text.rfind('! ',0,310))
        if split<90: split=text.rfind(' ',0,310)
        else: split+=1
        if split<1: split=310
        chunks.append(text[:split].strip());text=text[split:].strip()
    parts=[]
    for chunk in chunks:
        y,sr=voice.create(chunk,voice='af_heart',speed=0.9,lang='en-us')
        if len(y)==0: raise RuntimeError('Empty waveform '+key)
        parts.extend([y,np.zeros(int(sr*.13),dtype=np.float32)])
    with tempfile.TemporaryDirectory() as tmp:
        wav=pathlib.Path(tmp)/'speech.wav'
        sf.write(wav,np.concatenate(parts),sr)
        subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(wav),'-af','loudnorm=I=-19:TP=-2:LRA=7','-ac','1','-c:a','libmp3lame','-b:a','40k',str(dst)],check=True)
    print(key, dst.stat().st_size, flush=True)
