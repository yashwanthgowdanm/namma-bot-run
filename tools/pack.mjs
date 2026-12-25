// Compress the Blender exports for the web: reorder + EXT_meshopt_compression, 8-bit normals and colours.
import {NodeIO} from '@gltf-transform/core'; import {ALL_EXTENSIONS,EXTMeshoptCompression} from '@gltf-transform/extensions';
import {prune,resample,reorder,quantize,weld} from '@gltf-transform/functions'; import {MeshoptEncoder,MeshoptDecoder} from 'meshoptimizer'; import fs from 'fs';
await MeshoptEncoder.ready; await MeshoptDecoder.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder':MeshoptEncoder,'meshopt.decoder':MeshoptDecoder});
const only=process.argv.slice(2);
for(const f of fs.readdirSync('build').filter(f=>f.endsWith('.glb')&&(!only.length||only.includes(f.slice(0,-4))))){
 const d=await io.read('build/'+f); const an=d.getRoot().listAnimations().length;
 for(const m of d.getRoot().listMaterials())m.setBaseColorFactor([1,1,1,1]);
 await d.transform(...(an?[resample({tolerance:2e-4})]:[]),weld(),prune({keepAttributes:true,keepLeaves:true}),reorder({encoder:MeshoptEncoder,target:'size'}),quantize({pattern:/^(NORMAL|COLOR|WEIGHTS)(_\d+)?$/,quantizeNormal:8,quantizeColor:8,quantizeWeight:8}));
 d.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({method:EXTMeshoptCompression.EncoderMethod.QUANTIZE});
 await io.write('docs/assets/'+f,d); console.log(f,(fs.statSync('build/'+f).size/1e6).toFixed(2),'->',(fs.statSync('docs/assets/'+f).size/1e6).toFixed(2),'MB');
}
