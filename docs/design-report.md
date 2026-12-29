# The Onuh Residence: design report

Concept design, December 2026. These are not construction documents. They are not permit-ready, and no code or zoning compliance is claimed. Every number below comes from the source model `model/residence.py`.

## 1. Concepts considered


**Option 1. The Long Bar**

One simple rectangle, garage at the front. Cheapest envelope. The middle of the plan is dark and the garage dominates the street.


**Option 2. The Courtyard**

Rooms wrapped around a south court. Best daylight and privacy. On a 60 ft lot it uses most of the garden and has far more outside wall to insulate. It suits a wider lot.


**Option 3. The Lantern (chosen)**

A compact two-storey block with garden rooms on the south, one low front wing holding garage, porch and reading room, and a glazed roof lantern above the stair. The compact form keeps heat, the lantern solves the dark middle, and the low wing hides the garage in one long horizontal line.


**Identity**

Long low roofs and window bands come from the Prairie tradition. Pale brick, oak and plain detailing come from Scandinavian work. At night the lantern glows above the roof, a quiet reference to the lamp on its stand in Matthew 5:15.


**Floor area**

The model measures 4,584 sq ft finished, within your 4,200 to 4,600 range. It counts the guest stair and measures to the inside of outer walls. Realtor and assessment methods differ.

## 2. Site


**Orientation**

The street is assumed to lie north and the garden south. This lets the family rooms face the sun and the reading room take even north light. If the real lot faces another way, set NORTH_ROTATION in the source model and rebuild; the plan can also be mirrored.


**Two separate arrivals**

Family and personal guests use the front walk, which rises at about 1 in 20 to a level porch. Fellowship guests use the west path to their own sheltered door. A gate past that door keeps the garden private.


**Winter**

Snow is stored on the east front lawn and beside the drive, away from doors, window wells and the walk. The guest stair is indoors, so no outside steps need clearing.


**Drainage**

Grade falls away from the house on all sides toward side swales and the street. Every window well needs a drain to the weeping tile, and a cover or grate detail.


**Setbacks shown**

Front 6.10 m, rear 12.48 m, west 1.22 m to the guest stair wing, east 1.57 m. These are assumptions. The zoning table could not be retrieved and must be checked with the City.


**Neighbours**

The east and west side yards are narrow. A two-storey neighbour would cut daylight on those sides, so the main windows face south and north. Sheet A-13 shows results with and without neighbours.

## 3. Floor by floor

### Ground floor

- Kitchen, dining and living run along the full south side. The covered patio is placed at the dining room only, so its roof does not shade the living room.
- Groceries move from garage to mudroom to pantry and kitchen without crossing the foyer.
- The family reading room is entered beside the front door. It has a shared table for four, a window seat, an armchair and a low corner for a child. A visitor can use it without passing through the living areas.
- The powder room and family archive separate the reading room from the living room.
- The guest stair wing on the west is not connected to this floor.

### Upper floor

- Four bedrooms. Frank & Glory's bedroom is at the south-east corner, so it receives the first sun. The bed faces the sunrise window.
- The roof lantern lights the gallery and the stair, and light carries down to the foyer.
- Bathrooms on this floor have privacy glass. The laundry has a north window.
- Two bedrooms are visitor rooms. Visitor room 2 is the smaller at 12.0 m² and could later be a nursery or an office.

### Basement ministry level

- The basement works as its own building level. Guests enter at grade on the west side, go down one straight stair, and reach coats, hall, washroom, kitchenette, prayer room and studio without passing through the home.
- Door B07 at the foot of the family stair is the only link to the house. It is shown lockable, sealed and self-closing.
- Brown walls belong to the studio: separate inner framing that must not touch the outer structure.
- The hall is shown with 24 chairs. 28 fit with a short fifth row at the back. The legal limit may be lower and must be set by the authority having jurisdiction.
- The studio sits under the reading room, the quietest room upstairs, and 2.9 m from the hall.

### Roof

