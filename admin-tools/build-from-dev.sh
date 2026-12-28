#!/usr/bin/env bash
# Check out main branch and dependent development main branches
script_dir=${BASH_SOURCE[0]}
if [[ $0 != $script_dir ]] ; then
    echo "This script should not be *sourced* but run via bash"
    exit 1
fi

set -euo pipefail

repos=(
  "https://github.com/Mathics3/Mathics3-scanner.git"
  "https://github.com/Mathics3/mathics-core.git"
  "https://github.com/Mathics3/Mathics3-Frontend-notebooks.git@revise-for-3.15-etc"
)

cd $(dirname ${BASH_SOURCE[0]})/..
root_dir=$(pwd)
pypi_dir="${root_dir}/pypi"
devel_dir=${root_dir}/git-devel

typeset -i REINITIALIZE_VIRTUAL_ENV=0

if ((REINITIALIZE_VIRTUAL_ENV)); then
    if [[ -d .venv ]]; then
	rm -fr .venv
    fi
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -U pip
    pip install -r requirements.txt
fi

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
      git pull origin HEAD
  fi

  cd "$repo_dir"
  make
  pip install -e .[full]
  python3 -m build --wheel

  shopt -s nullglob
  wheels=(dist/*.whl)
  shopt -u nullglob

  if ((${#wheels[@]} == 0)); then
    echo "No wheel found in $root_dir/$repo_dir/dist" >&2
    exit 1
  fi

  cp -f "${wheels[@]}" "$pypi_dir/"
done

echo "Remember to run source .venv/bin/activate"
