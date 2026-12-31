.PHONY: all clean clean-serve distclean register-kernel serve runserver static-files

# NOTEBOOK_VERSION: Mathics3-Frontend-notebooks version. The wheel name has this number in it.

PYTHON ?= python3
HTTP_PORT ?= 8000
STATIC_HTML := static-html/about.html static-html/index.html
DIST_HTML   := $(patsubst static-html/%,dist/%,$(STATIC_HTML))
STATIC_CSS  := static-html/header.css
DIST_CSS    := $(patsubst static-html/%,dist/%,$(STATIC_CSS))
NAV_index := shell
NAV_about := about


#: Reinstall all pyodide modules from development sources
all:
	bash ./admin-tools/build-dev.sh
	$(MAKE) static-files dist/jupyter-lite.json

dist/jupyter-lite.json:
	jupyter lite build --contents content --output-dir dist

#: Ensure static HTML and CSS files are installed
static-files: $(DIST_HTML) $(DIST_CSS)


#: copy static HTML with the standard header and footer into dist/
$(DIST_HTML): dist/%.html: static-html/%.html static-html/partials/header.html static-html/partials/footer.html | dist
	$(PYTHON) ./admin-tools/inject-chrome.py \
		--input $< \
		--output $@ \
		--active-nav $(NAV_$*)

#: Static pattern rule: copy static CSS files into dist/
$(DIST_CSS): dist/%.css: static-html/%.css | dist
	cp -fv $< $@

dist:
	mkdir -p $@

dist/jupyter-lite.json: | dist
	jupyter lite build --contents content --output-dir dist

#: Create the Build Information page (dist/info.html)
dist/info.html: | dist
	$(PYTHON) ./admin-tools/generate-info-html.py

register-kernel:
	$(PYTHON) ./install-kernel.py

#: Remove Jupyter Cache files
clean:
	jupyter lite doit clean
	rm -rf _output .jupyterlite.doit.db

distclean: clean
	rm -rf dist git-devel

#: Start a HTTP webserver running Mathics3-live
runserver serve: all
	$(PYTHON) -m http.server $(HTTP_PORT) --directory dist

#: Clean Jupyter cache and start an HTTP webserver running Mathics3-live
clean-serve: clean serve