- The main roof is one hipped form at 3:12 with 900 mm eaves, finished in charcoal standing-seam metal.
- The south slope is free of vents in the concept, so it can take solar panels later. Provide conduit to the mechanical room.
- The lantern straddles the ridge. The curb is low on the south side (about 0.2 m above the ridge). Snow drifting, ice and waterproofing there need an engineer and an envelope specialist.
- Low roofs over the garage, porch, reading room and guest stair will collect snow sliding from the main roof. Design them for sliding and drift loads.
- South sunshades: cedar blades on a metal frame, 1.0 m deep, above the living and kitchen windows.

## 4. Areas

| Level | m² | sq ft |
|---|---|---|
| Basement | 153.4 | 1,651 |
| Ground floor | 147.2 | 1,585 |
| Upper floor | 125.3 | 1,348 |
| **Total finished** | **425.9** | **4,584** |

Measured to the inside of outer walls, including interior walls and the guest stair. The garage is left out, and so is the 9.9 m² opening over the stair on the upper floor. Realtor and assessment methods differ.

## 5. Room schedule

| Room | Level | Size m | Size ft | m² | sq ft | Ceiling m | Floor |
|---|---|---|---|---|---|---|---|
| Vestibule | Ground | 2.05 × 1.30 | 6'-9" × 4'-3" | 2.7 | 29 | 3.00 | tile |
| Foyer & stair hall | Ground | 4.75 × 5.16 | 15'-7" × 16'-11" | 24.5 | 264 | 3.00 | oak |
| Living, dining & kitchen | Ground | 13.00 × 5.24 | 42'-8" × 17'-2" | 67.2 | 723 | 3.00 | oak |
| Family passage | Ground | 1.65 × 2.36 | 5'-5" × 7'-9" | 3.9 | 42 | 3.00 | tile |
| Walk-in pantry | Ground | 1.90 × 2.36 | 6'-3" × 7'-9" | 4.5 | 48 | 3.00 | tile |
| Mudroom | Ground | 3.70 × 2.65 | 12'-2" × 8'-8" | 9.8 | 106 | 3.00 | tile |
| Powder room | Ground | 1.60 × 2.21 | 5'-3" × 7'-3" | 3.5 | 38 | 3.00 | tile |
| Family archive | Ground | 2.50 × 2.21 | 8'-2" × 7'-3" | 5.5 | 59 | 3.00 | oak |
| Coats | Ground | 0.60 × 1.55 | 2'-0" × 5'-1" | 0.9 | 10 | 3.00 | oak |
| Family reading room | Ground | 4.25 × 5.00 | 13'-11" × 16'-5" | 19.9 | 214 | 3.00 | oak |
| Double garage | Ground | 6.10 × 6.50 | 20'-0" × 21'-4" | 39.6 | 427 | 3.50 | concrete |
| Gallery | Upper | 5.95 × 3.21 | 19'-6" × 10'-6" | 12.3 | 132 | 2.70 | oak |
| Frank & Glory's bedroom | Upper | 5.50 × 5.00 | 18'-1" × 16'-5" | 27.5 | 296 | 2.70 | oak |
| Dressing room | Upper | 4.25 × 2.01 | 13'-11" × 6'-7" | 8.5 | 92 | 2.70 | oak |
| Frank & Glory's ensuite | Upper | 4.25 × 3.10 | 13'-11" × 10'-2" | 13.2 | 142 | 2.70 | tile |
| Chiziterem's bedroom | Upper | 3.55 × 5.00 | 11'-8" × 16'-5" | 17.8 | 191 | 2.70 | oak |
| Visitor room 1 | Upper | 3.65 × 5.00 | 12'-0" × 16'-5" | 18.2 | 196 | 2.70 | oak |
| Visitor room 2 | Upper | 3.70 × 3.25 | 12'-2" × 10'-8" | 12.0 | 129 | 2.70 | oak |
| Family bathroom | Upper | 2.50 × 1.86 | 8'-2" × 6'-1" | 4.7 | 50 | 2.70 | tile |
| Laundry | Upper | 2.30 × 1.90 | 7'-7" × 6'-3" | 4.4 | 47 | 2.70 | tile |
| Fellowship entrance stair | Basement | 1.40 × 6.30 | 4'-7" × 20'-8" | 8.8 | 95 | 2.70 | tile |
| Guest lobby & coats | Basement | 3.70 × 1.95 | 12'-2" × 6'-5" | 7.2 | 78 | 2.70 | tile |
| Lower passage | Basement | 4.70 × 4.75 | 15'-5" × 15'-7" | 9.4 | 101 | 2.70 | oak |
| Fellowship hall | Basement | 7.20 × 5.15 | 23'-7" × 16'-11" | 37.1 | 399 | 2.70 | oak |
| Chair store | Basement | 1.00 × 1.80 | 3'-3" × 5'-11" | 1.8 | 19 | 2.70 | oak |
| Prayer & counselling | Basement | 4.40 × 3.50 | 14'-5" × 11'-6" | 15.4 | 166 | 2.70 | carpet |
| Ministry equipment | Basement | 4.40 × 1.30 | 14'-5" × 4'-3" | 5.7 | 62 | 2.70 | tile |
| Sound lock | Basement | 1.55 × 2.10 | 5'-1" × 6'-11" | 3.3 | 35 | 2.50 | carpet |
| Vocal booth | Basement | 2.40 × 2.10 | 7'-10" × 6'-11" | 5.0 | 54 | 2.50 | carpet |
| Production studio | Basement | 4.15 × 4.80 | 13'-7" × 15'-9" | 19.8 | 213 | 2.50 | oak |
| Mechanical | Basement | 2.00 × 2.95 | 6'-7" × 9'-8" | 5.9 | 64 | 2.70 | concrete |
| Guest bathroom | Basement | 1.55 × 2.95 | 5'-1" × 9'-8" | 4.6 | 49 | 2.70 | tile |
| Kitchenette | Basement | 2.10 × 3.70 | 6'-11" × 12'-2" | 7.8 | 84 | 2.70 | tile |
| Private stair | Basement | 2.30 × 3.70 | 7'-7" × 12'-2" | 8.5 | 92 | 2.70 | oak |

