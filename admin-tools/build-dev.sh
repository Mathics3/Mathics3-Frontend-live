#!/usr/bin/env bash
# Built by checking out development branches

: "${MAKE:=make}"

script_dir=${BASH_SOURCE[0]}
if [[ $0 != $script_dir ]] ; then
    echo "This script should not be *sourced* but run via bash"
    exit 1
fi

old_python=$(which python)

set -euo pipefail

set -xv
# This is the GitHub repo URLs to pull from and then build.
repos=(
  "https://github.com/Mathics3/Mathics3-scanner.git"
  "https://github.com/Mathics3/mathics-core.git"
  "https://github.com/Mathics3/Mathics3-Frontend-notebooks.git"
  # "https://github.com/Mathics3/Mathics3-Module-Base"
  # "https://github.com/Mathics3/Mathics3-Module-networkx"
  # "https://github.com/Mathics3/Mathics3-Module-nltk"
)

cd $(dirname ${BASH_SOURCE[0]})/..
root_dir=$(pwd)
pyodide_dist_dir=${root_dir}/pyodide-files
pypi_dir="${root_dir}/pypi"
devel_dir=${root_dir}/git-devel

typeset -i REINITIALIZE_VIRTUAL_ENV=0

if ((REINITIALIZE_VIRTUAL_ENV)); then
    if [[ -d .venv ]]; then
	rm -fr .venv
    fi
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -U pip libarchive-c
    pip install -r requirements.txt
fi


# This is a hack
pip install Mathics3-Scanner

if [[ ! -d ${devel_dir} ]]; then
    mkdir $devel_dir
fi


for spec in "${repos[@]}"; do
  url="${spec%@*}"
  branch=""
  if [[ "$spec" == *@* ]]; then
    branch="${spec#*@}"
  fi

  repo_dir="${devel_dir}/$(basename "${url%.git}")"

  cd "$devel_dir"
  if [[ ! -d "$repo_dir/.git" ]]; then
    if [[ -n "$branch" ]]; then
      git clone --depth 1 --branch "$branch" --single-branch "$url" "$repo_dir"
    else
      git clone --depth 1 "$url" "$repo_dir"
    fi
  else
      cd "$repo_dir"
      git pull --rebase origin HEAD
  fi

  cd "$repo_dir"
  ${MAKE}
  python3 -m build --wheel

  shopt -s nullglob
  wheels=(dist/*.whl)
  shopt -u nullglob

  if ((${#wheels[@]} == 0)); then
    echo "No wheel found in $repo_dir/dist" >&2
    exit 1
  fi

  cp -fv "${wheels[@]}" "$pypi_dir/"
done

# Finish up
cd $root_dir
PYTHON=$(which python)

# FIXME
# The following two commands should not be unnecessary
jupyter lite build --contents content --output-dir pyodide-files

${MAKE} static-files

${PYTHON} admin-tools/generate-info-html.py

${PYTHON} ./admin-tools/inject-chrome.py \
	--input static/index.html \
	--output pyodide-files/index.html \
	--active-nav shell

${PYTHON} ./admin-tools/inject-chrome.py \
	--input static/about.html \
	--output pyodide-files/about.html \
	--active-nav shell

ls -l ${pyodide_dist_dir}/*.{html,css}

if [[ $old_python !=  ${PYTHON} ]]; then
    echo "Remember to run source .venv/bin/activate"
fi
