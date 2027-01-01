import warnings
from collections.abc import Sequence
from io import StringIO
from typing import Any, Literal, cast

import meshferry
import numpy as np
from meshferry.node_order import reorder
from pydantic import Field, model_validator
from pydantic_xml import BaseXmlModel, attr, element

from ._types import (
    StringFloatVec3,
    StringUIntVec,
    StringUIntVec2,
    StringUIntVec3,
    StringUIntVec4,
    StringUIntVec5,
    StringUIntVec6,
    StringUIntVec8,
    StringUIntVec9,
    StringUIntVec10,
    StringUIntVec15,
    StringUIntVec20,
    StringUIntVec27,
)

SolidFEBioElementType = Literal["tet4", "tet10", "tet15", "hex8", "hex20", "hex27", "penta6", "penta15", "pyra5"]
ShellFEBioElementType = Literal["tri3", "tri6", "quad4", "quad8", "quad9", "q4ans", "q4eas"]
BeamFEBioElementType = Literal["line2", "line3"]


class Node(BaseXmlModel, tag="node", validate_assignment=True):
    text: StringFloatVec3 = Field(default="0.0,0.0,0.0")
    id: int = attr()


class Nodes(BaseXmlModel, validate_assignment=True):
    name: str = attr(default="")
    all_nodes: list[Node] = element(tag="node", default=[])

    def add_node(self, new_node: Node):
        assert isinstance(new_node, Node), "new_node must be an instance of Node"
        self.all_nodes.append(new_node)


class Tet4Element(BaseXmlModel, tag="elem", validate_assignment=True):
    text: StringUIntVec4 = Field(default="1,2,3,4")
    id: int = attr()


class Tet10Element(BaseXmlModel, tag="elem", validate_assignment=True):
    text: StringUIntVec10 = Field(default="1,2,3,4,5,6,7,8,9,10")
    id: int = attr()


class Tet15Element(BaseXmlModel, tag="elem", validate_assignment=True):
    text: StringUIntVec15 = Field(default="1,2,3,4,5,6,7,8,9,10,11,12,13,14,15")
    id: int = attr()


class Hex8Element(BaseXmlModel, tag="elem", validate_assignment=True):
    text: StringUIntVec8 = Field(default="1,2,3,4,5,6,7,8")
    id: int = attr()


class Hex20Element(BaseXmlModel, tag="elem", validate_assignment=True):
    text: StringUIntVec20 = Field(default="1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20")
    id: int = attr()


class Hex27Element(BaseXmlModel, tag="elem", validate_assignment=True):
    text: StringUIntVec27 = Field(default="1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27")
    id: int = attr()


class Penta6Element(BaseXmlModel, tag="elem", validate_assignment=True):
    text: StringUIntVec6 = Field(default="1,2,3,4,5,6")
    id: int = attr()


class Penta15Element(BaseXmlModel, tag="elem", validate_assignment=True):
    text: StringUIntVec15 = Field(default="1,2,3,4,5,6,7,8,9,10,11,12,13,14,15")
    id: int = attr()


class Pyra5Element(BaseXmlModel, tag="elem", validate_assignment=True):
    text: StringUIntVec5 = Field(default="1,2,3,4,5")
    id: int = attr()


class Tri3Element(BaseXmlModel, tag="elem", validate_assignment=True):
    text: StringUIntVec3 = Field(default="1,2,3")
    id: int = attr()


class Tri6Element(BaseXmlModel, tag="elem", validate_assignment=True):
    text: StringUIntVec6 = Field(default="1,2,3,4,5,6")
    id: int = attr()


class Quad4Element(BaseXmlModel, tag="elem", validate_assignment=True):
    text: StringUIntVec4 = Field(default="1,2,3,4")
    id: int = attr()


class Quad8Element(BaseXmlModel, tag="elem", validate_assignment=True):
    text: StringUIntVec8 = Field(default="1,2,3,4,5,6,7,8")
    id: int = attr()


class Quad9Element(BaseXmlModel, tag="elem", validate_assignment=True):
    text: StringUIntVec9 = Field(default="1,2,3,4,5,6,7,8,9")
    id: int = attr()


class Line2Element(BaseXmlModel, tag="elem", validate_assignment=True):
    text: StringUIntVec2 = Field(default="1,2")
    id: int = attr()


