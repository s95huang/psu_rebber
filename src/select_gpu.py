"""Optional device selection for Blender background rendering on a CUDA host."""
import bpy
import os
devs=bpy.context.preferences.addons['cycles'].preferences
devs.compute_device_type='OPTIX'
devs.refresh_devices()
optix=[d for d in devs.devices if d.type=='OPTIX']
if not optix:raise RuntimeError('No OptiX GPU was detected. Omit this script to render on CPU.')
idx=int(os.getenv('REBER_GPU','-1'))
dev_id=optix[idx].id
for d in devs.devices:
    d.use=(d.id==dev_id)
    print('Cycles',d.name,d.type,d.use)
scene=bpy.context.scene
scene.cycles.device='GPU'
scene.cycles.denoiser='OPENIMAGEDENOISE'
scene.cycles.denoising_use_gpu=True
