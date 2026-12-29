# Tools considered

Checked on 28 December 2026 through GitHub. For most projects I read the listing, licence, activity and release data, not the code. The HomeSpec README was read in full. None of them were archived.

| Project | Licence | State on that date | Decision |
|---|---|---|---|
| [HomeSpec](https://github.com/maccman/homespec) | MIT | 3 stars, last change 7 September 2026 | Used the idea, not the code. Its approach of one written specification that compiles to every output is right for this job, but the project is very young, so the compiler here is my own. |
| [IfcOpenShell and Bonsai](https://github.com/IfcOpenShell/IfcOpenShell) | LGPL-3.0 or later | Active | **Used.** IfcOpenShell writes and tests the IFC4 file. Bonsai was not needed; an architect can use it to open the file inside Blender. |
| [That Open Engine](https://github.com/ThatOpen/engine_components) | MIT | 3.6.1, active | Not used. It is built for reading IFC in a browser. This app needs baked light and furniture that IFC does not carry well. |
| [BIMCraft](https://github.com/IPedrax/BIMCraft) | Apache-2.0 | 1,568 stars | Not used. It would have been a second editor beside the source model, with two versions of the truth. |
| [Three.js House Builder](https://github.com/ch-bas/threejs-sims-house-builder) | MIT | 172 stars | Not used. Its game-like furnishing is what the brief asked to avoid. |
| [Three.js](https://github.com/mrdoob/three.js) | MIT | 0.188.0, active | **Used** for the app, with three-mesh-bvh for walking and collision. |
| [Poly Haven](https://polyhaven.com) | Assets CC0, Blender add-on GPL-3.0 | Active | **Assets used** for materials and some furniture. The add-on was not needed. |
| [OpeningDesign](https://github.com/OpeningDesign) | Varies by project | Active | Looked at as an example of open architectural practice. Nothing was copied. |
| [Blender](https://www.blender.org) | GPL | 5.3.1 | **Used** for the full model, the rendered views and the baked light. |

## How it fits together

```
model/residence.py          the design, in one editable file
        |
model/compile.py            checks it and works out areas, sun hours and daylight
        |
output/data/house.json      shared by everything below
        |
        +-- model/drawings.py        PDF set, DXF, SVG plans
        +-- model/ifc_export.py      IFC4
        +-- model/make_docs.py       design report
        +-- model/blender_build.py   .blend, GLB, baked daylight and lamp light
        |        +-- model/render.py    28 views
        +-- tools/build_app.py       the browser app
```