## 6. Doors and windows

| Mark | Type | Level | Width mm | Height mm | Sill mm | Location |
|---|---|---|---|---|---|---|
| W-B1 | window | Basement | 3400 | 1600 | 850 | Hall south, garden well |
| W-B2 | window | Basement | 3000 | 1600 | 850 | Hall west well |
| W-B3 | window | Basement | 3000 | 1600 | 850 | Prayer room south well |
| W-B4 | window | Basement | 1600 | 1600 | 850 | Prayer room east well |
| W-B5 | window | Basement | 5000 | 900 | 3700 | Guest stair high strip |
| W-G1 | window | Ground | 3600 | 1700 | 1050 | Kitchen garden window |
| W-G2 | window | Ground | 1700 | 1700 | 1050 | Kitchen west |
| W-G3 | window | Ground | 4350 | 2720 | 80 | Living, corner window south |
| W-G4 | window | Ground | 2800 | 2720 | 80 | Living, corner window east |
| W-G5 | window | Ground | 3100 | 2000 | 700 | Reading room north light |
| W-G6 | window | Ground | 2000 | 2250 | 450 | Reading room side window |
| W-G7 | window | Ground | 2800 | 700 | 2200 | Garage high strip |
| W-U1 | window | Upper | 2700 | 1900 | 550 | Visitor room 1 south |
| W-U2 | window | Upper | 1800 | 1600 | 850 | Visitor room 1 west |
| W-U3 | window | Upper | 2600 | 1900 | 550 | Chiziterem's south |
| W-U4 | window | Upper | 4350 | 2150 | 300 | Primary, corner south |
| W-U5 | window | Upper | 3400 | 2150 | 300 | Primary, corner east (sunrise) |
| W-U6 | window | Upper | 800 | 1450 | 1000 | Dressing |
| W-U7 | window | Upper | 1800 | 1600 | 850 | Ensuite, above bath |
| W-U8 | window | Upper | 1400 | 850 | 1600 | Ensuite high |
| W-U9 | window | Upper | 1400 | 1300 | 1150 | Laundry |
| W-U10 | window | Upper | 1800 | 2150 | 400 | Stair landing tall window |
| W-U11 | window | Upper | 2400 | 1700 | 750 | Visitor room 2 north |
| W-U12 | window | Upper | 1500 | 1600 | 850 | Visitor room 2 west |
| W-U13 | window | Upper | 1000 | 1100 | 1350 | Family bathroom |
| D-G01 | entry | Ground | 1750 | 2550 |  | EXT / G-VEST |
| D-G02 | glazed2 | Ground | 1500 | 2450 |  | G-VEST / G-HALL |
| D-G03 | fire | Ground | 920 | 2100 |  | G-MUD / G-GAR |
| D-G04 | garage | Ground | 4900 | 2400 |  | EXT / G-GAR |
| D-G05 | slider | Ground | 2900 | 2800 |  | G-LDK / EXT-PATIO |
| D-G06 | pocket | Ground | 800 | 2200 |  | G-PAN / G-PASS |
| D-G07 | leaf | Ground | 900 | 2200 |  | G-PASS / G-MUD |
| D-G09 | leaf | Ground | 800 | 2200 |  | G-HALL / G-PWD |
| D-G10 | leaf | Ground | 900 | 2400 |  | G-HALL / G-OFF |
| D-G11 | closet | Ground | 1450 | 2400 |  | G-HALL / G-COAT |
| D-G12 | leaf | Ground | 850 | 2200 |  | G-OFF / G-ARCH |
| D-U01 | leaf | Upper | 850 | 2200 |  | U-GAL / U-BED3 |
| D-U02 | leaf | Upper | 850 | 2200 |  | U-GAL / U-CHIZ |
| D-U03 | leaf | Upper | 900 | 2200 |  | U-GAL / U-PRIM |
| D-U04 | pocket | Upper | 850 | 2200 |  | U-PRIM / U-DRESS |
| D-U05 | pocket | Upper | 850 | 2200 |  | U-DRESS / U-ENS |
| D-U06 | pocket | Upper | 800 | 2200 |  | U-GAL / U-BATH |
| D-U07 | leaf | Upper | 800 | 2200 |  | U-GAL / U-BED4 |
| D-U08 | pocket | Upper | 800 | 2200 |  | U-GAL / U-LAUN |
| D-B01 | entry | Basement | 1000 | 2150 |  | EXT / B-GST |
| D-B02 | fire | Basement | 1000 | 2150 |  | B-GST / B-LOB |
| D-B03 | double | Basement | 1500 | 2200 |  | B-LOB / B-HALL |
| D-B04 | pocket | Basement | 800 | 2100 |  | B-HALL / B-CHR |
| D-B05 | leaf | Basement | 850 | 2100 |  | B-LOB / B-MECH |
| D-B06 | pocket | Basement | 900 | 2100 |  | B-LOB / B-BATH |
| D-B07 | fire | Basement | 900 | 2100 |  | Private family door, lockable |
| D-B08 | leaf | Basement | 900 | 2100 |  | B-COR / B-PRAY |
| D-B09 | leaf | Basement | 850 | 2100 |  | B-COR / B-STO |
| D-B10 | studio | Basement | 950 | 2100 |  | B-COR / B-LOCK |
| D-B11 | studio | Basement | 950 | 2100 |  | B-LOCK / B-CTRL |
| D-B12 | studio | Basement | 900 | 2100 |  | B-LOCK / B-BOOTH |
| W-B6 | window | Basement | 1900 | 1100 | 950 | Acoustic observation window |
| W-L1 | window | Roof lantern | 4080 | 610 |  | Lantern south |
| W-L2 | window | Roof lantern | 4080 | 1090 |  | Lantern north |
| W-L3 | window | Roof lantern | 1990 | 610 |  | Lantern west |
| W-L4 | window | Roof lantern | 1990 | 610 |  | Lantern east |

