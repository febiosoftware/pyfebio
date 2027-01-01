from pathlib import Path

import pytest
from meshferry import Mesh
from pydantic import ValidationError

import pyfebio as feb

NODE_STRINGS = (
    "-1.0,-1.0,-1.0",
    "1.0,-1.0,-1.0",
    "1.0,1.0,-1.0",
    "-1.0,1.0,-1.0",
    "-1.0,-1.0,1.0",
    "1.0,-1.0,1.0",
    "1.0,1.0,1.0",
    "-1.0,1.0,1.0",
    "0.0,0.0,2.0",
)

TET4_ELEMENT_STRINGS = ("1,2,3,5",)
PENTA6_ELEMENT_STRINGS = ("1,2,3,4,5,8",)
HEX8_ELEMENT_STRINGS = ("1,2,3,4,5,6,7,8",)

TRI3_ELEMENT_STRINGS = ("1,2,3",)
QUAD4_ELEMENT_STRINGS = ("1,2,3,4",)


def test_node_definition():
    _ = feb.mesh.Node(id=1, text=NODE_STRINGS[0])
    with pytest.raises(ValidationError):
        _ = feb.mesh.Node(id=1, text=("1.,2.,3.,4."))


def test_bad_node_append():
    mesh_obj = feb.mesh.Mesh(nodes=[feb.mesh.Nodes(all_nodes=[feb.mesh.Node(id=1, text=NODE_STRINGS[0])])])
    with pytest.raises(ValidationError):
        mesh_obj.add_node_domain(feb.mesh.Nodes(all_nodes=[feb.mesh.Node(id=1, text="1.0")]))


def test_nodes_definition():
    nodes = feb.mesh.Nodes(name="Nodes1")
    for i, n in enumerate(NODE_STRINGS):
        nodes.add_node(feb.mesh.Node(id=i, text=n))


def test_tet4_element_definition():
    _ = feb.mesh.Tet4Element(id=1, text=TET4_ELEMENT_STRINGS[0])
    with pytest.raises(ValidationError):
        _ = feb.mesh.Tet4Element(id=1, text=HEX8_ELEMENT_STRINGS[0])


def test_penta6_element_definition():
    _ = feb.mesh.Penta6Element(id=1, text=PENTA6_ELEMENT_STRINGS[0])
    with pytest.raises(ValidationError):
        _ = feb.mesh.Penta6Element(id=1, text=HEX8_ELEMENT_STRINGS[0])


def test_hex8_element_definition():
    _ = feb.mesh.Hex8Element(id=1, text=HEX8_ELEMENT_STRINGS[0])
    with pytest.raises(ValidationError):
        _ = feb.mesh.Hex8Element(id=1, text=TET4_ELEMENT_STRINGS[0])


def test_tri3_element_definition():
    _ = feb.mesh.Tri3Element(id=1, text=TRI3_ELEMENT_STRINGS[0])
    with pytest.raises(ValidationError):
        _ = feb.mesh.Tri3Element(id=1, text=HEX8_ELEMENT_STRINGS[0])


def test_quad4_element_definition():
    _ = feb.mesh.Quad4Element(id=1, text=QUAD4_ELEMENT_STRINGS[0])
    with pytest.raises(ValidationError):
        _ = feb.mesh.Quad4Element(id=1, text=HEX8_ELEMENT_STRINGS[0])


def test_translate_tet4_mesh(tet4_meshferry: Mesh):
    mesh = feb.mesh.translate_meshferry(tet4_meshferry)
    assert mesh.nodes
    assert mesh.elements


def test_translate_tet10_mesh(tet10_meshferry: Mesh):
    mesh = feb.mesh.translate_meshferry(tet10_meshferry)
    assert mesh.nodes
    assert mesh.elements


def test_translate_hex8_mesh(hex8_meshferry: Mesh):
    mesh = feb.mesh.translate_meshferry(hex8_meshferry)
    assert mesh.nodes
    assert mesh.elements


def test_translate_hex20_mesh(hex20_meshferry: Mesh):
    mesh = feb.mesh.translate_meshferry(hex20_meshferry)
    assert mesh.nodes
    assert mesh.elements


def test_translate_hex27_mesh(hex27_meshferry: Mesh):
    mesh = feb.mesh.translate_meshferry(hex27_meshferry)
    assert mesh.nodes
    assert mesh.elements


def test_translate_other_formats(hex8_meshferry: Mesh, tmp_path):
    """Meshes read with meshferry from MED and STL translate like the Gmsh original."""
    import meshferry.med
    import meshferry.stl

    med = tmp_path.joinpath("hex8.med")
    meshferry.med.write(med, hex8_meshferry)
    original = feb.mesh.translate_meshferry(hex8_meshferry)
    from_med = feb.mesh.translate_meshferry(meshferry.med.read(med))
    assert [e.name for e in from_med.elements] == [e.name for e in original.elements]
    assert sorted(s.name for s in from_med.surfaces) == sorted(s.name for s in original.surfaces)

    stl = tmp_path.joinpath("top.stl")
    quads = next(b for b in hex8_meshferry.blocks if b.type == "quad4")
    surface = meshferry.Mesh(hex8_meshferry.points, [meshferry.CellBlock("tri3", quads.cells[:, [0, 1, 2]])])
    meshferry.stl.write(stl, surface)
    shell = feb.mesh.translate_meshferry(meshferry.stl.read(stl))
    assert len(shell.elements) == 1
    assert shell.elements[0].type == "tri3"


def test_hex27_elements_have_positive_volume(hex27_febmesh: feb.mesh.Mesh):
    """FEBio's hex27 node order: the first eight nodes form a right-handed hex8."""
    import numpy as np

    coords = np.array([[float(v) for v in node.text.split(",")] for node in hex27_febmesh.nodes[0].all_nodes])
    for part in hex27_febmesh.elements:
        for element in part.all_elements:
            ids = np.array([int(v) for v in element.text.split(",")]) - 1
            c = coords[ids[:8]]
            assert np.linalg.det(np.stack([c[1] - c[0], c[3] - c[0], c[4] - c[0]])) > 0


def test_translate_meshio_is_deprecated_and_matches():
    """The meshio shim gives the same mesh as reading the file with meshferry."""
    meshio = pytest.importorskip("meshio")
    import meshferry.gmsh

    gmsh_dir = Path(__file__).parent.joinpath("../../assets/gmsh")
    for name in ("hex20_contact.msh", "tet4_contact.msh"):
        with pytest.warns(DeprecationWarning):
            old = feb.mesh.translate_meshio(meshio.gmsh.read(gmsh_dir / name), node_sets_from_surfaces=True)
        new = feb.mesh.translate_meshferry(meshferry.gmsh.read(gmsh_dir / name), node_sets_from_surfaces=True)
        assert old.to_xml() == new.to_xml()
