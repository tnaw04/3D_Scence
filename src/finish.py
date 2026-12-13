"""Native Blender preview colors, cel highlights, and editable FX materials."""

import bpy
import numpy as np
from pathlib import Path
import math
from mathutils import Vector as V


def author_preview(scene):
    scene.display.shading.light = "FLAT"
    scene.display.shading.color_type = "VERTEX"
    scene.display.shading.show_object_outline = False
    scene.display.shading.background_type = "WORLD"
    scene.display.render_aa = "FXAA"
    for scr in bpy.data.screens:
        for a in scr.areas:
            if a.type != "VIEW_3D":
                continue
            sh = a.spaces.active.shading
            sh.light = "FLAT"
            sh.type = "SOLID"
            sh.color_type = "VERTEX"
            sh.show_object_outline = False
            sh.background_type = "WORLD"
    scene.view_settings.view_transform = "Standard"
    for o in scene.objects:
        if o.type != "MESH":
            continue
        m = o.data
        if not m.materials or m.color_attributes.get("Cel lighting"):
            continue
        for poly in m.polygons:
            if o.name.startswith(
                ("Sukuna", "Jogo", "Fire •", "Burning arc", "Smoke •", "Squirrel")
            ):
                poly.use_smooth = True
        # Native, editable corner colours keep the lit ink preview visible on low-power hardware.
        attr = m.color_attributes.new(
            name="Cel lighting", type="BYTE_COLOR", domain="CORNER"
        )
        m.color_attributes.active_color = attr
        verts = np.empty(len(m.vertices) * 3, "f")
        m.vertices.foreach_get("co", verts)
        xyz = verts.reshape((-1, 3))
        ids = np.empty(len(m.loops), "i")
        m.loops.foreach_get("vertex_index", ids)
        poly_count = np.empty(len(m.polygons), "i")
        poly_mat = np.empty(len(m.polygons), "i")
        m.polygons.foreach_get("loop_total", poly_count)
        m.polygons.foreach_get("material_index", poly_mat)
        material_indices = np.repeat(poly_mat, poly_count)
        cols = np.array([mat.diffuse_color[:3] for mat in m.materials])
        srgb = np.power(cols[material_indices], 1 / 2.2)
        n = np.empty(3 * len(m.loops), "f")
        m.corner_normals.foreach_get("vector", n)
        n = n.reshape(-1, 3)
        x, y, z = xyz[ids].T
        if o.name.startswith(("Sukuna", "Jogo")):
            key = np.clip(n @ np.array([-0.35, -0.69, 0.63]), -1, 1)
            light = (
                0.48
                + 0.09 * key
                + 0.35 * np.clip((key - 0.04) * 4, 0, 1)
                + 0.065 * np.maximum(0.0, n[:, 2])
            )
            mask = m.materials[0].name
            if mask.startswith(("Ink", "Eye", "Iris", "Teeth")):
                light[:] = 0.99
            srgb = srgb * light[:, None] * np.array([1.0, 0.905, 0.88])
            if "head" in o.name and mask.startswith(("Skin", "Ash")):
                srgb *= np.clip(0.99 - (z - 0.14) * 1.25, 0.83, 1.025)[:, None]
        else:
            kind = np.array([mat.name.partition(":")[0] for mat in m.materials])[
                material_indices
            ]
            night = np.array([0.56, 0.70, 0.83])
            if o.users_collection[0].name.startswith("04"):
                srgb *= np.array([0.47, 0.25, 0.29])
                srgb += np.clip(0.25 - z[:, None], 0.0, 0.48) * np.array(
                    [0.27, 0.053, 0.02]
                )
            elif o.users_collection[0].name.startswith("05"):
                srgb *= (0.68 + 0.31 * np.maximum(n[:, 2], 0.0))[:, None]
            else:
                srgb *= night
            emit = np.isin(kind, ["glow", "fire", "sign", "spark"])
            srgb[emit] = np.power(cols[material_indices[emit]], 1 / 2.2) * 1.05
            if o.users_collection[0].name.startswith("04"):
                srgb[emit] *= [0.54, 0.25, 0.21]
            if np.any(kind == "fire"):
                fire = kind == "fire"
                firekey = np.clip(
                    0.8 * srgb[fire, 1]
                    + 0.31
                    - 0.24 * z[fire]
                    + 0.15 * np.sin(y[fire] * 6 + x[fire] * 4),
                    0.0,
                    1.0,
                )
                srgb[fire] = np.stack(
                    [
                        np.ones(sum(fire)),
                        0.12 + 0.87 * firekey,
                        0.05 + 0.52 * firekey**5,
                    ],
                    axis=1,
                )
            if np.any(kind == "lava"):
                srgb[kind == "lava"] = [0.41, 0.035, 0.008]
        rgba = np.column_stack(
            [np.clip(srgb, 0, 1) ** 2.2, np.ones(len(m.loops))]
        ).astype("f")
        attr.data.foreach_set("color", rgba.ravel())
        m.update()
    for mat in bpy.data.materials:
        if not mat.users or not mat.name.startswith(
            (
                "Hair",
                "Ash",
                "Skin",
                "Uniform",
                "Hood",
                "Scarf",
                "Cloak",
                "Ink",
                "Eye",
                "Iris",
                "Fold",
                "Sleeve",
                "Brass",
                "Shoes",
                "Shadow",
                "Coat",
                "Spot",
                "Cloth",
                "Teeth",
                "Mouth",
            )
        ):
            continue
        mat.use_nodes = True
        graph = mat.node_tree
        graph.nodes.clear()
        geo = graph.nodes.new("ShaderNodeNewGeometry")
        geo.location = (-720, 100)
        dot = graph.nodes.new("ShaderNodeVectorMath")
        dot.operation = "DOT_PRODUCT"
        dot.inputs[1].default_value = (-0.46, -0.61, 0.61)
        dot.location = (-520, 90)
        graph.links.new(geo.outputs["Normal"], dot.inputs[0])
        ramp = graph.nodes.new("ShaderNodeValToRGB")
        ramp.location = (-280, 110)
        c = ramp.color_ramp
        c.interpolation = "EASE"
        base = np.array(mat.diffuse_color[:3])
        c.elements[0].color = (*list(base * [0.36, 0.26, 0.34]), 1)
        c.elements[0].position = 0.066
        c.elements[1].color = (*list(base * [1.0, 0.89, 0.81]), 1)
        c.elements[1].position = 0.143
        graph.links.new(dot.outputs["Value"], ramp.inputs[0])
        shader = graph.nodes.new("ShaderNodeBsdfPrincipled")
        shader.location = (30, 80)
        shader.inputs["Roughness"].default_value = 0.92
        shader.inputs["Specular IOR Level"].default_value = 0.09
        shader.inputs["Emission Strength"].default_value = 0.43
        graph.links.new(ramp.outputs[0], shader.inputs["Base Color"])
        graph.links.new(ramp.outputs[0], shader.inputs["Emission Color"])
        end = graph.nodes.new("ShaderNodeOutputMaterial")
        end.location = (360, 70)
        graph.links.new(shader.outputs[0], end.inputs[0])
    scene["Preview"] = (
        "Solid / Vertex shows cel colours. F12 uses the Blender preview. The separate final render uses src/render.py."
    )
    scene.render.filepath = "//work/render/"
    scene.timeline_markers.new("FIRE • Sukuna", frame=16831)
    scene.timeline_markers.new("FIRE • Jogo", frame=17000)


