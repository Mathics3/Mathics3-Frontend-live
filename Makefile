.PHONY: all clean clean-serve distclean dist-html register-kernel serve runserver pypidide-static-files

# NOTEBOOK_VERSION: Mathics3-Frontend-notebooks version. The wheel name has this number in it.

PYTHON     ?= python3
HTTP_PORT  ?= 8000
PYODIDE_DIST    ?= pyodide-files

STATIC_HTML := static/about.html static/index.html
DIST_HTML   := $(patsubst static/%,$(PYODIDE_DIST)/%,$(STATIC_HTML))
STATIC_CSS  := static/header.css
DIST_CSS    := $(patsubst static/%,$(PYODIDE_DIST)/%,$(STATIC_CSS))

NAV_index := shell
NAV_about := about


#: Reinstall all pyodide modules from development sources
all:
	PYODIDE_DIST=$(PYODIDE_DIST) bash ./admin-tools/build-dev.sh
	$(MAKE) $(DIST_HTML) $(DIST_CSS) $(PYODIDE_DIST)/info.html $(PYODIDE_DIST)/jupyter-lite.json

#: Preprocess Python information, and headers and footers to create static files (HTML + css)
pyodide-static-files: $(DIST_HTML) $(DIST_CSS) $(PYODIDE_DIST)/info.html

#: Preprocess Python information, and headers and footers to create static HTML
dist-html: $(DIST_HTML) $(PYODIDE_DIST)/info.html

#: Inject shared header/footer partials into static HTML pages
$(DIST_HTML): $(PYODIDE_DIST)/%.html: static/%.html static/partials/header.html static/partials/footer.html | $(PYODIDE_DIST)
	$(PYTHON) ./admin-tools/inject-chrome.py \
		--input $< \
		--output $@ \
		--active-nav $(NAV_$*)

#: Static pattern rule: copy static CSS files into $(PYODIDE_DIST)/
$(DIST_CSS): $(PYODIDE_DIST)/%.css: static/%.css | $(PYODIDE_DIST)
	cp -fv $< $@

$(PYODIDE_DIST):
	mkdir -p $@

$(PYODIDE_DIST)/jupyter-lite.json: | $(PYODIDE_DIST)
	jupyter lite build --contents content --output-dir $(PYODIDE_DIST)

#: Create the Build Information page ($(PYODIDE_DIST)/info.html)
$(PYODIDE_DIST)/info.html: | $(PYODIDE_DIST)
	$(PYTHON) ./admin-tools/generate-info-html.py --output $@

register-kernel:
	$(PYTHON) ./install-kernel.py

#: Remove Jupyter Cache files
clean-static-files:
	rm -vf $(DIST_HTML) $(DIST_CSS) $(PYODIDE_DIST)/info.html || true

#: Remove Jupyter Cache files
clean:
	jupyter lite doit clean --output-dir $(PYODIDE_DIST); \
	rm -rvf _output .jupyterlite.doit.db

distclean: clean
	rm -rf dist $(PYODIDE_DIST) git-devel

#: Start a HTTP webserver running Mathics3-live
runserver serve: pyodide-static-files
	$(PYTHON) -m http.server $(HTTP_PORT) --directory $(PYODIDE_DIST)

#: Clean Jupyter cache and start an HTTP webserver running Mathics3-live
clean-serve: clean serve
