from pathlib import Path

from pyfebio import xplt


def test_read_xplt(tmp_path):
    xplt.to_hdf5(Path(__file__).parent.joinpath("../../assets/elastic_hex20.xplt").as_posix(), tmp_path / "elastic_hex20.hdf5")


def test_read_xplt_unnamed_domains(rigid_body_febmesh, tmp_path):
    """
    FEBio names only solid domains in the plot file. Discrete and shell domains do not have
    names. We are using the names as keys in our data dictionary, and thus things were breaking for discrete
    and shell domains. Their header's id is their material's id, so they now take the material's name
    from the plot file's parts section (or domain<id> without one).
    """
    import h5py

    import pyfebio as feb

    model = feb.model.Model(mesh_=rigid_body_febmesh)
    body_a, body_b = (element.name for element in model.mesh_.elements)
    model.material_.add_material(feb.material.RigidBody(name=body_b))  # material 1 -> second domain
    model.material_.add_material(feb.material.NeoHookean(name=body_a))  # material 2 -> first domain
    for name in (body_a, body_b):
        model.meshdomains_.add_solid_domain(feb.meshdomains.SolidDomain(name=name, mat=name))
    model.mesh_.add_node_set(feb.mesh.NodeSet(name="base", text="1,2,3,4"))
    model.boundary_.add_bc(feb.boundary.BCZeroDisplacement(node_set="base", x_dof=1, y_dof=1, z_dof=1))
    model.rigid_.add_rigid_bc(feb.rigid.RigidFixed(rb=body_b, Rx_dof=1, Ry_dof=1, Ru_dof=1, Rv_dof=1, Rw_dof=1))
    model.rigid_.add_rigid_bc(feb.rigid.RigidPrescribed(rb=body_b, dof="z", value=feb.rigid.Value(lc=1, text=1.0)))
    model.loaddata_.add_load_curve(feb.loaddata.LoadCurve(id=1, points=feb.loaddata.CurvePoints(points=["0.0,0.0", "1.0,0.5"])))
    springs = [feb.mesh.DiscreteElement(text=f"{a},{a + 4}") for a in (5, 6, 7, 8)]  # body_a top to body_b bottom
    model.mesh_.add_discrete_set(feb.mesh.DiscreteSet(name="spring", elements=springs))
    model.discrete_.add_discrete_material(feb.discrete.Spring(id=1, name="spring"))
    model.discrete_.add_discrete_element(feb.discrete.DiscreteEntry(dmat=1, discrete_set="spring"))
    plot_vars = ("displacement", "stress", "discrete element force")
    model.output_.add_plotfile(feb.output.OutputPlotfile(all_vars=[feb.output.Var(type=v) for v in plot_vars]))
    model_path = tmp_path / "unnamed_domains.feb"
    model.save(model_path)
    assert feb.model.run_model(model_path, silent=True) == 0

    xplt.to_hdf5(model_path.with_suffix(".xplt").as_posix(), tmp_path / "unnamed_domains.hdf5")
    with h5py.File(tmp_path / "unnamed_domains.hdf5") as f:
        names = set(f["meshes/0/domains"])
        assert {body_a, body_b} <= names
        assert names == {body_a, body_b, "spring"}  # the discrete domain has its material's name
        assert int(f["meshes/0/domains/spring"].attrs["id"][0]) == 3
        last = f["states"][max(f["states"], key=int)]
        # Only the deformable body has stress, and it must be filed under its own name.
        assert set(last["element_data/stress"]) == {body_a}
        assert set(last["element_data/discrete element force"]) == {"spring"}
        assert last["element_data/discrete element force/spring"].shape == (4, 3)


