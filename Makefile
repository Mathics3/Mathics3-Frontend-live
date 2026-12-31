.PHONY: all clean clean-serve distclean dist-html register-kernel serve runserver pypidide-static-files

# NOTEBOOK_VERSION: Mathics3-Frontend-notebooks version. The wheel name has this number in it.

PYTHON     ?= python3
HTTP_PORT  ?= 8000
OUT_DIR    ?= pyodide-files

STATIC_HTML := static/about.html static/index.html
DIST_HTML   := $(patsubst static/%,$(OUT_DIR)/%,$(STATIC_HTML))
STATIC_CSS  := static/header.css
DIST_CSS    := $(patsubst static/%,$(OUT_DIR)/%,$(STATIC_CSS))

NAV_index := shell
NAV_about := about


#: Reinstall all pyodide modules from development sources
all:
	OUT_DIR=$(OUT_DIR) bash ./admin-tools/build-dev.sh
	$(MAKE) $(DIST_HTML) $(DIST_CSS) $(OUT_DIR)/info.html $(OUT_DIR)/jupyter-lite.json

#: Preprocess Python information, and headers and footers to create static files (HTML + css)
pyodide-static-files: $(DIST_HTML) $(DIST_CSS) $(OUT_DIR)/info.html

#: Preprocess Python information, and headers and footers to create static HTML
dist-html: $(DIST_HTML) $(OUT_DIR)/info.html

#: Inject shared header/footer partials into static HTML pages
$(DIST_HTML): $(OUT_DIR)/%.html: static/%.html static/partials/header.html static/partials/footer.html | $(OUT_DIR)
	$(PYTHON) ./admin-tools/inject-chrome.py \
		--input $< \
		--output $@ \
		--active-nav $(NAV_$*)

#: Static pattern rule: copy static CSS files into $(OUT_DIR)/
$(DIST_CSS): $(OUT_DIR)/%.css: static/%.css | $(OUT_DIR)
	cp -fv $< $@

$(OUT_DIR):
	mkdir -p $@

$(OUT_DIR)/jupyter-lite.json: | $(OUT_DIR)
	jupyter lite build --contents content --output-dir $(OUT_DIR) --piplite-wheels "pypi/*.whl"

#: Create the Build Information page ($(OUT_DIR)/info.html)
$(OUT_DIR)/info.html: | $(OUT_DIR)
	$(PYTHON) ./admin-tools/generate-info-html.py --output $@

register-kernel:
	$(PYTHON) ./install-kernel.py

#: Remove Jupyter Cache files
clean-static-files:
	rm -vf $(DIST_HTML) $(DIST_CSS) $(OUT_DIR)/info.html || true

#: Remove Jupyter Cache files
clean:
	jupyter lite doit clean
	rm -rvf _output .jupyterlite.doit.db

distclean: clean
	rm -rf dist $(OUT_DIR) git-devel

#: Start a HTTP webserver running Mathics3-live
runserver serve: pyodide-static-files
	$(PYTHON) -m http.server $(HTTP_PORT) --directory $(OUT_DIR)

#: Clean Jupyter cache and start an HTTP webserver running Mathics3-live
clean-serve: clean serve
