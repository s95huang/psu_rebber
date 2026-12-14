"""Reuse the finished cast and packed media from Reber_Building.blend."""
from math import cos, sin
from pathlib import Path

import bpy
from mathutils import Vector


_CAST = ("05   /   Students", "02E   •   Instructor")
_FONTS = ("Liberation Sans Regular", "Liberation Sans Bold",
          "Liberation Serif Regular", "Caveat Regular")
_IMAGES = ("sky.hdr",) + tuple(
    surface + suffix for surface in ("red_brick_03", "asphalt_01", "concrete_floor_01")
    for suffix in (".jpg", "_height.jpg")
)


def load(root):
    """Append local data once, immediately after resetting to an empty file."""
    global _students, _instructor, _fonts, _images, _ambience
    library = Path(root).resolve() / "blender" / "Reber_Building.blend"
    if not library.is_file():
        raise FileNotFoundError(f"Rebuilding Reber requires the packed scene at {library}")
    with bpy.data.libraries.load(str(library), link=False) as (source, target):
        for kind, names in (("collections", _CAST), ("fonts", _FONTS),
                            ("images", _IMAGES), ("sounds", ("ambience.wav",))):
            missing = set(names).difference(getattr(source, kind))
            if missing:
                raise ValueError(f"{library.name} is missing {kind} {sorted(missing)}")
            setattr(target, kind, list(names))

    _students, _instructor = target.collections
    _fonts = {bpy.path.basename(f.filepath): f for f in target.fonts}
    _images = {im.name: im for im in target.images}
    _ambience, = target.sounds

    # Blender expands paths when appending into an unsaved scene. Keep unpack
    # destinations relative and preserve each packed buffer without reloading.
    for block in (*target.fonts, *bpy.data.images, _ambience):
        if not block.packed_file:
            raise ValueError(f"{block.name} must be packed inside {library.name}")
    for filename, f in _fonts.items():
        f.filepath = "//fonts/" + filename
    for filename, im in _images.items():
        im.filepath_raw = "//textures/" + filename
        im.packed_files[0].filepath = im.filepath_raw
    _ambience.filepath = "//sounds/ambience.wav"
    for block in bpy.data.user_map():
        if block.library_weak_reference:
            block.library_weak_reference.filepath = "//" + library.name
    for lib in list(bpy.data.libraries):
        if not lib.users_id:
            bpy.data.libraries.remove(lib)


def font(filename):
    """Return a packed vector font by its original .ttf filename."""
    return _fonts[filename]


def image(filename):
    """Return the packed sky or a scanned surface by filename."""
    return _images[filename]


def add_people(scene, interior_collection):
    """Link both animated collections and align the generated Commons chairs."""
    scene.collection.children.link(_students)
    interior_collection.children.link(_instructor)
    for student in _students.objects:
        if not student.name.startswith("Commons ") or not student.get("seat"):
            continue
        chair = interior_collection.all_objects.get(student["seat"])
        if chair is None:
            continue
        # The fifth reader swivels away from the aisle. All eight sit 62 mm
        # ahead of the chair pivot. The chairs themselves belong to Commons.
        if student.name.startswith("Commons 05 "):
            chair.rotation_euler.z += .91
        angle = chair.rotation_euler.z
        center = student.location - Vector((sin(angle), -cos(angle), 0)) * .062
        chair["pulled_out_m"] = (center - chair.location).length
        chair.location = center


def add_sound(scene):
    """Create the 36-second strip directly from the appended packed sound."""
    editor = scene.sequence_editor_create()
    # A strip caches its own path separately from the packed sound. Leave that
    # filename empty so Blender never searches for an external copy of the WAV.
    strip = editor.strips.new_sound("Spring semester  |  Original ambience",
                                    "//", 1, 1)
    placeholder = strip.sound
    strip.sound = _ambience
    if placeholder and placeholder != _ambience and not placeholder.users:
        bpy.data.sounds.remove(placeholder)
    strip.select = True
    with bpy.context.temp_override(scene=scene):
        bpy.ops.sequencer.reload(adjust_length=True)
    if strip.frame_duration <= 1:
        raise RuntimeError("Blender could not read the packed Reber soundtrack")
    return strip
