"""Vacío negro: no hay piso ni cielo, los personajes siguen iluminados (golpes finales de las peleas)."""
import bpy


def build(rng, lk):
    nt = bpy.context.scene.world.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
    luz = out.inputs["Surface"].links[0].from_socket
    lp, bg, mix = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeBackground"), nt.nodes.new("ShaderNodeMixShader")
    bg.inputs["Color"].default_value = (0, 0, 0, 1)
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
    nt.links.new(luz, mix.inputs[1])
    nt.links.new(bg.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
