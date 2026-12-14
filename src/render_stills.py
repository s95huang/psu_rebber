"""Reproduce the full-size PNG views from the saved scene with Cycles."""
from pathlib import Path
import bpy
import os
sc=bpy.context.scene
out=Path(os.getenv("STILL_DIR",bpy.path.abspath('//renders/stills')))
out.mkdir(exist_ok=True,parents=True)
sc.render.resolution_x=int(os.getenv('STILL_WIDTH',1920))
sc.render.resolution_y=sc.render.resolution_x*9//16
sc.render.resolution_percentage=100
sc.render.use_persistent_data=True
sc.cycles.samples=int(os.getenv('STILL_SAMPLES',48))
sc.cycles.adaptive_threshold=.026
sc.cycles.max_bounces=6
sc.cycles.use_denoising=True
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
picks=set(os.getenv('STILL_PICK','').split(','))-{''}
for frame,filename in [(1,'01_Reber'),(388,'03_Commons'),(94,'02_Entrance'),(495,'04_Hallway'),
                       (638,'05_Classroom'),(700,'06_Fourth_row'),(741,'07_Vibration'),(1021,'08_Sunlight'),
                       (434,'09_Tables'),(245,'10_Lobby'),(330,'11_Computer_Lab'),
                       (265,'24_Lab120'),(814,'27_Lecture'),
                       (1130,'16_Spring'),(1224,'17_Summer'),(1328,'18_Fall'),(1423,'19_Winter'),
                       (1194,'20_Spring_night'),(1290,'21_Summer_night'),(1385,'22_Fall_night'),(1478,'23_Winter_night')]:
    if picks and filename[:2] not in picks:continue
    sc.frame_set(frame)
    sc.render.filepath=str(out/(filename+'.png'))
    print('Rendering',frame,filename,flush=True)
    bpy.ops.render.render(write_still=True)
# Additional views look back across the lot, into the rear vestibule and
# towards the Burrowes Road side. Camera bindings are only cleared in memory.
sc.timeline_markers.clear()
for name,frame,title in [('Along the lot',1,'12_Parking'),('Rear entry',1,'13_FirstEnergy'),
                        ('Burrowes Road',1064,'14_Burrowes'),('West steps',1074,'15_West_door'),
                        ('Lab I',287,'25_Inside120'),('Lab II',333,'26_Inside119'),
                        ('Conference view',809,'28_Front'),('119 number',1,'29_Room119'),('120 number',1,'30_Room120')]:
    if picks and title[:2] not in picks:continue
    sc.frame_set(frame)
    sc.camera=bpy.data.objects['Still   •   '+name]
    sc.render.filepath=str(out/(title+'.png'))
    bpy.ops.render.render(write_still=True)