class Line3Element(BaseXmlModel, tag="elem", validate_assignment=True):
    text: StringUIntVec3 = Field(default="1,2,3")
    id: int = attr()


ElementType = (
    Tet4Element
    | Tet10Element
    | Tet15Element
    | Hex8Element
    | Hex20Element
    | Hex27Element
    | Penta6Element
    | Penta15Element
    | Pyra5Element
    | Tri3Element
    | Tri6Element
    | Quad4Element
    | Quad8Element
    | Quad9Element
    | Line2Element
    | Line3Element
)

SolidElementType = (
    Tet4Element | Tet10Element | Tet15Element | Hex8Element | Hex20Element | Hex27Element | Penta6Element | Penta15Element | Pyra5Element
)
ShellElementType = Tri3Element | Tri6Element | Quad4Element | Quad8Element | Quad9Element
BeamElementType = Line2Element | Line3Element


ELEMENT_CLASS_MAP: dict[str, type[ElementType]] = {
    "tet4": Tet4Element,
    "tet10": Tet10Element,
    "tet15": Tet15Element,
    "hex8": Hex8Element,
    "hex20": Hex20Element,
    "hex27": Hex27Element,
    "tri3": Tri3Element,
    "tri6": Tri6Element,
    "penta6": Penta6Element,
    "penta15": Penta15Element,
    "pyra5": Pyra5Element,
    "quad4": Quad4Element,
    "q4ans": Quad4Element,
    "q4eas": Quad4Element,
    "quad8": Quad8Element,
    "quad9": Quad9Element,
    "line2": Line2Element,
    "line3": Line3Element,
}
SHELL_ELEMENT_CLASS_MAP: dict[str, type[ShellElementType]] = {
    "tri3": Tri3Element,
    "tri6": Tri6Element,
    "quad4": Quad4Element,
    "q4ans": Quad4Element,
    "q4eas": Quad4Element,
    "quad8": Quad8Element,
    "quad9": Quad9Element,
}


class Elements(BaseXmlModel, tag="elements", validate_assignment=True):
    name: str = attr(default="Part")
    type: SolidFEBioElementType | ShellFEBioElementType | BeamFEBioElementType = attr(default="hex8")
    all_elements: list[ElementType] = element(default=[], tag="elem")

    def add_element(self, new_element: ElementType):
        self.all_elements.append(new_element)

    @model_validator(mode="after")
    def validate_elements(self):
        if not all(isinstance(elm, ELEMENT_CLASS_MAP[self.type]) for elm in self.all_elements):
            raise ValueError(f"All elements must be of type: {self.type}")
        return self


class PartList(BaseXmlModel, tag="PartList", validate_assignment=True):
    name: str = attr(default="allParts")
    text: str = ""

    def add_part(self, new_part: str):
        self.text = f"{self.text},{new_part}"


class ElementSet(BaseXmlModel, tag="ElementSet", validate_assignment=True):
    name: str = attr(default="")
    text: StringUIntVec

    def add_element(self, new_element_id: int):
        self.text = f"{self.text},{new_element_id}"


class NodeSet(BaseXmlModel, tag="NodeSet", validate_assignment=True):
    name: str = attr(default="")
    text: StringUIntVec

    def add_node(self, new_node_id: int):
        self.text = f"{self.text},{new_node_id}"


class Surface(BaseXmlModel, tag="Surface", validate_assignment=True):
    name: str = attr(default="")
    all_tri3: list[Tri3Element] = element(default=[], tag="tri3")
    all_tri6: list[Tri6Element] = element(default=[], tag="tri6")
    all_quad4: list[Quad4Element] = element(default=[], tag="quad4")
    all_quad8: list[Quad8Element] = element(default=[], tag="quad8")
    all_quad9: list[Quad9Element] = element(default=[], tag="quad9")

    def add_tri3(self, new_tri: Tri3Element):
        self.all_tri3.append(new_tri)

    def add_tri6(self, new_tri: Tri6Element):
        self.all_tri6.append(new_tri)

    def add_quad4(self, new_quad: Quad4Element):
        self.all_quad4.append(new_quad)

    def add_quad8(self, new_quad: Quad8Element):
        self.all_quad8.append(new_quad)

    def add_quad9(self, new_quad: Quad9Element):
        self.all_quad9.append(new_quad)