## 7. Glazing and daylight

Outer ring is the horizon, centre is overhead. Times are Central Standard Time. Positions are calculated for Winnipeg, 49.9° N, 97.1° W.

In winter the noon sun is only 17° high, so it reaches deep into the south rooms. In June it is 64° high, and the 1.0 m sunshades and 0.9 m eaves block most of it.

ADF is an estimated average daylight factor. 2% and above generally feels daylit; 5% feels bright. This is a simplified hand formula with a crude obstruction test, not a validated simulation. A daylight consultant should confirm it.

East and west glass gets low sun that overhangs cannot block. Use low solar-gain glass and interior blinds there, chiefly at Frank & Glory's bedroom.

| Window | Faces | 21 Dec h | 21 Mar h | 21 Jun h | 21 Dec h with neighbours |
|---|---|---|---|---|---|
| W-B1 | S | 1.2 | 5.3 | 5.4 | 1.2 |
| W-B2 | W | 0.6 | 2.2 | 3.6 | 0.6 |
| W-B3 | S | 1.1 | 4.0 | 5.6 | 1.1 |
| W-B4 | E | 0.3 | 1.5 | 3.0 | 0.3 |
| W-B5 | W | 3.5 | 5.1 | 6.8 | 0.9 |
| W-G1 | S | 6.3 | 5.4 | 2.1 | 6.3 |
| W-G2 | W | 3.7 | 5.7 | 7.2 | 3.7 |
| W-G3 | S | 6.2 | 7.6 | 2.4 | 6.2 |
| W-G4 | E | 3.5 | 5.7 | 7.4 | 3.4 |
| W-G5 | N | 0.0 | 0.0 | 2.7 | 0.0 |
| W-G6 | E | 3.5 | 5.3 | 7.2 | 1.1 |
| W-G7 | W | 2.3 | 3.0 | 4.3 | 0.1 |
| W-U1 | S | 7.5 | 8.6 | 1.1 | 7.5 |
| W-U2 | W | 3.1 | 3.7 | 4.7 | 3.1 |
| W-U3 | S | 7.5 | 8.5 | 1.0 | 7.5 |
| W-U4 | S | 7.5 | 8.6 | 1.5 | 7.5 |
| W-U5 | E | 3.0 | 4.1 | 5.0 | 2.8 |
| W-U6 | E | 2.5 | 3.6 | 4.6 | 0.7 |
| W-U7 | E | 2.6 | 3.7 | 4.7 | 0.4 |
| W-U8 | N | 0.0 | 0.0 | 3.2 | 0.0 |
| W-U9 | N | 0.0 | 0.0 | 3.5 | 0.0 |
| W-U10 | N | 0.0 | 0.0 | 3.7 | 0.0 |
| W-U11 | N | 0.0 | 0.0 | 4.0 | 0.0 |
| W-U12 | W | 2.7 | 3.7 | 4.7 | 0.7 |
| W-U13 | W | 2.5 | 3.3 | 4.2 | 1.2 |
| D-G05 | S | 5.3 | 6.1 | 0.7 | 5.3 |
| W-L1 | S | 6.4 | 3.4 | 0.0 | 6.4 |
| W-L2 | N | 0.0 | 0.0 | 3.6 | 0.0 |
| W-L3 | W | 2.2 | 2.5 | 3.0 | 2.2 |
| W-L4 | E | 2.1 | 2.5 | 3.0 | 2.1 |