def test_read_xplt_large_surface(tmp_path):
    """
    A surface's face list should have been a dataset, not an attribute as before:
    HDF5 attributes are limited to 64 KiB, which a surface of a few thousand faces exceeds.
    """
    import h5py
    import numpy as np

    import pyfebio as feb

    n = 60  # 60 x 60 = 3600 quad faces on top of a one-element-thick plate
    xs = np.linspace(0.0, 1.0, n + 1)
    grid = np.array([[x, y] for y in xs for x in xs])
    points = np.vstack([np.column_stack([grid, np.zeros(len(grid))]), np.column_stack([grid, np.full(len(grid), 0.1)])])
    layer = (n + 1) ** 2
    corners = np.array(
        [
            [j * (n + 1) + i + 1, j * (n + 1) + i + 2, (j + 1) * (n + 1) + i + 2, (j + 1) * (n + 1) + i + 1]
            for j in range(n)
            for i in range(n)
        ]
    )
    hexes = np.hstack([corners, corners + layer])
    model = feb.model.Model()
    model.mesh_.add_node_domain(feb.mesh.numpy_to_nodes(points, name="plate"))
    model.mesh_.add_element_domain(feb.mesh.numpy_to_elements(hexes, "hex8", name="plate"))
    model.mesh_.add_surface(feb.mesh.Surface(name="top", all_quad4=feb.mesh.numpy_to_surface_list(corners + layer, "quad4")))  # ty: ignore[invalid-argument-type]
    model.mesh_.add_node_set(feb.mesh.NodeSet(name="bottom", text=",".join(map(str, np.unique(corners)))))
    model.material_.add_material(feb.material.NeoHookean(name="plate"))
    model.meshdomains_.add_solid_domain(feb.meshdomains.SolidDomain(name="plate", mat="plate"))
    model.boundary_.add_bc(feb.boundary.BCZeroDisplacement(node_set="bottom", x_dof=1, y_dof=1, z_dof=1))
    model.loaddata_.add_load_curve(feb.loaddata.LoadCurve(id=1, points=feb.loaddata.CurvePoints(points=["0.0,0.0", "1.0,1.0"])))
    model.loads_.add_surface_load(feb.loads.PressureLoad(surface="top", pressure=feb.loads.Scale(lc=1, text=0.01)))
    model.output_.add_plotfile(feb.output.OutputPlotfile(all_vars=[feb.output.Var(type="displacement")]))
    model_path = tmp_path / "large_surface.feb"
    model.save(model_path)
    assert feb.model.run_model(model_path, silent=True) == 0

    xplt.to_hdf5(model_path.with_suffix(".xplt").as_posix(), tmp_path / "large_surface.hdf5")
    with h5py.File(tmp_path / "large_surface.hdf5") as f:
        assert len(f["meshes/0/surfaces/top"]) == n * n


def _rigid_bodies(febmesh):
    """bodyA fixed, bodyB above it; both rigid, with their center of mass between them."""
    import pyfebio as feb

    model = feb.model.Model(mesh_=febmesh.model_copy(deep=True))
    for i, element in enumerate(model.mesh_.elements):
        model.material_.add_material(feb.material.RigidBody(id=i + 1, name=element.name, center_of_mass="1.0,0.5,4.5"))
        model.meshdomains_.add_solid_domain(feb.meshdomains.SolidDomain(name=element.name, mat=element.name))
    model.rigid_.add_rigid_bc(feb.rigid.RigidFixed(rb="bodyA", Rx_dof=1, Ry_dof=1, Rz_dof=1, Ru_dof=1, Rv_dof=1, Rw_dof=1))
    model.control_.time_steps = 10
    model.control_.step_size = 0.1
    model.control_.time_stepper = None
    model.loaddata_.add_load_curve(feb.loaddata.LoadCurve(id=1, points=feb.loaddata.CurvePoints(points=["0.0,0.0", "1.0,1.0"])))
    return model


def _convert(model, path):
    import h5py

    import pyfebio as feb

    model.save(path)
    assert feb.model.run_model(path, silent=True) == 0
    xplt.to_hdf5(path.with_suffix(".xplt"), path.with_suffix(".hdf5"))
    return h5py.File(path.with_suffix(".hdf5"))