def embellish():
    # The arrow point fans into multiple curved, tapering tongues.
    from sets import Model

    m = Model()
    for k in range(8):
        az = k * math.pi / 4
        side = V((math.cos(az), math.sin(az), 0))
        across = V((-math.sin(az), math.cos(az), 0))
        for j in range(16):
            a = j / 16
            b = (j + 1) / 16

            def pt(u, w):
                radial = (1 - u) ** 1.48 * (0.154 + 0.015 * math.sin(u * 11 + k))
                return (
                    V((0, 0, 0.81 + u * 0.32))
                    + side * radial
                    + across
                    * (
                        w * math.sin(math.pi * u) ** 0.57 * 0.042
                        + 0.039 * math.sin(u * 8 + k) * (1 - u)
                    )
                )

            m.face(
                [pt(a, -1), pt(a, 1), pt(b, 1), pt(b, -1)],
                "fire:ffbd32" if k % 3 else "fire:ff6205",
            )
    shaft = bpy.data.objects["Burning arc"]
    m.mesh("Burning arc | tongues", shaft)


def cloth_follow(scene):
    """A shared field across the cloak and its spots keeps the pattern registered."""
    import math

    for obj in scene.objects:
        if obj.type != "MESH" or not obj.name.startswith("Jogo.chest."):
            continue
        if not any(
            s in obj.name.lower() for s in ["spot", "cloak", "hem", "mantle", "dot"]
        ):
            continue
        obj.shape_key_add(name="Basis")
        wind = obj.shape_key_add(name="Backdraft")
        for vertex in wind.data:
            x, y, z = vertex.co
            falloff = min(1.0, max(0.0, (0.225 - z) / 0.34)) ** 2
            vertex.co.y += falloff * (0.023 + 0.014 * math.sin(x * 22.0 + z * 9.0))
            vertex.co.x += falloff * 0.012 * math.sin(y * 17.0 + z * 19.0)
            vertex.co.z += falloff * (0.007 + 0.006 * math.cos(x * 15.0))
        curve = wind.driver_add("value")
        curve.driver.expression = "0.46+0.26*sin(frame*0.065)+0.16*sin(frame*0.13)"
