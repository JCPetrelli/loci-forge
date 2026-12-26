"""Joining, splitting by material, and the glTF call."""
import bpy

from .collect import select_only

NOCOLLIDE = "|nc"  # suffix of the material copies worn by walk-through objects


def mark_nocollide(obj):
    """Give walk-through objects their own material copies, so they can be told
    apart after everything is joined for the bake."""
    for slot in obj.material_slots:
        mat = slot.material
        if mat and not mat.name.endswith(NOCOLLIDE):
            name = mat.name + NOCOLLIDE
            copy = bpy.data.materials.get(name)
            if copy is None:
                copy = mat.copy()
                copy.name = name
            slot.material = copy


def join(objects, name):
    select_only(objects)
    if len(objects) > 1:
        bpy.ops.object.join()
    joined = bpy.context.view_layer.objects.active
    joined.name = name
    joined.data.name = name
    return joined


def split_by_material(obj):
    select_only([obj])
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.separate(type='MATERIAL')
    bpy.ops.object.mode_set(mode='OBJECT')
    return list(bpy.context.selected_objects)


def export(objects, path, **overrides):
    """Export `objects` as GLB, passing only options this Blender knows."""
    select_only(objects)
    options = dict(
        filepath=path, export_format='GLB', use_selection=True, export_extras=True,
        export_apply=True, export_yup=True, export_lights=False, export_cameras=False,
        export_animations=False, export_materials='EXPORT', export_image_format='NONE',
        export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True,
        export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7,
        export_draco_position_quantization=16, export_draco_normal_quantization=10,
        export_draco_texcoord_quantization=15, export_draco_color_quantization=10,
    )
    options.update(overrides)
    known = bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
    bpy.ops.export_scene.gltf(**{k: v for k, v in options.items() if k in known})