def test_read_xplt_rigid_body_and_spring(rigid_body_febmesh, tmp_path):
    """
    Rigid bodies are "point objects" and springs "line objects" in the plot file: their pose and
    variables (forces, ...) are not in the node, element or surface data.
    """
    import numpy as np

    import pyfebio as feb

    model = _rigid_bodies(rigid_body_febmesh)
    model.rigid_.add_rigid_bc(feb.rigid.RigidFixed(rb="bodyB", Rx_dof=1, Ry_dof=1, Ru_dof=1, Rv_dof=1, Rw_dof=1))
    model.rigid_.add_rigid_bc(feb.rigid.RigidPrescribed(rb="bodyB", dof="z", value=feb.rigid.Value(lc=1, text=0.5)))
    spring = {"k": 2.0, "insertion_a": "1.0,0.5,4.0", "insertion_b": "1.0,0.5,5.0", "free_length": 1.0}
    # the second spring has the name of a body: it must not overwrite it
    for name in ("spring", "bodyB"):
        model.rigid_.add_rigid_connector(feb.rigid.RigidSpring(name=name, body_a="bodyA", body_b="bodyB", **spring))  # ty: ignore[invalid-argument-type]
    with _convert(model, tmp_path / "spring.feb") as f:
        objects = f["meshes/0/objects"]
        assert set(objects) == {"bodyA", "bodyB", "spring", "bodyB_line2"}
        assert {n: objects[n].attrs["kind"] for n in objects} == {
            "bodyA": "point",
            "bodyB": "point",
            "spring": "line",
            "bodyB_line2": "line",
        }
        np.testing.assert_allclose(objects["bodyB"].attrs["pos"], [1.0, 0.5, 4.5])
        assert {"Position", "Force", "Moment"} <= set(objects["bodyB"].attrs["variables"])

        assert len(f["states"]) == 11
        for state in f["states"].values():
            time = state.attrs["time"][0]
            assert set(state["objects"]) == set(objects)
            np.testing.assert_allclose(state["objects/bodyB/pos"], [1.0, 0.5, 4.5 + 0.5 * time], atol=1e-5)
            np.testing.assert_allclose(state["objects/bodyB/rot"], [0.0, 0.0, 0.0, 1.0], atol=1e-6)
            np.testing.assert_allclose(state["object_data/Position/bodyB"], [[1.0, 0.5, 4.5 + 0.5 * time]], atol=1e-5)
            assert state["objects/spring/coords"].shape == (6,)
        # both springs are 0.5 longer than at rest
        last = f["states/10/object_data/Reaction force (GCS)"]
        for name in ("spring", "bodyB_line2"):
            np.testing.assert_allclose(np.abs(last[name]), [[0.0, 0.0, 1.0]], atol=1e-4)


def test_read_xplt_joint(rigid_body_febmesh, tmp_path):
    """A joint is a point object with its own variables; a body's orientation is a quaternion (x, y, z, w)."""
    import numpy as np

    import pyfebio as feb

    model = _rigid_bodies(rigid_body_febmesh)
    joint = feb.rigid.RigidCylindricalJoint(
        name="joint",
        body_a="bodyA",
        body_b="bodyB",
        joint_origin="1.0,0.5,4.5",
        joint_axis="1.0,0.0,0.0",
        transverse_axis="0.0,1.0,0.0",
        prescribed_translation=1,
        prescribed_rotation=1,
        rotation=feb.rigid.Value(lc=1, text=0.5),
        translation=feb.rigid.Value(lc=1, text=3.0),
    )
    model.rigid_.add_rigid_connector(joint)
    with _convert(model, tmp_path / "joint.feb") as f:
        assert set(f["meshes/0/objects"]) == {"bodyA", "bodyB", "joint"}
        last = f["states/10"]
        rot = last["objects/bodyB/rot"][()]
        np.testing.assert_allclose(np.abs(rot), [np.sin(0.25), 0.0, 0.0, np.cos(0.25)], atol=0.02)
        np.testing.assert_allclose(np.abs(last["objects/bodyB/pos"][()] - [1.0, 0.5, 4.5]), [3.0, 0.0, 0.0], atol=0.2)
        assert last["object_data/Relative translation (LCS)/joint"].shape == (1, 3)
        assert "bodyA" not in last["object_data/Relative translation (LCS)"]
