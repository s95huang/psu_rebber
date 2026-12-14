"""Procedural campus trees for Blender.

plant(kind, location, height, seed, collection) links one editable mesh object.
Meshes are shared across placements of the same species and growth variant.
Object origin is the planting point. Geometry is generated at unit height.
"""
import math
from random import Random

import bpy
from mathutils import Vector


_Z = Vector((0, 0, 1))
_GOLDEN = math.pi * (3 - math.sqrt(5))
_PALETTES = {
    # Linear RGB in order from shaded interiors to new growth.
    "maple": [(0.023, .057, .010), (.043, .102, .014), (.071, .149, .019),
              (.115, .2, .028), (.164, .248, .039)],
    "blossom": [(.054, .099, .019), (.125, .21, .046), (.34, .36, .20),
                (.70, .59, .52), (.80, .77, .70), (.93, .91, .85)],
    "pine": [(.013, .033, .018), (.026, .061, .029), (.039, .093, .048),
             (.057, .115, .058), (.087, .152, .073)],
    "shrub": [(.027, .052, .009), (.045, .092, .012), (.076, .148, .020),
              (.115, .20, .03), (.19, .265, .045)],
}


def _radial(angle):
    return Vector((math.cos(angle), math.sin(angle), 0))


def _material(name, rgb, wood=False):
    key = "Arboretum | " + name
    if (mat := bpy.data.materials.get(key)):
        return mat
    mat = bpy.data.materials.new(key)
    mat.diffuse_color = (*rgb, 1)
    mat.use_nodes = True
    tree = mat.node_tree
    nodes = tree.nodes
    connect = tree.links.new
    shader = nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Roughness"].default_value = .83 if wood else .59
    shader.inputs["Specular IOR Level"].default_value = .28 if wood else .18
    if wood:
        tex = nodes.new("ShaderNodeTexCoord")
        tex.location = -1180, 300
        scale = nodes.new("ShaderNodeVectorMath")
        scale.location = -980, 300
        scale.operation = "MULTIPLY"
        scale.inputs[1].default_value = (1, 1, .15)
        connect(tex.outputs["Object"], scale.inputs[0])
        noise = nodes.new("ShaderNodeTexNoise")
        noise.location = -770, 300
        noise.inputs["Scale"].default_value = 225
        noise.inputs["Detail"].default_value = 3
        connect(scale.outputs[0], noise.inputs[0])
        ramp = nodes.new("ShaderNodeValToRGB")
        ramp.location = -535, 315
        for pos, col, stop in zip((.29, .74), ((.027, .018, .013), (.155, .119, .093)),
                                  ramp.color_ramp.elements):
            stop.position = pos
            stop.color = (*col, 1)
        connect(noise.outputs[0], ramp.inputs[0])
        connect(ramp.outputs[0], shader.inputs["Base Color"])
        bump = nodes.new("ShaderNodeBump")
        bump.location = -475, 25
        bump.inputs["Strength"].default_value = .35
        bump.inputs["Distance"].default_value = .018
        connect(noise.outputs[0], bump.inputs["Height"])
        connect(bump.outputs[0], shader.inputs["Normal"])
    else:
        # A thin diffuse transmission lobe lights the shaded side of the leaves.
        back = nodes.new("ShaderNodeBsdfTranslucent")
        back.location = -110, 560
        back.inputs["Color"].default_value = mat.diffuse_color
        mix = nodes.new("ShaderNodeMixShader")
        mix.location = 230, 430
        mix.inputs[0].default_value = .30
        connect(shader.outputs[0], mix.inputs[1])
        connect(back.outputs[0], mix.inputs[2])
        out = nodes.get("Material Output")
        out.location = 460, 430
        connect(mix.outputs[0], out.inputs["Surface"])
    return mat