class Edge(BaseXmlModel, tag="Edge", validate_assignment=True):
    name: str = attr(default="")
    all_line2: list[Line2Element] = element(default=[], tag="line2")
    all_line3: list[Line3Element] = element(default=[], tag="line3")

    def add_line2(self, new_line2: Line2Element):
        self.all_line2.append(new_line2)

    def add_line3(self, new_line3: Line3Element):
        self.all_line3.append(new_line3)


class SurfacePair(BaseXmlModel, tag="SurfacePair", validate_assignment=True):
    name: str = attr(default="")
    primary: str = element()
    secondary: str = element()


class DiscreteElement(BaseXmlModel, tag="delem", validate_assignment=True):
    text: StringUIntVec2


class DiscreteSet(BaseXmlModel, tag="DiscreteSet", validate_assignment=True):
    name: str = attr(default="")
    elements: list[DiscreteElement] = element(default=[])

    def add_element(self, new_element: DiscreteElement):
        self.elements.append(new_element)


class Mesh(BaseXmlModel, validate_assignment=True):
    nodes: list[Nodes] = element(default=[], tag="Nodes")
    elements: list[Elements] = element(default=[], tag="Elements")
    part_lists: list[PartList] = element(default=[], tag="PartList")
    surfaces: list[Surface] = element(default=[], tag="Surface")
    edges: list[Edge] = element(default=[], tag="Edge")
    element_sets: list[ElementSet] = element(default=[], tag="ElementSet")
    node_sets: list[NodeSet] = element(default=[], tag="NodeSet")
    discrete_sets: list[DiscreteSet] = element(default=[], tag="DiscreteSet")
    surface_pairs: list[SurfacePair] = element(default=[], tag="SurfacePair")

    def add_node_domain(self, new_node_domain: Nodes):
        if not new_node_domain.name:
            new_node_domain.name = f"Part{len(self.nodes) + 1}"
        assert isinstance(new_node_domain, Nodes), "new_node_domain must be an instance of Nodes"
        self.nodes.append(new_node_domain)

    def add_element_domain(self, new_element_domain: Elements):
        if new_element_domain.name == "Part":
            new_element_domain.name = f"Part{len(self.elements) + 1}"
        assert isinstance(new_element_domain, Elements), "new_element_domain must be an instance of Elements"
        self.elements.append(new_element_domain)

    def add_surface(self, new_surface: Surface):
        if not new_surface.name:
            new_surface.name = f"Surface{len(self.surfaces) + 1}"
        assert isinstance(new_surface, Surface), "new_surface must be an instance of Surface"
        self.surfaces.append(new_surface)

    def add_edge(self, new_edge: Edge):
        if not new_edge.name:
            new_edge.name = f"Edge{len(self.edges) + 1}"
        assert isinstance(new_edge, Edge), "new_edge must be an instance of Edge"
        self.edges.append(new_edge)

    def add_element_set(self, new_element_set: ElementSet):
        if not new_element_set.name:
            new_element_set.name = f"ElementSet{len(self.element_sets) + 1}"
        assert isinstance(new_element_set, ElementSet), "new_element_set must be an instance of ElementSet"
        self.element_sets.append(new_element_set)

    def add_node_set(self, new_node_set: NodeSet):
        if not new_node_set.name:
            new_node_set.name = f"NodeSet{len(self.node_sets) + 1}"
        assert isinstance(new_node_set, NodeSet), "new_node_set must be an instance of NodeSet"
        self.node_sets.append(new_node_set)

    def add_discrete_set(self, new_discrete_set: DiscreteSet):
        if not new_discrete_set.name:
            new_discrete_set.name = f"DiscreteSet{len(self.discrete_sets) + 1}"
        assert isinstance(new_discrete_set, DiscreteSet), "new_discrete_set must be an instance of DiscreteSet"
        self.discrete_sets.append(new_discrete_set)

    def add_surface_pair(self, new_surface_pair: SurfacePair):
        if not new_surface_pair.name:
            new_surface_pair.name = f"SurfacePair{len(self.surface_pairs) + 1}"
        assert isinstance(new_surface_pair, SurfacePair), "new_surface_pair must be an instance of SurfacePair"
        self.surface_pairs.append(new_surface_pair)

    def add_part_list(self, new_part_list: PartList):
        if not new_part_list.name:
            new_part_list.name = f"PartList{len(self.part_lists) + 1}"
        assert isinstance(new_part_list, PartList), "new_part_list must be an instance of PartList"
        self.part_lists.append(new_part_list)


