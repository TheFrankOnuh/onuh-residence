# The Onuh Residence

A concept design for a family home and ministry level in Winnipeg, with an interactive model, drawings, rendered views and one editable source file that everything is built from.

**This is a concept.** It is not permit-ready, no code or zoning compliance is claimed, and nothing here replaces an architect or engineer.

## Open it

**Online: https://thefrankonuh.github.io/onuh-residence/**

It works on a computer, tablet or phone. The first load is about 16 MB. Every push to `main` that changes `app/dist` updates it.

Offline, double-click `app/dist/index.html`. It opens in Chrome, Edge, Firefox or Safari with no installation and no internet. To put it on a tablet or a website, copy the whole `app/dist` folder.

| What you want | Where it is |
|---|---|
| Interactive house | `app/dist/index.html` |
| Drawing set, 17 A2 sheets | `output/drawings/Onuh-Residence-Drawing-Set.pdf` |
| CAD drawings (DXF, in millimetres) | `output/drawings/dxf/` |
| Rendered views | `output/renders/` |
| Design report | `docs/design-report.md` |
| Checks and unresolved problems | `docs/qa-report.md` |
| Tools considered and chosen | `docs/tool-evaluation.md` |
| Schedules for Excel | `output/schedules/` |
| BIM model, IFC4 | `output/ifc/onuh-residence.ifc` |
| Blender model | `output/blender/onuh-residence.blend` |
| Textured 3D model | `output/glb/onuh-residence.glb` |
| **The source model** | `model/residence.py` |

## Using the app

- **House.** Drag to turn, scroll or pinch to zoom, right-drag or two fingers to pan. Click any wall, window, door or piece of furniture for its details. The View tab has camera positions, floor selection, roof removal, the pulled-apart view, cuts and measuring.
- **Sun tab.** Choose a day and time, play a whole day, or compare 21 June with 21 December. The sun is calculated for Winnipeg. It is an illustration, not a validated daylight study.
- **Design tab.** Outside and inside finishes, kitchen, glass, window patterns, lights and furniture layouts.
- **Walk.** Drag to look, and use W A S D or the arrow keys to move. Hold Shift to hurry. On a tablet use the pad at the lower left. Doors open as you reach them. Choose a room in the Rooms tab to go straight there.
- **Plans, Images, Details.** All drawings with zoom, the rendered views, and the written information.

## Changing the design

Edit `model/residence.py`. All dimensions are in metres, x runs east, y runs north, and grade is 0. For example, the lot, the levels, every wall, window, door, room and piece of furniture is one line of that file. `NORTH_ROTATION` turns the sun if the real lot does not face the assumed way.

Then rebuild. In PowerShell, from this folder:

```powershell
.\build.ps1
```

That checks the model and stops if a check fails, then rebuilds the drawings, IFC, Blender file, GLB, baked light and app. Add `-Renders` to redo the 28 views as well (about 35 minutes on this computer). The full light bake takes most of the time, about 30 minutes here. Add `-Quick` for a rough one-minute bake while you are still trying things.

App colours and furniture layouts live in `app/src/options.js`.

## What the rebuild needs

These are on the computer the house was made on. They are left out of the GitHub copy because they are large and free to download. On another computer:

1. Python 3.12 or newer, then `python -m venv .venv` and `.venv\Scripts\pip install -r requirements.txt`
2. Blender 5.3.1 unpacked to `tools/blender-5.3.1-windows-x64`
3. `three`, `three-mesh-bvh` and `esbuild` in `tools/npm/node_modules`
4. The full `assets` folder: run `python tools/fetch_assets.py` (CC0 materials and models from Poly Haven). GitHub holds only the textures that the Blender file uses.

To run the app tests, open the app, paste `tools/test_app.js` into the browser console, and run `await onuhTests()`.

## Licences

Three.js and three-mesh-bvh are MIT. Poly Haven assets are CC0. Hanken Grotesk is under the SIL Open Font Licence (`app/src/FONT-LICENSE.txt`). IfcOpenShell is LGPL-3.0 and is used as a separate library. Blender is GPL and is only used as a tool, so it places no conditions on the files it makes.
