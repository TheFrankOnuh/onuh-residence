"""Design report (docs/design-report.md) written from the model data and model/docs_text.py. Run after compile.py."""
import csv, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); import docs_text as T
H = json.load(open('output/data/house.json', encoding='utf8')); C = json.load(open('output/data/checks.json', encoding='utf8')); I = json.load(open('output/data/ifc_check.json', encoding='utf8')); FT = 10.7639; o = []; w = o.append
def ftin(m): t = round(m / .0254); return f"{t // 12}'-{t % 12}\""
def text(l): 
    for t in l: w(f'\n**{t[1:]}**\n' if t[0] == '*' else t + '\n')
def table(h, rows):
    w('| ' + ' | '.join(h) + ' |'); w('|' + '---|' * len(h)); [w('| ' + ' | '.join(str(c).replace('|', '/') for c in r) + ' |') for r in rows]; w('')
LV = dict(B='Basement', G='Ground', U='Upper', R='Roof lantern')
w('# The Onuh Residence: design report\n\nConcept design, December 2026. These are not construction documents. They are not permit-ready, and no code or zoning compliance is claimed. Every number below comes from the source model `model/residence.py`.\n')
w('## 1. Concepts considered\n'); text(T.CONCEPTS); w('## 2. Site\n'); text(T.SITE); w('## 3. Floor by floor\n')
for k, n in (('G', 'Ground floor'), ('U', 'Upper floor'), ('B', 'Basement ministry level')): w(f'### {n}\n'); [w('- ' + t) for t in T.PLAN[k]]; w('')
w('### Roof\n'); [w('- ' + t) for t in T.ROOF]; w('')
w('## 4. Areas\n'); table(['Level', 'm²', 'sq ft'], [[k, f'{v:.1f}', f'{v*FT:,.0f}'] for k, v in H['areas'].items()] + [['**Total finished**', f"**{H['total']:.1f}**", f"**{H['total']*FT:,.0f}**"]])
w(f"Measured to the inside of outer walls, including interior walls and the guest stair. The garage is left out, and so is the {H['void_area']:.1f} m² opening over the stair on the upper floor. Realtor and assessment methods differ.\n")
w('## 5. Room schedule\n'); table(['Room', 'Level', 'Size m', 'Size ft', 'm²', 'sq ft', 'Ceiling m', 'Floor'], [[r['name'], LV[r['level']], f"{r['dims'][0]:.2f} × {r['dims'][1]:.2f}", f"{ftin(r['dims'][0])} × {ftin(r['dims'][1])}", f"{r['area']:.1f}", f"{r['area']*FT:.0f}", f"{r['h']:.2f}", r['floor'].replace('_', ' ')] for r in H['rooms']])
w('## 6. Doors and windows\n'); table(['Mark', 'Type', 'Level', 'Width mm', 'Height mm', 'Sill mm', 'Location'], [[q['id'], q['kind'] if q['kind'] == 'window' else (q.get('style') or 'door'), LV[q['level']], round(q['w'] * 1000), round(q['h'] * 1000), round(q['sill'] * 1000) if q['kind'] == 'window' and q['level'] != 'R' else '', q.get('note') or ' / '.join(q.get('links') or [])] for q in H['openings'] if q['kind'] != 'opening'])
w('## 7. Glazing and daylight\n'); text(T.SUN); table(['Window', 'Faces', '21 Dec h', '21 Mar h', '21 Jun h', '21 Dec h with neighbours'], [[q['id'], q['sun']['facing'], *[f"{q['sun'][k]:.1f}" for k in ('dec21_open', 'mar21_open', 'jun21_open', 'dec21_neigh')]] for q in H['openings'] if q.get('sun')])
nm = {r['id']: r['name'] for r in H['rooms']}; table(['Room', 'Glass m²', 'Estimated ADF, open site', 'Estimated ADF, with neighbours'], [[nm.get(k, k), f"{H['glazing'].get(k, 0):.1f}", f"{v['open']:.1f}%", f"{v['neigh']:.1f}%"] for k, v in H['adf'].items()])
w('## 8. Materials\n'); text(T.MATERIALS); w('## 9. Building science\n'); text(T.ENVELOPE); w('## 10. Sound\n'); text(T.ACOUSTIC)
w('''## 11. Construction considerations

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
''')
w('## 13. Assumptions to confirm\n'); [w(t + '\n') for t in T.ASSUME]; w('## 14. Questions for the City and the professionals\n'); text(T.QUESTIONS)
w('''### What the public sources say

Read on 28 December 2026. Rules change, so confirm each with the City.

- Manitoba adopted the 2020 national building code with amendments, in force from 1 January 2024: [Province of Manitoba](https://www.gov.mb.ca/labour/its/bldg_codes/2020_construction_codes_adoption.html)
- Fire code bulletin: [Office of the Fire Commissioner](https://firecomm.gov.mb.ca/docs/2020_fire_code_bulletin.pdf)
- New house permit guide: [City of Winnipeg](https://legacy.winnipeg.ca/ppd/Documents/Brochures/New-House.pdf)
- A lot grading permit comes before the building permit: [Lot grading](https://legacy.winnipeg.ca/waterandwaste/drainageFlooding/lotGrading/permit.stm)
- Conditional uses need their own approval: [Development applications](https://www.winnipeg.ca/ppd/Zoning/DevelopmentApplications.stm)
- Not found: how Winnipeg treats regular religious gatherings in a home, and the current setback and coverage table. Zoning and Permits: 204-986-5140.
''')
w('## 15. Automatic checks\n\nThese test the model against itself and the brief. They do not test zoning or the building code.\n'); table(['Result', 'Check', 'Detail'], [[a, b, c.strip().replace('set()', '')] for a, b, c in C])
n = I['entities']; w(f"The IFC file is {I['schema']}. It was reopened after export and holds {n.get('IfcWall', 0)} walls, {n.get('IfcDoor', 0)} doors, {n.get('IfcWindow', 0)} windows and {n.get('IfcSpace', 0)} named spaces. Full results are in `output/data/ifc_check.json`.\n"); open('docs/design-report.md', 'w', encoding='utf8').write('\n'.join(o))
os.makedirs('output/schedules', exist_ok=True)
with open('output/schedules/materials.csv', 'w', newline='', encoding='utf-8-sig') as f:
    c = csv.writer(f); c.writerow(['Item', 'Description']); h = ''
    for t in T.MATERIALS:
        if t[0] == '*': h = t[1:]
        else: c.writerow([h, t])
print('design-report.md', len(o), 'blocks')
