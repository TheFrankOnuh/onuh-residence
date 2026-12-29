# Checks and unresolved problems

28 December 2026. This page says what was tested, how, and what is still open. "Passed" means the model agrees with itself and with your brief. It does not mean a professional has approved it.

## What was checked

| Your item | Result | How |
|---|---|---|
| Four bedrooms above ground, three full bathrooms | Passed | Counted from the model |
| Every requested space present | Passed | 28 required rooms, automatic check |
| Finished area 4,200 to 4,600 sq ft | Passed | 4,584 sq ft without the garage |
| Room sizes and areas | Passed | Rooms, walls and voids add up to each whole floor with nothing left over |
| Doors, swings and furniture | Passed | No overlaps, nothing in a door swing, 580 mm walking route to every room |
| Stairs and headroom | Passed | Equal risers of 179 or 182 mm, 280 mm goings, headroom 2.60 m or more |
| Windows inside their walls, every bedroom daylit | Passed | Smallest bedroom glass is 24% of floor area |
| Guests can reach the ministry level without entering the home | Passed | Tested with the private stair door locked |
| Studio kept apart from the hall | Passed as a layout | 2.9 m and two rated walls. Real isolation needs an acoustician |
| Roof, floors and ceilings complete | Passed | Automatic check. It found and fixed one gap above the reading room |
| Plans, elevations, sections, 3D and images agree | Passed | All come from one file |
| IFC file | Passed | Reopened with no schema errors; wall volumes match the model |
| CAD files | Passed | All 15 DXF files reopened with no errors |
| Sun position | Passed | App and model agree within 0.01 degree |
| Walking through the house | Passed | A test walker started at the street and reached every room, and never passed through a wall or window. The 0.6 m coat closet is the only space not entered |
| Every design option, and five hall layouts | Passed | No chair overlaps in any layout |
| Desktop, tablet and phone sizes | Passed in a desktop browser | Not tried on a real tablet or phone |

## Unresolved, most important first

1. **Zoning for gatherings.** I could not find how Winnipeg treats regular fellowship meetings in a home. Ask before you spend money on this layout.
2. **Assembly occupancy.** If the hall counts as a place of assembly, fire separation, sprinklers, exits and washrooms could change the basement and its cost.
3. **Setbacks and coverage are assumed.** The City's zoning table could not be retrieved. The west side is only 1.22 m from the line.
4. **No step-free way to the basement.** The guest stair leaves room for an inclined platform lift, which has not been checked with a supplier. There is no lift between floors.
5. **Structure and soil are not designed.** The wide south openings, corner windows, roof lantern and foundation all need engineers. Snow can drift against the lantern and slide onto the low roofs.
6. **Window wells about 1.75 m deep.** Escape, guards, covers, drainage and snow need detailing.
7. **Glass area is generous.** It serves the daylight goal, and it will cost heat in January and may overheat Frank & Glory's bedroom on summer mornings. An energy adviser should model it.
8. **Daylight figures are estimates.** They come from a hand formula, not a validated simulation.
9. **Mechanical room is tight** at 5.9 m².
10. **Visitor room 2 is the smallest bedroom** at 12.0 m², and gets under an hour of December sun if there is a two-storey house next door.
11. **No window** in the powder room, guest bathroom, sound lock, booth or studio. The studio and booth are that way on purpose.
12. **Nothing has been priced.** You gave no budget.
13. **Pictures show an open, green setting** with invented trees and no neighbours. The app can show assumed neighbouring houses.
14. **The app's light is precomputed.** Sun and shadows update live, but the soft light inside does not recalculate when you change wall colours or window sizes.
15. **`build.ps1` has not been run from start to finish.** Every step in it was run separately and worked, and the script's syntax was checked.

## Please confirm

- The lot, its size and which way it faces
- The setbacks and height limit for that lot
- How many people come to fellowship, how often, and where they will park
- Whether anyone needs step-free access now or later
- A budget range
- The real sizes of your desk, keyboard and rack
