---
title: "Installation"
---

The package runs on Windows, macOS and Linux with Python 3.10 or later. Everything it needs
installs with `pip`, including the geospatial libraries (GDAL ships inside them). You do **not**
need ArcGIS, QGIS or any paid software.

## Quick install

```bash
pip install git+https://github.com/worldbank/Spatial-Anonymization.git
```

This takes a minute or two the first time. It needs `git` on your machine; if you don't have it,
see [Without git](#without-git).

## Step by step (new to Python)

1. **Install Python.** Get Python 3.12 from [python.org](https://www.python.org/downloads/)
   (on Windows, tick *Add python.exe to PATH* in the installer), or install
   [Miniforge](https://github.com/conda-forge/miniforge) if you prefer conda.
2. **Open a terminal.** On Windows, *Command Prompt* or *Anaconda/Miniforge Prompt*; on macOS,
   *Terminal*.
3. **Create a separate environment** for this project, so it doesn't clash with other packages:

::: {.panel-tabset}

## pip / venv

```bash
python -m venv spatial-anon
# Windows:
spatial-anon\Scripts\activate
# macOS / Linux:
source spatial-anon/bin/activate
```

## conda

```bash
conda create -n spatial-anon python=3.12
conda activate spatial-anon
```

:::

4. **Install the package**, plus Jupyter to run the tutorials:

    ```bash
    pip install "spatial-anonymization[notebook] @ git+https://github.com/worldbank/Spatial-Anonymization.git"
    ```

5. **Check it works:**

    ```bash
    python -c "import spatial_anonymization as sa; print(sa.__version__)"
    ```

    You should see `0.1.0`.

6. **Run the quickstart.** Download
   [spatial_anonymization_quickstart.ipynb](https://github.com/worldbank/Spatial-Anonymization/blob/main/notebooks/spatial_anonymization_quickstart.ipynb)
   (or clone the repository), start Jupyter with `jupyter notebook`, open the notebook and run all
   cells. It uses built-in synthetic data; only the map backgrounds need an internet connection.

## Without git

Download the repository as a ZIP from
[GitHub](https://github.com/worldbank/Spatial-Anonymization) (*Code → Download ZIP*), unzip it,
open a terminal in the unzipped folder and run:

```bash
pip install .
```

## For contributors

```bash
git clone https://github.com/worldbank/Spatial-Anonymization.git
cd Spatial-Anonymization
pip install -e ".[dev,notebook]"
pytest
```

To preview the documentation locally, install [Quarto](https://quarto.org/docs/get-started/),
then:

```bash
pip install -r docs/requirements.txt
cd docs
quartodoc build      # generates the API reference pages
quarto preview       # opens the site in your browser
```

## Troubleshooting

**`pip` can't find a wheel for `rasterio`, `pyogrio` or `shapely`.** Your Python is probably too
new or too old for the published wheels. Use Python 3.11–3.13, or install them from conda-forge
first: `conda install -c conda-forge geopandas rasterio`, then install this package with pip.

**Corporate network blocks downloads.** The anonymization itself needs no internet when you
provide your own admin boundaries. Automatic downloads (geoBoundaries, WorldPop, OpenStreetMap)
are optional.

**`SSLError: certificate verify failed` on downloads.** Downloads check SSL certificates. If your
organisation's proxy inspects HTTPS traffic, ask IT for its root certificate (a `.pem` file) and
point Python at it before running, rather than switching verification off:

```bash
export REQUESTS_CA_BUNDLE=/path/to/corporate-ca.pem   # Windows: set REQUESTS_CA_BUNDLE=...
```

**`ImportError` after installing.** Make sure the environment you installed into is the one your
terminal or notebook is using: run `python -c "import sys; print(sys.executable)"`, and in Jupyter
select the matching kernel.
