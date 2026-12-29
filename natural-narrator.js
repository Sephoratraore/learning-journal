// In-browser neural narrator. Kokoro model and voices are Apache 2.0 licensed.
// The exact package version is pinned. Only public model assets are fetched.
let enginePromise=null,queue=Promise.resolve();
let loaded=false;
function engine(id){if(!enginePromise){enginePromise=(async()=>{const {KokoroTTS}=await import('https://cdn.jsdelivr.net/npm/kokoro-js@1.2.1/dist/kokoro.web.js');
 const model=await KokoroTTS.from_pretrained('onnx-community/Kokoro-82M-v1.0-ONNX',{dtype:'q8',device:'wasm',progress_callback:p=>{if(p.status==='progress'&&Number.isFinite(p.progress))postMessage({type:'progress',id,message:'Preparing natural narrator · '+Math.round(p.progress)+'% of current file…'});}});
 loaded=true;postMessage({type:'ready'});return model})().catch(e=>{enginePromise=null;throw e});}return enginePromise}
self.onmessage=e=>{const m=e.data;queue=queue.catch(()=>{}).then(async()=>{try{if(!loaded)postMessage({type:'progress',id:m.id,message:'Loading the natural narrator… Wi-Fi recommended.'});
 const tts=await engine(m.id);const out=await tts.generate(String(m.text),{voice:'af_heart',speed:0.9});const samples=new Float32Array(out.audio);if(!samples.length)throw Error('Empty audio');postMessage({type:'audio',id:m.id,index:m.index,samples:samples.buffer,rate:out.sampling_rate},[samples.buffer]);
 }catch(e){postMessage({type:'error',id:m.id,message:'Voice generation unavailable.'})}})};