| Room | Glass m² | Estimated ADF, open site | Estimated ADF, with neighbours |
|---|---|---|---|
| Fellowship hall | 8.8 | 2.5% | 1.7% |
| Prayer & counselling | 6.3 | 3.0% | 2.3% |
| Fellowship entrance stair | 3.6 | 3.7% | 0.3% |
| Living, dining & kitchen | 32.7 | 5.8% | 3.9% |
| Family reading room | 9.3 | 5.2% | 3.1% |
| Double garage | 1.5 | 0.3% | 0.3% |
| Visitor room 1 | 6.9 | 3.4% | 2.6% |
| Chiziterem's bedroom | 4.3 | 2.2% | 2.2% |
| Frank & Glory's bedroom | 14.9 | 5.7% | 3.7% |
| Dressing room | 0.9 | 0.7% | 0.1% |
| Frank & Glory's ensuite | 3.3 | 1.9% | 0.7% |
| Laundry | 1.5 | 1.7% | 1.7% |
| Visitor room 2 | 5.5 | 3.6% | 2.7% |
| Family bathroom | 0.9 | 0.9% | 0.3% |

## 8. Materials


**Upper and main walls**

Long-format light brick, 500 x 57 mm, flush pale mortar.


**Front wing and garage**

Honed Manitoba (Tyndall-type) limestone in 1200 x 600 mm courses. Alternate: matching precast or brick.


