# Demo script — "Enriching Household Surveys with Geographic Insights While Protecting Respondent Privacy"

Slot: 1:00–1:10 (10 min). Notebook: `notebooks/spatial_anonymization_quickstart.ipynb`. All data synthetic.
Offline fallback: `notebooks/usage_examples.ipynb` (same sample, static maps, no internet needed).

## Before the session (do this at your desk, online)

- [ ] Fresh environment, install from GitHub `main` exactly as the slide says; open
      `notebooks/spatial_anonymization_quickstart.ipynb` and run *Restart & Run All* once (about 15 s).
- [ ] Open the Codespaces badge from the README yourself and check the notebook runs there, so you
      know what attendees will see.
- [ ] The interactive maps need internet for the basemaps (satellite, light grey, streets).
      Everything else runs offline. Test on the venue wifi if you can.
- [ ] Zoom the notebook to ~150%; collapse the file browser.
- [ ] **Close anything with real data**: OneDrive folders, other notebooks, terminals with real paths.
- [ ] Keep open, in tabs: the interactive notebook · `notebooks/usage_examples.ipynb` (offline
      fallback) · `docs/assets/demo/before_after.png`.
- [ ] Don't clear outputs. If a cell fails live, scroll: the saved output is right there.

## At the start of the session (before the first talk)

Show the QR/README slide for 30 seconds and say:

"If you'd like to run the demo yourself later, open the README now and click **Open in GitHub
Codespaces**. It needs a free GitHub account and takes a couple of minutes to build, so start it
now and it'll be ready by 1:00. When it opens, choose the interactive demo notebook and *Run All*.
No account? The **Binder** badge works too, it's just slower."

Notes for you: a codespace stops after 30 minutes idle; attendees can reopen it from
github.com/codespaces and it resumes in seconds. Codespaces on organisation-managed GitHub accounts
may be disabled; personal accounts include free monthly hours.

## Script

**0:00–0:45 · Frame (slide still up, then switch to the notebook)**
"You've seen why we displace coordinates. Let me show you what it takes to do it: one function
call, on a laptop, no ArcGIS. Everything you'll see is synthetic: 200 random points placed where
people live in Zomba, Malawi. No real household is on this screen. If you started a codespace
earlier, you can follow along."

**0:45–2:30 · The inputs (sections 1–2: setup, load, inputs map)**
Click: run the setup and load cells, then the inputs map.
"Three inputs, all shipped with the package: survey points with an urban/rural flag, admin
boundaries (the traditional authorities of Zomba plus the city), and a WorldPop population grid."
On the map: "Purple is urban, in Zomba City; blue is rural. The orange shading is population
density, on satellite imagery." Zoom into the city to show buildings, then back out.
"Two rows have GPS errors, swapped latitude and longitude, and a point outside the district, like
real data. Watch what happens to them."

**2:30–5:00 · Fixed radius by class, the DHS-style preset (section 3)**
Click: run the `anonymize_survey_coordinates(...)` cell.
"This is the call we used for Malawi IHS6: DHS method, stay inside admin level 3."
Point at the config box: "2 km urban, 5 km rural, and 10% of rural points up to 10 km. DHS uses 1%
there; we use 10% on purpose, and it's one parameter to match DHS."
Click: run the before/after map. Turn on **Maximum radius**.
"Orange is the true location, never published. Teal is what gets published. The grey line is how
far it moved, and the dashed circle is the limit. A candidate that lands outside its own admin unit
is redrawn, so the published point never contradicts the survey's admin codes."
Click: run the distance table. "Urban about 1.3 km on average, never more than 2. Rural about 3.2.
16 of 160 rural points got the 10 km radius."

**5:00–7:30 · Population-adaptive radius, experimental (section 4)**
"A fixed radius treats a village in a crowded valley and an isolated homestead alike. This option
grows each point's circle in 250 m steps until at least 5,000 people live inside it."
Click: run the population-adaptive cell, then the map. Turn on **Radius found**.
"In Zomba City the circles are tiny, half a kilometre, because 5,000 people live close by. Out in
the villages they grow to 2 km, up to almost 5 km where people are sparse."
Click: run the comparison table. "Urban median 0.5 km instead of 2; rural median 2 km instead of 5."
"It's experimental: in this version the point moves to the edge of the circle rather than anywhere
inside it, so use it to explore, not yet for a release."

**7:30–9:00 · The file you publish (section 5)**
Click: run the public-file cell.
"This is the file you release: your variables plus the displaced coordinates. True coordinates in
the file: False. None of the QA columns either; the distance moved, for instance, would put the true
point on a circle."
Click: run the log cell. "And every run leaves a record: the exact settings in `params.yaml`, and a
log. Here are the two GPS errors, dropped and logged, not silently lost."

**9:00–10:00 · How to start (back to the QR slide)**
"If your codespace is ready, scroll to *Try it yourself*: change `rural_extra_proportion` or
`min_population` and run it again. Otherwise, `pip install` from GitHub and open this notebook from
the docs site, under Getting started → Quickstart with synthetic data. The 'Use it on your own survey' page is a checklist from cleaning GPS
to release. Status: version 0.1, the DHS method is in production use, the population-adaptive option
is experimental. Happy to take questions."

## If something breaks

| Problem | Do this |
| --- | --- |
| A cell errors | Don't re-run; scroll to the saved output and keep talking. |
| Maps show grey tiles (no internet) | The points and circles still draw. Switch to `notebooks/usage_examples.ipynb`, which has static maps and runs offline. |
| Kernel won't start | Terminal: `python demo/run_demo.py`; then open `demo_outputs/before_after.png`. |
| Laptop/projector issue | Show `docs/assets/demo/before_after.png` and talk through it. |
| Running long | Skip the comparison table and the log cell; keep the public-file cell. |
| Attendee's codespace won't start | Binder badge, or the docs page (Getting started → Quickstart with synthetic data) to browse the saved maps. |

## Likely questions

- *Is the displacement reversible?* Not without the random seed and the true data. Keep the seed private, and don't publish distances.
- *Which admin level should I use?* The level of the admin codes you publish with the survey.
- *Does it protect against all re-identification?* No. It protects the coordinates; review every other column too (village names, rare attributes). The UNSD guidance covers measuring disclosure risk.
- *Why 10% at 10 km when DHS uses 1%?* A deliberate choice: with 1%, almost every rural point is known to be within 5 km of the truth. Set `rural_extra_proportion=0.01` to match DHS exactly; `params.yaml` records which was used.
- *Why do points move further than under DHS?* We spread points evenly over the area of the circle; DHS draws the distance uniformly, which piles points up near the true location. Also deliberate, and documented on the Methodology page.
- *Isn't a small circle in the city less private?* The circle is set by people, not distance: every circle holds at least 5,000 people, whether that takes half a kilometre in Zomba City or nearly 5 km in a sparse rural area.
- *Where does the population data come from?* WorldPop 2025, public, 100 m. You can pass any population raster.
- *Households or clusters?* Every row is displaced independently; for DHS-style releases, compute cluster points first.