ELEMENT_MAP: dict[str, SolidFEBioElementType | ShellFEBioElementType | BeamFEBioElementType] = {
    "tetra": "tet4",
    "tetra10": "tet10",
    "hexahedron": "hex8",
    "hexahedron20": "hex20",
    "hexahedron27": "hex27",
    "triangle": "tri3",
    "triangle6": "tri6",
    "quad": "quad4",
    "quad8": "quad8",
    "quad9": "quad9",
    "line2": "line2",
    "line3": "line3",
}


def _numpy_to_string_array(arr: np.ndarray, fmt: str) -> list[str]:
    """
    Using np.savetxt with a StringIO buffer is ~4X faster than using [",".join(map(str, row)) for row in arr]
    """

    buffer = StringIO()
    np.savetxt(buffer, arr, delimiter=",", fmt=fmt)
    _ = buffer.seek(0)
    return buffer.read().splitlines()


def numpy_to_nodes(nodes: np.ndarray, name: str = "Part", offset: int = 0) -> Nodes:
    if nodes.ndim == 1:
        nodes = nodes.reshape(1, 3)
    str_array = _numpy_to_string_array(nodes, fmt="%e")
    return Nodes(name=name, all_nodes=[Node(id=i + offset + 1, text=line) for i, line in enumerate(str_array)])


def numpy_to_elements(
    elements: np.ndarray,
    element_type: SolidFEBioElementType | ShellFEBioElementType | BeamFEBioElementType,
    name: str = "Part",
    offset: int = 0,
) -> Elements:
    if elements.ndim == 1:
        elements = elements.reshape(1, elements.size)
    str_array = _numpy_to_string_array(elements, fmt="%d")
    elem_class = ELEMENT_CLASS_MAP[element_type]
    return Elements(
        name=name, type=element_type, all_elements=[elem_class(id=i + offset + 1, text=line) for i, line in enumerate(str_array)]
    )


def numpy_to_surface_list(
    facets: np.ndarray,
    element_type: ShellFEBioElementType,
    offset: int = 0,
) -> list[ShellElementType]:
    str_array = _numpy_to_string_array(facets, fmt="%d")
    elem_class = SHELL_ELEMENT_CLASS_MAP[element_type]
    return [elem_class(id=i + offset + 1, text=line) for i, line in enumerate(str_array)]


EXCLUDE_SET_STR = ("gmsh:bounding_entities",)


def translate_meshferry(
    meshobj: meshferry.Mesh,
    nodeoffset: int = 0,
    elementoffset: int = 0,
    surfaceoffset: int = 0,
    shell_sets: list[str] | None = None,
    elements_name: str | None = None,
    nodes_name: str | None = None,
    node_sets_from_surfaces: bool = False,
) -> Mesh:
    """Translate a `meshferry.Mesh` to a pyfebio Mesh.

    Read the mesh with meshferry from any format it supports (Gmsh, VTU, Abaqus .inp, MED,
    STL/PLY/OBJ/VTP), e.g. ``meshferry.gmsh.read("part.msh")``. meshferry gives element
    connectivity in FEBio node order, so elements are written as they are.

    - Nodes: one **Nodes** domain named `nodes_name` (default "Part"), ids from
      `nodeoffset` + 1.
    - Point sets (Gmsh physical points, Abaqus NSET, MED node groups) become
      **NodeSet** objects.
    - A mesh without solid (3D) cells and without `shell_sets` gets one **Elements** part
      per cell block, named `elements_name` or ``<type>_<block number>``.
    - Each named cell set becomes, per cell type in it (``<set>_<type>`` if it holds
      several types): an **Elements** part for 3D cells, for 2D cells with a node off the
      solids, and for sets named in `shell_sets`; otherwise (2D cells on the solids' nodes)
      a **Surface**, plus a **NodeSet** of its nodes if `node_sets_from_surfaces`.
    - Element ids count up from `elementoffset` + 1 across parts; each surface's facet ids
      start at `surfaceoffset` + 1.
    """
    names = [f"{block.type}_{i + 1}" for i, block in enumerate(meshobj.blocks)]
    return _translate(
        meshobj, names, nodeoffset, elementoffset, surfaceoffset, shell_sets, elements_name, nodes_name, node_sets_from_surfaces
    )


