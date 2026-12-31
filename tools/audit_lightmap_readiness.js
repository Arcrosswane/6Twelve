#!/usr/bin/env node
// Read-only audit of glTF UV channels required by a separate lightmap.
const fs = require('node:fs');
const path = require('node:path');

function readDocument(file) {
  const bytes = fs.readFileSync(file);
  if (bytes.toString('ascii', 0, 4) !== 'glTF') return JSON.parse(bytes.toString('utf8'));
  if (bytes.readUInt32LE(4) !== 2) throw new Error(`${file}: only GLB v2 is supported`);
  let offset = 12;
  while (offset < bytes.length) {
    const length = bytes.readUInt32LE(offset);
    const type = bytes.readUInt32LE(offset + 4);
    offset += 8;
    if (type === 0x4e4f534a) return JSON.parse(bytes.subarray(offset, offset + length).toString('utf8').replace(/\0+$/, '').trim());
    offset += length;
  }
  throw new Error(`${file}: missing GLB JSON chunk`);
}

const details = process.argv.includes('--details');
const files = process.argv.slice(2).filter(arg => arg !== '--details');
if (!files.length) {
  files.push(
    'assets/source/6twelve_house.glb',
    'assets/source/home.glb',
    'assets/models/vehicles/6twelve_car3.glb',
    'assets/models/environment/realistic_tree_model.glb',
    'assets/models/environment/bush.glb',
  );
}
let failed = false;
for (const input of files) {
  const file = path.resolve(input);
  try {
    const doc = readDocument(file);
    const primitives = (doc.meshes || []).flatMap((mesh, mi) => (mesh.primitives || []).map((primitive, pi) => ({
      mesh: mesh.name || `mesh_${mi}`,
      primitive: pi,
      vertexCount: primitive.attributes?.POSITION === undefined ? null : doc.accessors?.[primitive.attributes.POSITION]?.count ?? null,
      uv0: primitive.attributes?.TEXCOORD_0 !== undefined,
      uv1: primitive.attributes?.TEXCOORD_1 !== undefined,
      material: primitive.material === undefined ? null : doc.materials?.[primitive.material]?.name || primitive.material,
    })));
    const result = { file: path.relative(process.cwd(), file), primitiveCount: primitives.length,
      uv0PrimitiveCount: primitives.filter(p => p.uv0).length,
      uv1PrimitiveCount: primitives.filter(p => p.uv1).length,
      uv1Readiness: primitives.length && primitives.every(p => p.uv1) ? 'READY_FOR_LIGHTMAP_UV' : 'UV1_MISSING_OR_PARTIAL' };
    if (details) result.primitives = primitives;
    console.log(JSON.stringify(result));
  } catch (error) {
    failed = true;
    console.error(`[lightmap-audit] ${input}: ${error.message}`);
  }
}
if (failed) process.exitCode = 1;