**Warm accents**

Vertical cedar at the entry recess, between upper windows, and on the guest wing. Heat-treated wood or a fibre-cement look-alike is a lower-upkeep option.


**Roof, fascia, window frames**

Charcoal standing-seam metal and fibreglass or thermally broken frames.


**Floors**

Engineered oak, 200 mm boards. Porcelain tile 600 x 600 mm at entries and wet rooms. Wool-blend carpet in booth and prayer room.


**Kitchen and joinery**

Warm grey painted fronts, oak island, quartz tops. Walnut in the reading room.


**Lower-cost alternatives**

1. Replace limestone with the same brick. 2. Glaze the lantern on the south side only. 3. Swap corner glazing for two separate windows. 4. Leave prayer-room joinery and reading room bookcases for a second phase. 5. Delete the basement under the reading room and move the studio into a smaller plan (loses about 100 sq ft).

## 9. Building science

Targets below are design intentions, not verified code values.


**Walls**

2x6 frame, dense insulation, 100 mm exterior mineral wool, rainscreen cavity, brick. Total 400 mm, about R-38 nominal. Exterior insulation limits thermal bridging.


**Roof**

R-70 or better in a vented attic, continuous air barrier at the ceiling, careful detailing at the lantern shaft.


**Basement**

Reinforced concrete walls with exterior insulation and drainage board, insulated slab, vapour barrier, soil gas rough-in. Winnipeg clay moves with moisture: a geotechnical report must decide between footings, piles and a structural slab.


**Windows**

Triple glazed, two low-e coatings, argon, warm-edge spacers. Higher solar gain on the south, low gain on east and west.


**Air and heat**

Airtight target 1.0 ACH50. Cold-climate heat pump with backup heat, energy or heat recovery ventilation. Separate zones for the home, the hall and the studio. The hall needs ventilation sized for its full occupancy.


**Mechanical room**

5.9 m² is tight. A mechanical engineer should confirm it, or take space from the ministry equipment room.


**Water**

Weeping tile, sump with battery backup, backwater valve, and a drain in every well.


**Services**

EV charger circuit and solar conduit. Cat 6A to each room, the reading table, the studio desk, stage, camera points and booth, with a central rack in the studio cabinet.

## 10. Sound

Isolation keeps sound from leaving or entering a room. Treatment controls how a room sounds inside. Panels do the second job only.


**Isolation**

Studio and booth are designed as a room within a room: double-stud walls 300 mm thick, decoupled inner lining, separate ceiling on resilient hangers, floating floor and sealed doors through a sound lock. Conceptual goal STC 60 or better to the hall and bedrooms, to be set by an acoustician.


**Observation window**

Two laminated panes of different thickness on separate frames, with an absorptive reveal.


**Room shape**

Production studio 4.15 x 4.80 x 2.50 m. Calculated axial room modes begin near 36, 41 and 69 Hz, with no two of these the same. Thick corner absorbers handle the low range.


**Monitoring**

The desk is centred across the 4.1 m width. The listening position is about 38% of the room length from the front wall. The Yamaha HS pair is toed in to form an equal triangle.


**Reverberation goals**

Studio 0.25 to 0.35 s. Booth below 0.2 s. Hall about 0.6 to 0.8 s for speech and singing, using slatted absorbers at the back and north walls.


**Quiet air**

Independent low-speed supply and return with lined ducts and silencers. Goal NC 20 in the booth.


**Video**

Wall camera point at the back of the hall, tripod position in the studio, conduit to both, dimmable high-CRI lighting, blackout blinds on hall windows.

## 11. Construction considerations