def _translate(
    meshobj: meshferry.Mesh,
    block_names: Sequence[str],
    nodeoffset: int,
    elementoffset: int,
    surfaceoffset: int,
    shell_sets: list[str] | None,
    elements_name: str | None,
    nodes_name: str | None,
    node_sets_from_surfaces: bool,
) -> Mesh:
    shell_sets = list(shell_sets or [])
    blocks = meshobj.blocks
    dim = [block.dimension for block in blocks]
    for i, block in enumerate(blocks):
        if dim[i] > 0 and block.type not in ELEMENT_CLASS_MAP:
            raise ValueError(f"cell type {block.type} is not supported by pyfebio")

    solid = [block.cells.ravel() for i, block in enumerate(blocks) if dim[i] == 3]
    solid_nodes = np.unique(np.concatenate(solid)) if solid else np.empty(0, np.int64)
    # A 2D cell is a shell element if any of its nodes is not on a solid; else a surface facet.
    off_solids = [np.any(~np.isin(block.cells, solid_nodes), axis=1) for block in blocks]

    febio_mesh = Mesh()
    points = meshobj.points
    if points.shape[1] == 2:
        points = np.column_stack([points, np.zeros(len(points))])
    febio_mesh.add_node_domain(numpy_to_nodes(nodes=points, name=nodes_name or "Part", offset=nodeoffset))

    for name, ids in meshobj.point_sets.items():
        node_ids = np.asarray(ids, dtype=np.int64) + 1 + nodeoffset
        febio_mesh.add_node_set(NodeSet(name=name, text=",".join(map(str, node_ids.tolist()))))

    num_elements = 0
    if not solid and not shell_sets:
        for i, block in enumerate(blocks):
            if dim[i] == 0:
                continue
            febio_mesh.add_element_domain(
                numpy_to_elements(
                    elements=block.cells + 1 + nodeoffset,
                    element_type=cast(SolidFEBioElementType | ShellFEBioElementType, block.type),
                    name=elements_name or block_names[i],
                    offset=num_elements + elementoffset,
                )
            )
            num_elements += len(block)

    for name, members in meshobj.cell_sets.items():
        if any(exclude in name.lower() for exclude in EXCLUDE_SET_STR):
            continue
        per_type: dict[str, list[int]] = {}
        for b in sorted(members):
            if dim[b] > 0:
                per_type.setdefault(blocks[b].type, []).append(b)
        for etype, block_ids in per_type.items():
            set_name = f"{name}_{etype}" if len(per_type) > 1 else name
            cells = np.concatenate([blocks[b].cells[np.asarray(members[b], dtype=np.int64)] for b in block_ids])
            if dim[block_ids[0]] == 2 and name not in shell_sets:
                make_element = bool(solid) and all(
                    off_solids[b][np.asarray(members[b], dtype=np.int64)].all() for b in block_ids
                )
            else:
                make_element = True
            if make_element:
                febio_mesh.add_element_domain(
                    numpy_to_elements(
                        elements=cells + 1 + nodeoffset,
                        element_type=cast(SolidFEBioElementType | ShellFEBioElementType, etype),
                        name=set_name,
                        offset=num_elements + elementoffset,
                    )
                )
                num_elements += len(cells)
            else:
                surface_object = Surface(name=set_name)
                facet_type = cast(ShellFEBioElementType, etype)
                facets = cells + 1 + nodeoffset
                getattr(surface_object, f"all_{facet_type}").extend(
                    numpy_to_surface_list(facets=facets, element_type=facet_type, offset=surfaceoffset)
                )
                if node_sets_from_surfaces:
                    node_set = ",".join(map(str, np.unique(facets).tolist()))
                    febio_mesh.add_node_set(NodeSet(name=set_name, text=node_set))
                febio_mesh.add_surface(surface_object)
    return febio_mesh


