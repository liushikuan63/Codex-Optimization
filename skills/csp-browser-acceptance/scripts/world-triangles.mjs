// Export visible Three.js Mesh triangles in world coordinates.
// Callers must confirm that the selected pose is represented by the exported CPU vertex positions.

function baseMethod(object, name) {
  let method;
  for (let prototype = Object.getPrototypeOf(object); prototype; prototype = Object.getPrototypeOf(prototype)) {
    if (Object.hasOwn(prototype, name)) method = prototype[name];
  }
  return method;
}

export function worldTriangles(roots, scale = 1, options = {}) {
  if (!Array.isArray(roots) || roots.length === 0 || !Number.isFinite(scale) || scale <= 0) {
    throw new Error('Expected non-empty mesh roots and positive finite scale');
  }
  if (options?.vertexPositionsVerified !== true) {
    throw new Error('Verify that CPU vertex positions include the tested pose before export');
  }

  for (const root of roots) {
    if (!root || typeof root.updateWorldMatrix !== 'function' || typeof root.traverseVisible !== 'function') {
      throw new Error('Expected Three.js Object3D roots');
    }
    root.updateWorldMatrix(true, true);
  }

  const result = [];
  for (const root of roots) {
    root.traverseVisible(object => {
      if (!object.isMesh) return;
      if (object.isInstancedMesh || object.isSkinnedMesh) throw new Error('Bake instanced or skinned meshes before extraction');
      if (object.isBatchedMesh) throw new Error('Expand BatchedMesh geometry and transforms before extraction');
      if (object.morphTargetInfluences?.some(weight => weight !== 0)) throw new Error('Bake morph-target meshes before extraction');
      for (let ancestor = object; ancestor; ancestor = ancestor.parent) {
        if (ancestor.onBeforeRender !== baseMethod(ancestor, 'onBeforeRender')) {
          throw new Error('Bake meshes with custom render callbacks before extraction');
        }
      }
      if (!object.material) return;

      const geometry = object.geometry;
      const positions = geometry?.attributes?.position;
      const indices = geometry?.index;
      if (!positions || (indices && indices.count % 3 !== 0)) throw new Error('Mesh geometry needs complete triangle positions');
      if (Array.isArray(object.material) && !geometry.groups?.length) return;

      const available = indices ? indices.count : positions.count;
      const drawStart = geometry.drawRange?.start ?? 0;
      const drawCount = geometry.drawRange?.count ?? Infinity;
      if (!Number.isInteger(drawStart) || drawStart < 0 || !(drawCount === Infinity || (Number.isInteger(drawCount) && drawCount >= 0))) {
        throw new Error('Mesh draw range is invalid');
      }
      const drawEnd = Math.min(available, drawStart + drawCount);
      const groups = geometry.groups?.length ? geometry.groups : [{ start: 0, count: available, materialIndex: 0 }];
      const ranges = groups.flatMap(group => {
        const material = Array.isArray(object.material) ? object.material[group.materialIndex] : object.material;
        if (!material || material.visible === false) return [];
        const displacementScale = material.displacementScale ?? 1;
        const displacementBias = material.displacementBias ?? 0;
        if (material.displacementMap && (displacementScale !== 0 || displacementBias !== 0)) {
          throw new Error('Bake displacement-mapped meshes before extraction');
        }
        if (material.onBeforeRender !== baseMethod(material, 'onBeforeRender')) {
          throw new Error('Bake meshes with custom material render callbacks before extraction');
        }
        if (material.isShaderMaterial || material.isRawShaderMaterial || material.isNodeMaterial
          || material.onBeforeCompile !== baseMethod(material, 'onBeforeCompile')
          || material.customProgramCacheKey !== baseMethod(material, 'customProgramCacheKey')) {
          throw new Error('Bake shader-deformed meshes before extraction');
        }
        if (!Number.isInteger(group.start) || group.start < 0
          || !(group.count === Infinity || (Number.isInteger(group.count) && group.count >= 0))) {
          throw new Error('Mesh geometry group is invalid');
        }
        const start = Math.max(drawStart, group.start);
        const end = Math.min(drawEnd, group.start + group.count);
        if (end <= start) return [];
        if ((end - start) % 3 !== 0) throw new Error('Mesh group must contain complete triangles');
        return [[start, end]];
      });
      const elements = object.matrixWorld?.elements;
      if (!elements || elements.length !== 16 || !elements.every(Number.isFinite)) throw new Error('Mesh world matrix is invalid');

      for (const [start, end] of ranges) for (let offset = start; offset < end; offset += 3) {
        const face = [];
        for (let corner = 0; corner < 3; corner++) {
          const vertex = indices ? indices.getX(offset + corner) : offset + corner;
          const x = positions.getX(vertex), y = positions.getY(vertex), z = positions.getZ(vertex);
          const w = 1 / (elements[3] * x + elements[7] * y + elements[11] * z + elements[15]);
          const world = [
            (elements[0] * x + elements[4] * y + elements[8] * z + elements[12]) * w * scale,
            (elements[1] * x + elements[5] * y + elements[9] * z + elements[13]) * w * scale,
            (elements[2] * x + elements[6] * y + elements[10] * z + elements[14]) * w * scale
          ];
          if (!world.every(Number.isFinite)) throw new Error('Mesh contains a non-finite world-space vertex');
          face.push(...world);
        }
        result.push(face);
      }
    });
  }

  if (result.length === 0) throw new Error('No visible Mesh triangles were found');
  return result;
}
