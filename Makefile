.PHONY: all clean clean-serve serve runserver

# NOTEBOOK_VERSION Mathics3-Frontend-notebooks version. The wheel name has this number in it.
NOTEBOOK_VERSION ?= 1.0.2.dev0
WHEEL_NAME=mathics3_frontend_notebooks-$(NOTEBOOK_VERSION)-py3-none-any.whl
NOTEBOOK_WHEEL=pypi/$(WHEEL_NAME)
WHEELS=mathics3-10.0.2.dev0-py3-none-any.whl mathics3_frontend_notebooks-1.0.2.dev0-py3-none-any.whl mathics3_module_base-10.0.0.dev0-py3-none-any.whl mathics3_module_networkx-10.0.0-py3-none-any.whl mathics3_module_nltk-10.0.0-py3-none-any.whl mathics3_scanner-10.0.1-py3-none-any.whl

PYTHON ?= python3
HTTP_PORT ?= 8000


#: Build everything
# all: clean $(NOTEBOOK_WHEEL)
# 	jupyter lite build --contents content --output-dir dist
# 	cp -f index.html dist/index.html
all: clean
	jupyter lite build --contents content --output-dir dist
	cp -f index.html dist/index.html

register-kernel:
	$(PYTHON3) ./install-kernel.py

#: Remove Jupyter Cache file
clean:
	jupyter lite doithtmlclean
	rm -fr _output || true
	rm .jupyterlite.doit.db || true;


#: Make Build everything
$(NOTEBOOK_WHEEL):
	cd Mathics3-Frontend-notebooks && python3 -m build
	cp -f Mathics3-Frontend-notebooks/dist/$(WHEEL_NAME) $@

#: Start a HTTP webserver running Mathics3-live
runserver serve: all
	cd dist && python3 -m http.server $(HTTP_PORT)

#: Clean Jupyter cache and start a HTTP webserver running Mathics3-live
clean-serve: all serve