#: meshio cell type names -> meshferry (FEBio-style) names.
MESHIO_TYPES = {
    "vertex": "vertex",
    "line": "line2",
    "line3": "line3",
    "triangle": "tri3",
    "triangle6": "tri6",
    "quad": "quad4",
    "quad8": "quad8",
    "quad9": "quad9",
    "tetra": "tet4",
    "tetra10": "tet10",
    "pyramid": "pyra5",
    "wedge": "penta6",
    "wedge15": "penta15",
    "hexahedron": "hex8",
    "hexahedron20": "hex20",
    "hexahedron27": "hex27",
}


def meshio_to_meshferry(meshobj: Any) -> meshferry.Mesh:
    """Convert a `meshio.Mesh` (meshio keeps VTK node order) to a `meshferry.Mesh` (FEBio
    node order). meshio is not a dependency of pyfebio: this reads only the object's
    `points`, `cells`, `cell_sets` and `point_sets`, and the MED family tags meshio's MED
    reader stores (`cell_tags`, `point_tags`)."""
    blocks = []
    for block in meshobj.cells:
        if block.type not in MESHIO_TYPES:
            raise ValueError(f"meshio cell type {block.type!r} is not supported")
        name = MESHIO_TYPES[block.type]
        blocks.append(meshferry.CellBlock(name, reorder(np.asarray(block.data), name, "vtk")))
    cell_sets: dict[str, dict[int, np.ndarray]] = {}
    for name, per_block in meshobj.cell_sets.items():
        if any(exclude in name.lower() for exclude in EXCLUDE_SET_STR):
            continue  # meshio stores Gmsh entity tags here, not cell ids
        members = {i: np.asarray(ids, dtype=np.int64) for i, ids in enumerate(per_block) if ids is not None and len(ids)}
        if members:
            cell_sets[name] = members
    if not cell_sets and getattr(meshobj, "cell_tags", None):  # meshio's MED reader: families
        for i, tags in enumerate(meshobj.cell_data.get("cell_tags", [])):
            for tag, set_names in meshobj.cell_tags.items():
                ids = np.flatnonzero(np.asarray(tags) == tag)
                for set_name in set_names if len(ids) else []:
                    prev = cell_sets.setdefault(set_name, {}).get(i)
                    cell_sets[set_name][i] = ids if prev is None else np.union1d(prev, ids)
    point_sets = {name: np.asarray(ids, dtype=np.int64) for name, ids in meshobj.point_sets.items()}
    if getattr(meshobj, "point_tags", None) and "point_tags" in meshobj.point_data:
        for tag, set_names in meshobj.point_tags.items():
            ids = np.flatnonzero(np.asarray(meshobj.point_data["point_tags"]) == tag)
            prev = point_sets.get(set_names[0])
            point_sets[set_names[0]] = ids if prev is None else np.union1d(prev, ids)
    return meshferry.Mesh(np.asarray(meshobj.points), blocks, point_sets=point_sets, cell_sets=cell_sets)


def translate_meshio(
    meshobj: Any,
    nodeoffset: int = 0,
    elementoffset: int = 0,
    surfaceoffset: int = 0,
    shell_sets: list[str] | None = None,
    elements_name: str | None = None,
    nodes_name: str | None = None,
    node_sets_from_surfaces: bool = False,
) -> Mesh:
    """Deprecated: read the mesh with meshferry and use `translate_meshferry`.

    Kept so existing scripts run: converts the `meshio.Mesh` with `meshio_to_meshferry`
    (meshio itself is no longer a dependency of pyfebio) and translates that, naming
    per-block parts after meshio's cell types as before.
    """
    warnings.warn(
        "translate_meshio is deprecated: read the mesh with meshferry (e.g. meshferry.gmsh.read) and use translate_meshferry",
        DeprecationWarning,
        stacklevel=2,
    )
    names = [f"{block.type}_{i + 1}" for i, block in enumerate(meshobj.cells)]
    return _translate(
        meshio_to_meshferry(meshobj),
        names,
        nodeoffset,
        elementoffset,
        surfaceoffset,
        shell_sets,
        elements_name,
        nodes_name,
        node_sets_from_surfaces,
    )