class _Tree:
    def __init__(self, kind, variation):
        self.kind = kind
        self.r = Random(7327 + variation * 73 + list(_PALETTES).index(kind))
        self.verts, self.faces, self.mats = [], [], []

    def branch(self, path, radii, sides):
        """Tapered stem with transported ring axes at the bends."""
        ring = None
        for i, (p, radius) in enumerate(zip(path, radii)):
            tangent = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            if i == 0:
                x = tangent.orthogonal().normalized()
            else:
                x = (x - tangent * x.dot(tangent)).normalized()
            y = tangent.cross(x)
            start = len(self.verts)
            for j in range(sides):
                angle = math.tau * j / sides
                self.verts.append(p + radius * (x * math.cos(angle) + y * math.sin(angle)))
            if ring is not None:
                for j in range(sides):
                    k = (j + 1) % sides
                    self.faces.append((ring + j, ring + k, start + k, start + j))
                    self.mats.append(0)
            ring = start
        self.faces.append(tuple(range(ring, ring + sides)))
        self.mats.append(0)

    def leaf(self, p, angle, tilt, length, width, color):
        """Pointed leaf with pitch and roll, attached at its petiole."""
        axis = _radial(angle)
        roll = self.r.uniform(-.94, .94)
        ray = length * (axis * math.cos(tilt) + _Z * math.sin(tilt))
        span = .5 * width * (_Z.cross(axis) * math.cos(roll)
                             + (_Z * math.cos(tilt) - axis * math.sin(tilt)) * math.sin(roll))
        mid = p + .44 * ray
        i = len(self.verts)
        self.verts.extend((p, mid - span, p + ray, mid + span))
        self.faces.append((i, i + 1, i + 2, i + 3))
        self.mats.append(color)

    def broadleaf(self):
        u = self.r.uniform
        flowering = self.kind == "blossom"
        # Branch origins are distributed along a slowly bending leader.
        z0 = .23 if flowering else .27
        count = 16
        trunk = [Vector((0, 0, 0)), Vector((0, 0, .033))]
        yaw = u(0, math.tau)
        for j in range(count):
            z = z0 + .56 * (j / (count - 1))
            trunk.append(_Z * z + _radial(yaw + j * .38) * (.012 + j * .0012)
                         + _radial(u(0, math.tau)) * u(.001, .007))
        self.branch(trunk, [.033, .021] + [.0175 * (1 - j / 18) ** .68
                                          for j in range(count)], 10)
        # A root flare keeps the stem grounded on lawns with slight changes in grade.
        for j in range(7):
            radial = _radial(j * .9 + u(-.28, .28))
            self.branch([_Z * .075 + radial * .008, _Z * .018 + radial * .020,
                         radial * u(.039, .064) - _Z * .004], [.009, .013, .003], 6)
        for j, base in enumerate(trunk[2:]):
            t = j / (count - 1)
            angle = j * _GOLDEN + u(-.31, .31)
            forward, side = _radial(angle), _radial(angle + math.pi / 2)
            spread = (.19 + .073 * math.sin(t * math.pi) - .14 * t ** 2) * u(.88, 1.11)
            rise = u(.13, .23) * (1 - .61 * t ** 3)
            sweep = u(-.055, .055)
            path = [base]
            for step in range(1, 7):
                q = step / 6
                path.append(base + forward * (spread * q + u(-.008, .008))
                            + side * (sweep * q + u(-.015, .015))
                            + _Z * (rise * q ** .76 + u(-.009, .009)))
            thick = (.0115 if j < 4 else .0093) * (1 - .57 * t)
            self.branch(path, [thick * (1 - k / 7) ** .84 for k in range(7)], 7)
            for k in range(5):
                p = path[k + 2]
                a = angle + (-1) ** k * u(.52, 1.61) * (1 - .8 * (k == 4))
                out = _radial(a)
                end = p + out * (u(.055, .124) * (1 - .44 * t ** 2))
                end += _Z * u(-.018, .116) * (1 - .48 * t ** 3)
                mids = [p.lerp(end, f) + _radial(u(0, math.tau)) * u(.004, .014)
                        + _Z * u(-.012, .012) for f in (.35, .68)]
                self.branch([p, *mids, end], [thick * f for f in (.44, .36, .24, .09)], 5)
                shade = u(-.7, .65) + t * .83 + k * .12
                for h in range(4):
                    joint = [*mids, end, end][h]
                    b = a + h * _GOLDEN + u(-.44, .44)
                    tip = joint + _radial(b) * u(.025, .081) + _Z * u(-.037, .066)
                    elbow = joint.lerp(tip, .47) + out * u(-.016, .016) + _Z * .006
                    self.branch([joint, elbow, tip], [.00145, .00097, .00038], 4)
                    for m in range(4):
                        sprout = elbow if m == 0 else tip
                        phi = b + m * _GOLDEN
                        v = _radial(phi) * u(.025, .062) + _Z * u(-.042, .053)
                        light = shade + u(-.42, .42) + .35 * (v.z > 0)
                        petal = flowering and self.r.random() < .76 + .15 * light
                        for n in range(24):
                            f = (n + 1) / 24
                            centre = sprout + f * v
                            leaf_angle = phi + n * _GOLDEN + u(-.33, .33)
                            tilt = u(-1.25, 1.21) + .25 * f
                            length = u(.011, .023)
                            color = min(5, max(1, int(u(1.4, 4) + light)))
                            if flowering:
                                if petal and f > u(.05, .63):
                                    color = self.r.choice((4, 5, 5, 6, 6))
                                    length *= .84
                                else:
                                    color = min(3, max(1, color - 2))
                            self.leaf(centre, leaf_angle, tilt, length,
                                      length * u(.55, .92), color)

    def shrub(self):
        u = self.r.uniform
        for i in range(13):
            t = i / 13
            a = _GOLDEN * i
            stem = _radial(a) * (.45 * math.sqrt(1 - t ** 2)) + _Z * (.082 + .57 * t)
            self.branch([Vector(), stem], [.022, .006], 4)
            for k in range(9):
                b = a + u(-1.3, 1.3)
                end = stem + _radial(b) * u(.11, .27) + _Z * u(.09, .28)
                self.branch([stem, end], [.006, .002], 3)
                for j in range(20):
                    f = j / 20
                    shade = min(5, max(1, int(t * 1.3 + f * 1.9 + u(.5, 3))))
                    length = u(.106, .163) * (1 - .24 * f)
                    self.leaf(stem.lerp(end, f), b + j * _GOLDEN, u(-.65, 1.14),
                              length, length * u(.54, .83), shade)

    def pine(self):
        u = self.r.uniform
        self.branch([_Z * h for h in (0, .04, .35, .72, .99)],
                    [.023, .016, .011, .006, .0016], 8)
        for j in range(24):
            t = j / 24
            z = .10 + .88 * t
            for k in range(7):
                a = j * _GOLDEN + k * math.tau / 7 + u(-.22, .22)
                ray = _radial(a)
                base = _Z * (z + u(-.018, .018))
                length = (.24 * (1 - t) + .008) * u(.83, 1.08)
                rise = (.05 * t + u(-.02, .025)) - .22 * length
                def spine(f):
                    return base + ray * length * f + _Z * (rise * f - .042 * math.sin(math.pi * f) * (1 - t))
                self.branch([spine(f) for f in (0, .33, .67, 1)], [.0037, .0024, .0015, .00067], 3)
                for m in range(23 - int(t * 11)):
                    q = (m + 1) / (24 - int(t * 11))
                    p = spine(q)
                    b = a + (-1) ** m * u(.65, 1.56) * (1 - .6 * q)
                    v = _radial(b) * length * (.25 - .12 * q)
                    v += _Z * u(-.033, .045) * (1 - .44 * t)
                    for n in range(11):
                        f = n / 11
                        c = min(5, max(1, int(u(.52, 3) + t + q + .9 * f)))
                        self.leaf(p + v * f, b + n * _GOLDEN, u(-.83, 1.43),
                                  u(.019, .044) * (1 - .5 * t), u(.005, .011) * (1 - .4 * t), c)

    def mesh(self, name):
        if self.kind == "pine":
            self.pine()
        elif self.kind == "shrub":
            self.shrub()
        else:
            self.broadleaf()
        factor = 1 / max(p.z for p in self.verts)
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata([v * factor for v in self.verts], [], self.faces)
        mesh.materials.append(_material("Fluted bark", (.071, .052, .039), wood=True))
        for j, col in enumerate(_PALETTES[self.kind]):
            mesh.materials.append(_material(f"{self.kind.title()} {j + 1}", col))
        mesh.polygons.foreach_set("material_index", self.mats)
        mesh.polygons.foreach_set("use_smooth", [slot == 0 for slot in self.mats])
        mesh.update()
        return mesh


def plant(kind, location, height, seed, collection):
    """Place a maple, blossom, shrub or pine and return the new bpy object."""
    if kind not in _PALETTES or height <= 0:
        raise ValueError("Use maple, blossom, pine or shrub and a positive height.")
    variant = int(seed) % 2
    name = f"Campus | {kind.title()} {variant + 1}"
    mesh = bpy.data.meshes.get(name) or _Tree(kind, variant).mesh(name)
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj.location = location
    obj.scale = (height,) * 3
    obj.rotation_euler.z = Random(int(seed) + 3189).uniform(0, math.tau)
    return obj
