.PHONY: all clean clean-serve distclean register-kernel serve runserver

# NOTEBOOK_VERSION Mathics3-Frontend-notebooks version. The wheel name has this number in it.

PYTHON ?= python3
HTTP_PORT ?= 8000


#: Reinstall all pyodide modules from development sources
all: dist/about.html dist/info.html dist/index.html
	bash ./admin-tools/build-dev.sh

dist/jupyter-lite.json:
	jupyter lite build --contents content --output-dir dist

dist/about.html: dist static-html/about.html
	cp -fv static-html/about.html dist/about.html

dist/index.html: dist static-html/index.html
	cp -fv static-html/index.html dist/index.html

#: Create the Build Information page (build.html)
dist/info.html:
	$(PYTHON3) ./admin-tools/generate-info-html.py

register-kernel:
	$(PYTHON3) ./install-kernel.py

#: Remove Jupyter Cache files
clean:
	jupyter lite doithtmlclean
	rm -fr _output || true
	rm .jupyterlite.doit.db || true;

distclean: clean
	rm -fr dist git-devel || true


#: Start a HTTP webserver running Mathics3-live
runserver serve: dist/jupyter-lite.json dist/index.html dist/about.html
	cd dist && python3 -m http.server $(HTTP_PORT)

#: Clean Jupyter cache and start a HTTP webserver running Mathics3-live
clean-serve: all serve
