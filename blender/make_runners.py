"""Bake and export both runners with every clip."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nbk import *
import runners, moves
for g, n in (('f', 'kavya'), ('m', 'kiran')):
    reset(); arm, d, obs = runners.make(g)
    # arms out while baking so they do not shade the torso
    for s, x in (('L', 1), ('R', -1)):
        pb = arm.pose.bones['arm.' + s]; r = arm.data.bones['arm.' + s].matrix_local.to_quaternion()
        pb.rotation_quaternion = r.inverted() @ Quaternion((0, 1, 0), rad(-x * 40)) @ r
    bpy.context.view_layer.update()
    bake_ao(obs, dist=.5, samples=32)
    for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0)
    moves.build_all(arm, g)
    export(n + '.glb', [arm] + obs, True)
