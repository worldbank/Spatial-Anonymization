# Live demo kit

**Interactive demo:** [`notebooks/spatial_anonymization_quickstart.ipynb`](https://github.com/worldbank/Spatial-Anonymization/blob/main/notebooks/spatial_anonymization_quickstart.ipynb)
shows the inputs on an interactive map (urban/rural points over population density and satellite
imagery), then anonymizes them with a fixed radius and with a population-adaptive radius. Attendees
can run it themselves in Binder, Colab or GitHub Codespaces (badges at the top of the notebook). The maps
need internet for the basemaps; everything else runs offline.

Everything here runs **offline** on the built-in synthetic data (Zomba, Malawi). No real survey
GPS is used anywhere in the demo.

The timed talk track for the 10-minute BBL slot (what to click and say, fallbacks, likely
questions) is in [DEMO_SCRIPT.md](https://github.com/worldbank/Spatial-Anonymization/blob/main/demo/DEMO_SCRIPT.md).

## Before the session (with internet)

```bash
python -m venv .venv && source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install "spatial-anonymization[notebook] @ git+https://github.com/worldbank/Spatial-Anonymization.git"
pip install -r docs/requirements.txt                     # only for the offline docs fallback (plus Quarto: quarto.org)
```

Then, still online, do a full dry run:

```bash
cd notebooks
jupyter notebook usage_examples.ipynb     # Kernel → Restart & Run All (about 5 seconds)
```

Turn off wifi and run it again, to confirm nothing needs the network.

## During the demo

Open `notebooks/usage_examples.ipynb` and run the cells one at a time.

## Fallbacks, in order

1. **Saved outputs.** The notebook is committed with its outputs. If a cell fails, just scroll:
   every result is already there. Don't press *Restart & Clear Output*.
2. **Script.** `python demo/run_demo.py` prints the same results in the terminal and saves the
   map to `demo_outputs/before_after.png`.
3. **Docs site, offline.** From the `docs/` folder, `quarto preview`, then open the Quickstart
   page it serves. Same notebook, rendered, no network needed.
4. **Screenshots.** `docs/assets/demo/inputs.png` and `docs/assets/demo/before_after.png`.
