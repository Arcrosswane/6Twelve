// Read-only GLB geometry inspector. Uses only Node.js built-ins to parse the
// standard GLB/glTF structures because no installed glTF library is available.
const fs = require('node:fs');
const path = require('node:path');

const file = path.resolve(process.argv[2] || path.join(__dirname, '../assets/models/vehicles/mercedes_300_cd_w123.glb'));
const b = fs.readFileSync(file);
if (b.toString('ascii', 0, 4) !== 'glTF' || b.readUInt32LE(4) !== 2) throw new Error('Expected GLB v2');
let offset = 12, doc, bin;
while (offset < b.length) {
  const len = b.readUInt32LE(offset), type = b.readUInt32LE(offset + 4); offset += 8;
  const chunk = b.subarray(offset, offset + len); offset += len;
  if (type === 0x4e4f534a) doc = JSON.parse(chunk.toString('utf8').replace(/\0+$/, '').trim());
  if (type === 0x004e4942) bin = chunk;
}
if (!doc || !bin) throw new Error('Missing JSON or BIN GLB chunk');

const ident = () => [1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1];
const mul = (a,c) => { const o=Array(16).fill(0); for(let r=0;r<4;r++)for(let col=0;col<4;col++)for(let k=0;k<4;k++)o[col*4+r]+=a[k*4+r]*c[col*4+k]; return o; };
function local(n) {
  if (n.matrix) return n.matrix;
  const [x,y,z,w]=n.rotation||[0,0,0,1], [sx,sy,sz]=n.scale||[1,1,1], [tx,ty,tz]=n.translation||[0,0,0];
  const xx=x*x, yy=y*y, zz=z*z, xy=x*y, xz=x*z, yz=y*z, wx=w*x, wy=w*y, wz=w*z;
  return [(1-2*(yy+zz))*sx,(2*(xy+wz))*sx,(2*(xz-wy))*sx,0,
    (2*(xy-wz))*sy,(1-2*(xx+zz))*sy,(2*(yz+wx))*sy,0,
    (2*(xz+wy))*sz,(2*(yz-wx))*sz,(1-2*(xx+yy))*sz,0,tx,ty,tz,1];
}
const parents=Array(doc.nodes.length).fill(-1); doc.nodes.forEach((n,i)=>(n.children||[]).forEach(c=>parents[c]=i));
const world=Array(doc.nodes.length);
function wm(i){if(world[i])return world[i]; const p=parents[i]; return world[i]=p<0?local(doc.nodes[i]):mul(wm(p),local(doc.nodes[i]));}
function point(m,p){const [x,y,z]=p;return [m[0]*x+m[4]*y+m[8]*z+m[12],m[1]*x+m[5]*y+m[9]*z+m[13],m[2]*x+m[6]*y+m[10]*z+m[14]];}
const types={5120:[1,'getInt8'],5121:[1,'getUint8'],5122:[2,'getInt16'],5123:[2,'getUint16'],5125:[4,'getUint32'],5126:[4,'getFloat32']};
const view = new DataView(bin.buffer, bin.byteOffset, bin.byteLength);
const dims={SCALAR:1,VEC2:2,VEC3:3,VEC4:4,MAT2:4,MAT3:9,MAT4:16};
function accessor(ai){const a=doc.accessors[ai],v=doc.bufferViews[a.bufferView], [size,method]=types[a.componentType],count=dims[a.type],stride=v.byteStride||size*count,start=(v.byteOffset||0)+(a.byteOffset||0),out=[];if(!a||!v||!method||!count)throw new Error(`Unsupported accessor ${ai}`);for(let i=0;i<a.count;i++){const row=[];for(let j=0;j<count;j++){const at=start+i*stride+j*size;if(at+size>view.byteLength)throw new Error(`Accessor ${ai} exceeds GLB BIN chunk`);let x=view[method](at,true);if(a.normalized){const bits=size*8,signed=a.componentType===5120||a.componentType===5122;x=signed?Math.max(-1,x/(2**(bits-1)-1)):x/(2**bits-1);}row.push(x);}out.push(row);}return out;}
function bounds(points){if(!points.length)return null;const lo=[Infinity,Infinity,Infinity],hi=[-Infinity,-Infinity,-Infinity];for(const p of points)for(let k=0;k<3;k++){lo[k]=Math.min(lo[k],p[k]);hi[k]=Math.max(hi[k],p[k]);}if(![...lo,...hi].every(Number.isFinite))return null;return {min:lo,max:hi,center:lo.map((x,i)=>(x+hi[i])/2),dimensions:lo.map((x,i)=>hi[i]-x)};}
function meshPoints(nodeIndex,worldSpace){const n=doc.nodes[nodeIndex],mesh=n.mesh===undefined?null:doc.meshes[n.mesh],pts=[];if(!mesh)return pts;for(const prim of mesh.primitives||[]){if(prim.attributes?.POSITION===undefined)continue;try{for(const p of accessor(prim.attributes.POSITION))pts.push(worldSpace?point(wm(nodeIndex),p):p);}catch(e){console.warn(`Skipping unsupported POSITION accessor on ${n.name||nodeIndex}: ${e.message}`);}}return pts;}
function desc(i){const n=doc.nodes[i],sub=[];function walk(j){sub.push(j);(doc.nodes[j].children||[]).forEach(walk);}walk(i);const lp=[],wp=[],meshNames=[],mats=new Set();for(const j of sub){const m=doc.nodes[j].mesh===undefined?null:doc.meshes[doc.nodes[j].mesh];if(m){meshNames.push(m.name||`mesh_${doc.nodes[j].mesh}`);for(const p of m.primitives||[])if(p.attributes?.POSITION!==undefined){try{for(const v of accessor(p.attributes.POSITION)){lp.push(v);wp.push(point(wm(j),v));}if(p.material!==undefined)mats.add(p.material);}catch(e){console.warn(`Skipping unsupported primitive under ${doc.nodes[j].name||j}: ${e.message}`);}}}}return {node:n.name||`node_${i}`,index:i,parent:parents[i]<0?null:doc.nodes[parents[i]].name||`node_${parents[i]}`,meshNames,vertexCount:lp.length,localBounds:bounds(lp),worldBounds:bounds(wp),translation:n.translation||[0,0,0],rotationQuaternion:n.rotation||[0,0,0,1],scale:n.scale||[1,1,1],materials:[...mats].map(k=>({index:k,name:doc.materials?.[k]?.name,alphaMode:doc.materials?.[k]?.alphaMode||'OPAQUE',baseColor:doc.materials?.[k]?.pbrMetallicRoughness?.baseColorFactor,texture:doc.materials?.[k]?.pbrMetallicRoughness?.baseColorTexture?.index}))};}
const named=doc.nodes.map((n,i)=>({n,i}));
function find(name){return named.filter(x=>x.n.name===name).map(x=>desc(x.i));}
const requested=['W123i_Wheel_FR_2','W123i_Wheel_FL_3','W123i_Wheel_RR_4','W123i_Wheel_RL_5','W123i_SteeringWheel_13','W123i_Seat_7','W123i_Dash_10','W123i_DashTop_12','W123i_Shell_11','Object_5'];
const root=doc.scenes?.[doc.scene||0]?.nodes||[];
const out={file:path.relative(process.cwd(),file),bytes:b.length,asset:doc.asset,sceneRoots:root.map(i=>doc.nodes[i].name),coordinateNotes:'glTF uses a right-handed coordinate system with +Y up. Results are in original GLB coordinates; Panda conversion is documented separately.',overallBounds:bounds(doc.nodes.flatMap((n,i)=>n.mesh===undefined?[]:meshPoints(i,true))),nodes:Object.fromEntries(requested.map(n=>[n,find(n)])),glassClassification:'Geometry bounds are reported. Automated classification into front/side/rear glass is not reliable without visual inspection.',materials:doc.materials?.map((m,i)=>({index:i,name:m.name,alphaMode:m.alphaMode||'OPAQUE',baseColor:m.pbrMetallicRoughness?.baseColorFactor,baseColorTexture:m.pbrMetallicRoughness?.baseColorTexture?.index})),images:doc.images?.map((x,i)=>({index:i,name:x.name,mimeType:x.mimeType,uri:x.uri}))};
console.log(JSON.stringify(out,null,2));