- **Soil first.** Winnipeg clay shrinks and swells. The foundation type, the slab design and the basement depth should wait for the geotechnical report.
- **Excavation near the lot lines.** The guest stair is 1.22 m from the west line and runs a full storey down. Shoring or an agreement with the neighbour may be needed.
- **Wide south openings.** They need steel or engineered beams. The long opening between the hall and the living room does too.
- **Order of work in the studio.** Complete the outer walls and test for air and sound leaks before the inner room is built. Every duct, cable and pipe through the studio walls needs a sealed, flexible sleeve.
- **Winter building.** Masonry, concrete and air sealing need heat and shelter below freezing. A spring excavation avoids most of that.
- **Lantern.** Build and water-test it before the ceilings below are finished.
- **Rough-ins to do once.** EV circuit, solar conduit, battery space, stage and camera conduit, lift power at the guest stair, future kitchenette ventilation.

## 12. Room for change

- Visitor room 2 can later be an office or a nursery. The app shows two layouts.
- The basement has its own door, bathroom and kitchenette. A separate suite would need its own approval, a second look at exits and fire separation.
- The family archive beside the reading room could hold a small lift, but no lift shaft is stacked in this design. If step-free living matters, tell the architect now.
- The guest stair is wide enough to plan for an inclined platform lift, subject to the supplier's measurements.

## 13. Assumptions to confirm

1. Lot 60 x 120 ft, flat, street to the north, no lane, no easements.

2. Setbacks 6.0 m front, 7.5 m rear, 1.2 m sides, 45% site coverage. None of these are verified.

3. Neighbours of two storeys, 1.5 m beyond each side lot line.

4. Ground floor 0.60 m above grade. High groundwater or flood rules could change this.

5. 24 guests at a typical gathering, on private property, no weekday operation.

6. Wall thicknesses are allowances. Structure is not calculated. Wide openings on the south and at the corners need steel, and the beam between living and hall is not yet drawn.

7. Corner windows keep a slim structural post. Frameless corners cost more and leak more heat.

8. No budget was given, so nothing here has been priced.

9. Furniture and equipment are at typical sizes, not measured from your own pieces.

10. Occupied rooms with no window: powder room, guest bathroom, sound lock, booth, studio. The studio choice protects isolation.

## 14. Questions for the City and the professionals


**City of Winnipeg, zoning**

Are regular fellowship gatherings allowed in this district, or do they count as a place of worship needing a conditional use or variance? What do parking, signs and hours require? Would registering This Jesus Church at this address change the answer?


**Building code**

Does the hall make the basement an assembly occupancy? If so, that may bring fire separation, sprinklers, alarm, exit signs, exit widths, washroom counts and accessibility rules far beyond a normal house. Settle this first: it could change the design and the cost.


**Exits**

The guest stair and the private stair give two ways out in concept. Travel distance, door swing, hardware, width and rating need review. The hall and prayer windows open to wells about 1.75 m deep, which may need ladders.


**Accessibility**

The basement is not accessible as drawn. The guest stair is one straight run, 1.40 m clear, to leave room for an inclined platform lift.


**Window wells**

Depth, guards, snow, drainage and escape. The south wells are close to large windows.


**Structure and soil**

Geotechnical report, foundation type, snow drift on low roofs, long spans, the lantern opening.


**Insurance and tax**

Tell your insurer about gatherings and recording work. Ask an accountant how ministry use of part of the home is treated.


**Specialists to engage**

Architect, structural and geotechnical engineers, mechanical and electrical engineers, acoustic consultant, code consultant, energy adviser, land surveyor.

### What the public sources say

Read on 28 December 2026. Rules change, so confirm each with the City.

