"""Contact sheet of clips for checking motion."""
import sys; sys.path.insert(0,'/home/claude/namma-bot-run/blender')
from nbk import *; import runners, moves
g=sys.argv[1]; names=sys.argv[2].split(',')
sc=reset(); arm,d,obs=runners.make(g); runners.preview_mats()
for o in obs: o.hide_render=o.name in('acc_headphones','acc_glasses','acc_backpack','acc_hair','acc_cap','acc_pads','acc_sleeves','acc_lanyard') or (g=='f' and o.name=='acc_jacket')
moves.build_all(arm,g,names)
N=6
for ni,nm in enumerate(names):
    a=bpy.data.actions[nm]; arm.animation_data.action=a
    arm.animation_data.action_slot=a.slots[0]
    e=a.frame_range[1]
    for i in range(N):
        sc.frame_set(int(round(e*i/(N-1 if not a['loop'] else N))))
        preview(f'/tmp/sh/{ni:02d}_{i}.png',(3.6,-2.6,1.2),(0,0,.95),(220,280),55,5,sun=(50,0,60))
