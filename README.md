# Mathics3 Live

![screenshot](./screenshot.png)

This is the code for that runs [Mathics3 live](https://play.mathics3.org).

## Requirements

JupyterLite is being tested against modern web browsers:

- Firefox 90+
- Chromium 89+
- Brave 1.101.68+

## Installing and running locally

On Ubuntu, install the following packages:

```console
sudo apt install libarchive-dev tesseract-ocr
```

### Install in a virtual Python environment

To install this code in a virtual Python environment:
```console
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Alternatively, you can use pyenv:
```console
pyenv local 3.14 # or whatever Python you use
pip install -r requirements.txt
```

Setting up the Python environment needs to be done _per Python release installation_.

**Note**: If you want to upgrade to a newer version of Python...

(Re)Register this virtual environment as a Jupyter kernel:
```
python -m ipykernel install --user --name mathics3_env --display-name "Python 3.xx (mathics3)"
```

### Building using development versions for programs in Mathics3

The time between releases is often great and the API has been changing quite a bit. So often, I've wanted to install from the development versions on GitHumb


Here, install using the `admin-tools/build-dev.sh` script.
Look at that and see what development packages you want.

Adjust the lines

```
repos=(
  "https://github.com/Mathics3/Mathics3-scanner.git"
  "https://github.com/Mathics3/mathics-core.git"
  "https://github.com/Mathics3/Mathics3-Frontend-notebooks.git@revise-for-3.15-etc"
  "https://github.com/Mathics3/Mathics3-Module-Base"
  "https://github.com/Mathics3/Mathics3-Module-networkx"
  "https://github.com/Mathics3/Mathics3-Module-nltk"
)
```

Then run the code:

```
bash admin-tools/build-dev.sh
```


### Running once the pyiodide Mathics3 kernel has been built

Once the virtual environment has been set up with the packages installed, to run the server:

```console
make serve
```

## Making changes

### Changes in this Mathics3-live

If `index.html` is updated or possibly other changes, the JupyterLite cache, `.jupyterlite.doit.db` may need to be removed.

```console
make clean-serve
```

will both start the server after first removing the JupyterLite cache.

## How this code works

[Mathics live](https://play.mathics3.org) are served by GitHub Pages, via a GitHub workflows deploy hook.
The front-end code is in the repostiory Mathics3-Frontend-notebooks runs inside a jupyter-lite kernel. Underneath, the Mathics3 Python core and Mathics3 modules run in the browser translated via WebAssembly by pyodide.

The Jupyterlite kernel gets built in in `.jupyterlite.doit.db`. The `dist` directory contains all of web and javascript files used to serve web pages. Of particular note `web/pypi` contains custom Python wheels for Mathics3.

The develop, I find it helpful to build the pyodide kernel extension, then run both this extension locally inside pyodide. Also helpful is to run in pyodide a jupyter console or a jupyter lab.


## Further Information and Updates

For more info, keep an eye on the JupyterLite documentation:

- Deployment: https://jupyterlite.readthedocs.io/en/latest/quickstart/deploy.html
- How-to Guides: https://jupyterlite.readthedocs.io/en/latest/howto/index.html
- Reference: https://jupyterlite.readthedocs.io/en/latest/reference/index.html
