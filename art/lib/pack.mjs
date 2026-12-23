// Сжатие GLB: dedup + weld + webp + meshopt (нормали 12 бит, чтобы на лаке не было ступенек).
import { execSync } from 'node:child_process';
import { createRequire } from 'node:module';
import path from 'node:path';
const root = path.join(path.dirname(path.dirname(process.execPath)), 'lib/node_modules/@gltf-transform/cli/');
const req = createRequire(root);
const imp = (n) => import(req.resolve(n));
const { NodeIO } = await imp('@gltf-transform/core');
const { ALL_EXTENSIONS, EXTMeshoptCompression } = await imp('@gltf-transform/extensions');
const F = await imp('@gltf-transform/functions');
const { MeshoptEncoder, MeshoptDecoder } = await imp('meshoptimizer');
const sharp = (await imp('sharp')).default;
await MeshoptEncoder.ready; await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
const [, , src, dst, tex = '1024', q = '82'] = process.argv;
const doc = await io.read(src);
if (tex === 'unpack') { // для обратного импорта в Blender
  for (const e of doc.getRoot().listExtensionsUsed()) if (e.extensionName === 'EXT_meshopt_compression') e.dispose();
  await doc.transform(F.dequantize());
  await io.write(dst, doc); process.exit(0);
}
await doc.transform(
  F.dedup(), F.prune({ keepAttributes: false, keepLeaves: true }), F.weld(),
  F.textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [+tex, +tex], quality: +q, effort: 90 }),
  F.reorder({ encoder: MeshoptEncoder, target: 'size' }),
  F.quantize({ quantizePosition: 14, quantizeNormal: 12, quantizeTexcoord: 12, quantizeColor: 8 }),
);
doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
await io.write(dst, doc);
