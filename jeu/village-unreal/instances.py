"""Poser des milliers de copies d'un modèle (une collection « N … ») sur des points."""
import bpy, numpy as np
def grappe(sc, k, p):
    D = bpy.data
    m = D.meshes.new('S '+k); m.from_pydata([tuple(q) for q in p[:, :3]], [], []); at = m.attributes.new('rot', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', p[:, 3:6].astype(np.float32).ravel()); at = m.attributes.new('ech', 'FLOAT', 'POINT'); at.data.foreach_set('value', p[:, 6].astype(np.float32)); at = m.attributes.new('num', 'INT', 'POINT'); at.data.foreach_set('value', p[:, 7].astype(np.int32))
    o = D.objects.new('S '+k, m); sc.collection.objects.link(o); g = D.node_groups.new('S '+k, 'GeometryNodeTree'); g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); N = g.nodes.new; e, s, i, ci = N('NodeGroupInput'), N('NodeGroupOutput'), N('GeometryNodeInstanceOnPoints'), N('GeometryNodeCollectionInfo'); l = g.links.new
    ci.inputs[0].default_value = D.collections['N '+k]; ci.inputs[1].default_value = True; ci.inputs[2].default_value = True; i.inputs['Pick Instance'].default_value = True
    def att(n, t): q = N('GeometryNodeInputNamedAttribute'); q.data_type = t; q.inputs['Name'].default_value = n; return q.outputs['Attribute']
    er = N('FunctionNodeEulerToRotation'); l(att('rot', 'FLOAT_VECTOR'), er.inputs[0]); l(er.outputs[0], i.inputs['Rotation']); l(att('ech', 'FLOAT'), i.inputs['Scale']); l(att('num', 'INT'), i.inputs['Instance Index']); mp = N('GeometryNodeMeshToPoints'); l(e.outputs[0], mp.inputs['Mesh']); l(mp.outputs[0], i.inputs['Points']); l(ci.outputs[0], i.inputs['Instance']); l(i.outputs[0], s.inputs[0]); md = o.modifiers.new('S', 'NODES'); md.node_group = g
