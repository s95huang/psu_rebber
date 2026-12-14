"""Write the original packed WAV for optional film encoding in the output directory."""
from pathlib import Path
import bpy

scene = bpy.context.scene
track = next(strip for strip in scene.sequence_editor.strips if strip.type == 'SOUND')
wave = track.sound.packed_file.data
if wave[:4] != b"RIFF" or wave[8:12] != b"WAVE":
    raise ValueError("The selected scene does not have the expected packed WAV.")
destination = Path.cwd() / "renders" / "ambience.wav"
destination.parent.mkdir(exist_ok=True)
destination.write_bytes(wave)
print("Wrote", len(wave), "bytes to", destination)
