// Décode EXT_meshopt_compression et la quantification des GLB Tripo, ramène les textures à 1024 px,
// écrit des GLB standards que l'importeur glTF de Blender lit sans extension.
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dequantize, textureCompress, prune, dedup } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer';
import sharp from 'sharp';
import fs from 'fs'; import path from 'path';
await MeshoptDecoder.ready; await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const [src, dst] = process.argv.slice(2); fs.mkdirSync(dst, { recursive: true });
for (const f of fs.readdirSync(src).filter(f => f.endsWith('.glb')).sort()) {
  const doc = await io.read(path.join(src, f));
  await doc.transform(dequantize(), textureCompress({ encoder: sharp, resize: [1024, 1024] }), dedup(), prune());
  for (const e of doc.getRoot().listExtensionsUsed()) if (['EXT_meshopt_compression', 'KHR_mesh_quantization'].includes(e.extensionName)) e.dispose();
  await io.write(path.join(dst, f), doc);
  let tri = 0; for (const m of doc.getRoot().listMeshes()) for (const p of m.listPrimitives()) tri += (p.getIndices() ? p.getIndices().getCount() : p.getAttribute('POSITION').getCount()) / 3;
  console.log(f, Math.round(tri), 'triangles', (fs.statSync(path.join(dst, f)).size / 1e6).toFixed(2), 'Mo', doc.getRoot().listExtensionsUsed().map(e => e.extensionName).join(','));
}
