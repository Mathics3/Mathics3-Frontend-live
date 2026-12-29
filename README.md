# Mathics3 Live

![screenshot](./screenshot.png)

## Requirements

JupyterLite is being tested against modern web browsers:

- Firefox 90+
- Chromium 89+

On Ubuntu, install `libarchive-dev`

```console
sudo apt install libarchive-dev tesseract-ocr
```

## Installing and running locally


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

Change `3.xx` to the new Python version.

Install your local development package again:

```
pip install -r requirements.txt
```

### Installing using development versions for programs in Mathics3

The time between releases is often great and the API has been changing quite a bit. So often, I've wanted to install from the development versions on GitHumb


Here,i nstall using the `admin-tools/built-from-dev.sh` script.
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

### Changes in Mathics3-Frontend-notebooks

You'll need to update the submodule here. One way is just to issue git command like `git pull` inside the `Mathics3-Frontend-notebooks` directory.


## Further Information and Updates

For more info, keep an eye on the JupyterLite documentation:

- Deployment: https://jupyterlite.readthedocs.io/en/latest/quickstart/deploy.html
- How-to Guides: https://jupyterlite.readthedocs.io/en/latest/howto/index.html
- Reference: https://jupyterlite.readthedocs.io/en/latest/reference/index.html
