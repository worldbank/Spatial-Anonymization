# Demo script — "Enriching Household Surveys with Geographic Insights While Protecting Respondent Privacy"

Slot: 1:00–1:10 (10 min). Notebook: `notebooks/usage_examples.ipynb`. All data synthetic.

## Before the session (do this at your desk, online)

- [ ] Fresh environment, install from GitHub `main` exactly as the slide says (after the demo PR is merged); run *Restart & Run All* once.
- [ ] Turn wifi off and run all again: it should still work (~5 s).
- [ ] Zoom the notebook to ~150%; collapse the file browser.
- [ ] **Close anything with real data**: OneDrive folders, other notebooks, terminals with real paths.
- [ ] Keep open, in tabs: the notebook · `docs/assets/demo/before_after.png` · terminal at the repo root (for `python demo/run_demo.py`).
- [ ] Don't clear outputs. If a cell fails live, scroll: the saved output is right there.

## Script

**0:00–0:45 · Frame (slide still up, then switch to notebook)**
"You've seen why we displace coordinates. Let me show you what it takes to do it: one function
call, on a laptop, no ArcGIS. Everything you'll see is synthetic: 200 random points placed where
people live in Zomba, Malawi. No real household is on this screen."

**0:45–1:45 · Inputs (run Setup, Inputs, the input map)**
Click: run cells 1–3.
"Two inputs. Survey coordinates: one row per enumeration area, with an urban/rural flag. And admin
boundaries, here the 11 traditional authorities of Zomba plus the city. In your project these are
your Stata file and the NSO shapefile."
Point at: green cluster = Zomba City (urban), grey = rural.
"Two of these rows have GPS errors, swapped latitude and longitude, and a point outside the
district, like real data. Watch what happens to them."

**1:45–3:15 · Run (the one function call)**
Click: run the `anonymize_survey_coordinates(...)` cell.
"This is the exact call we used for Malawi IHS6. Method DHS, constrain to admin level 3,
up to 5,000 attempts per point."
Point at the config box: "It prints the rules it's applying: 2 km urban, 5 km rural, and 10% of
rural points up to 10 km. DHS uses 1% there; we use 10% on purpose, and it's one parameter if
you need to match DHS."
Point at the log: "2 of 202 dropped, outside the boundaries, logged, not silently lost. 200
displaced. A few seconds."

**3:15–5:15 · Before and after (the map)**
Click: run the map cell.
"Left: every point, dark is true, teal is displaced, the line is how far it moved."
"Right is the method in three pictures. The dashed circle is the maximum radius: 2 km for this
urban point, 5 km and 10 km for these rural ones. Step 1, pick the radius. Step 2, random
direction, random distance inside the circle. Step 3, the shaded area is the point's own
traditional authority. A candidate that lands outside it is rejected and redrawn. These
examples took 6 or 7 tries. That's why the published point never contradicts the admin codes in
the survey."

**5:15–6:30 · Diagnostics**
Click: run the three diagnostics cells.
"How far did points move? Urban on average about 1.3 km, never more than 2. Rural about 3.5."
"Admin check: 200 out of 200 stayed in their own unit, zero escaped."
"The check at the bottom: 7.5% of rural points moved more than 5 km, which is exactly what the
rule predicts." [If the numbers differ slightly on screen, read them off: they should be close.]
"And this table shows who got which radius: 16 of the 160 rural points, 10%, were in the 10 km
group."

**6:30–7:45 · Every run leaves a record**
Click: run the file-list, `params.yaml` and log cells.
"Every run writes three things you'd want for documentation and audit: the exact settings,
`params.yaml`, which you can publish with the data, a log of what was dropped or failed and
why, and the output files."

**7:45–9:00 · The file you publish**
Click: run the last cell.
"This is the file you release: your variables plus the displaced coordinates. No true
coordinates, and none of the QA columns. The distance moved, for instance, would put the true
point on a circle. The notebook checks that. And by default, nothing the run writes to disk
contains true coordinates. If you want an internal QA copy, you have to ask for it."

**9:00–10:00 · How to start (back to the QR slide)**
"To try it: `pip install` from GitHub, open the Usage Examples tutorial on the docs site, which
runs offline on this same sample. Then the 'Use it on your own survey' page is a checklist from
cleaning GPS to release. Status: version 0.1, the DHS method is in production use, the
population-threshold option is experimental. Happy to take questions."

## If something breaks

| Problem | Do this |
| --- | --- |
| A cell errors | Don't re-run; scroll to the saved output and keep talking. |
| Kernel won't start | Terminal: `python demo/run_demo.py`; then open `demo_outputs/before_after.png`. |
| Laptop/projector issue | Show `docs/assets/demo/before_after.png` and talk through the three panels. |
| Running long | Skip the `params.yaml` and log cells (6:30–7:45); keep the public-file cell. |

## Likely questions

- *Is the displacement reversible?* Not without the random seed and the true data. Keep the seed private, and don't publish distances.
- *Which admin level should I use?* The level of the admin codes you publish with the survey.
- *Does it protect against all re-identification?* No. It protects the coordinates; review every other column too (village names, rare attributes). The UNSD guidance covers measuring disclosure risk.
- *Why 10% at 10 km when DHS uses 1%?* A deliberate choice: with 1%, almost every rural point is known to be within 5 km of the truth. Set `rural_extra_proportion=0.01` to match DHS exactly; `params.yaml` records which was used.
- *Why do points move further than under DHS?* We spread points evenly over the area of the circle; DHS draws the distance uniformly, which piles points up near the true location. Average urban move: about 1.3 km here vs 1.0 km under DHS. Also deliberate, and documented on the Methodology page.
- *Households or clusters?* Every row is displaced independently; for DHS-style releases, compute cluster points first.
