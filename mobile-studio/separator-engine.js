// MDX-Net local inference, no source-audio upload.
// web-audio-separation 0.3.0 MIT; primary vocal model; library outputs secondary then primary.
export async function splitAudio(input,progress){
 const {createSeparator}=await import('https://esm.sh/web-audio-separation@0.3.0?deps=onnxruntime-web@1.29.0');
 const separator=createSeparator('UVR-MDX-NET-Voc_FT',{common:{logLevel:'warn',onProgress:progress},mdx:{segmentSize:256,overlap:0.25,batchSize:1,executionProviders:['webgpu','wasm']}});
 await separator.loadModel();
 return separator.separate(input);
}