- Manitoba adopted the 2020 national building code with amendments, in force from 1 January 2024: [Province of Manitoba](https://www.gov.mb.ca/labour/its/bldg_codes/2020_construction_codes_adoption.html)
- Fire code bulletin: [Office of the Fire Commissioner](https://firecomm.gov.mb.ca/docs/2020_fire_code_bulletin.pdf)
- New house permit guide: [City of Winnipeg](https://legacy.winnipeg.ca/ppd/Documents/Brochures/New-House.pdf)
- A lot grading permit comes before the building permit: [Lot grading](https://legacy.winnipeg.ca/waterandwaste/drainageFlooding/lotGrading/permit.stm)
- Conditional uses need their own approval: [Development applications](https://www.winnipeg.ca/ppd/Zoning/DevelopmentApplications.stm)
- Not found: how Winnipeg treats regular religious gatherings in a home, and the current setback and coverage table. Zoning and Permits: 204-986-5140.

## 15. Automatic checks

These test the model against itself and the brief. They do not test zoning or the building code.

| Result | Check | Detail |
|---|---|---|
| PASS | Exactly four bedrooms above ground | Frank & Glory's bedroom, Chiziterem's bedroom, Visitor room 1, Visitor room 2 |
| PASS | Exactly three full bathrooms (WC, basin, bath or shower) | Frank & Glory's ensuite, Family bathroom, Guest bathroom |
| PASS | Every room in the brief is modelled | 28 required rooms |
| PASS | No wall stands inside a room |  |
| PASS | Walls do not overlap one another |  |
| PASS | Rooms do not overlap |  |
| PASS | Basement: rooms, walls and voids account for all area | unassigned 0.00 m2 |
| PASS | Ground floor: rooms, walls and voids account for all area | unassigned 0.00 m2 |
| PASS | Upper floor: rooms, walls and voids account for all area | unassigned 0.00 m2 |
| PASS | Windows and doors sit within their walls and nothing abuts them |  |
| PASS | Every door joins the spaces it claims |  |
| PASS | Furniture does not overlap |  |
| PASS | Furniture stands clear of walls |  |
| PASS | No furniture in door openings or door swings |  |
| PASS | Every room can be reached from the front door |  |
| PASS | Guests reach the ministry level from outside without entering family space | private stair door D-B07 locked |
| PASS | Basement: a 580 mm clear walking route reaches every room |  |
| PASS | Ground floor: a 580 mm clear walking route reaches every room |  |
| PASS | Upper floor: a 580 mm clear walking route reaches every room |  |
| PASS | Stair risers 125-200 mm and goings 255-355 mm (NBC 9.8 private-stair range, to be confirmed) | ST-U1 10x179/280, ST-U2 9x179/280, ST-B1 10x182/280, ST-B2 7x182/280, ST-F1 14x179/280 |
| PASS | Stairs land on the intended floors | basement -2.50, grade 0.00, ground +0.60, upper +4.00 |
| PASS | Headroom over every flight at least 2.05 m | 2.60 / 2.70 / 3.08 m |
| PASS | Every bedroom has glazing of at least 10% of its floor area | Frank & Glory's bedroom 54%, Chiziterem's bedroom 24%, Visitor room 1 38%, Visitor room 2 46% |
| PASS | Living, dining, kitchen and reading room have at least 15% | open plan 49%, reading room 47% |
| PASS | Fellowship hall and prayer room have daylight | hall 24%, prayer 41% of floor area |
| NOTE | Occupied rooms without a window | Powder room, Sound lock, Vocal booth, Production studio, Guest bathroom |
| PASS | Studio and hall separated by distance and at least two rated walls | control room 2.9 m, booth 3.3 m from hall; line of sight crosses B-01, B-07 |
| PASS | Fellowship seating 20-28 | 24 chairs shown |
| PASS | Finished area within 4,200-4,600 sq ft | 425.9 m2 = 4,584 sq ft |
| NOTE | Setbacks meet the assumed values | front 6.10 m, rear 12.48 m, west 1.22 m (guest wing) , east 1.57 m; zoning table NOT verified |
| PASS | Site coverage | 36.8% including covered patio (assumed limit 45%, unverified) |
| NOTE | Direct sun hours on 21 December (open site / with neighbours) | Frank & Glory's 3.0/2.8 h; Visitor room 1 7.5/7.5 h; Chiziterem's 7.5/7.5 h; Visitor room 2 2.7/0.7 h |
| PASS | Every room has a complete floor and ceiling |  |

The IFC file is IFC4. It was reopened after export and holds 68 walls, 31 doors, 30 windows and 34 named spaces. Full results are in `output/data/ifc_check.json`.
