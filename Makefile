OUT := build
.DEFAULT_GOAL := edition27
.PHONY: edition27 edition27-check test site
$(OUT):
	mkdir -p $(OUT)

E27_BASE_PYTHON ?= python3.14
E27_PYTHON := $(OUT)/e27env/bin/python
$(OUT)/e27env/.ready: edition27/requirements.txt | $(OUT)
	test -x $(E27_PYTHON) || $(E27_BASE_PYTHON) -m venv $(OUT)/e27env
	$(E27_PYTHON) -m pip install -r $<
	touch $@

edition27/browser/node_modules/.ready: edition27/browser/package.json edition27/browser/package-lock.json
	npm ci --prefix edition27/browser
	touch $@

edition27: $(OUT)/e27env/.ready edition27/browser/node_modules/.ready
	$(E27_PYTHON) edition27/build.py all

edition27-check: $(OUT)/e27env/.ready
	$(E27_PYTHON) edition27/build.py check


test: edition27/browser/node_modules/.ready
	node edition27/browser/test.mjs

site: $(OUT)/e27env/.ready edition27/browser/node_modules/.ready
	$(E27_PYTHON) edition27/build.py gallery
	cp -R build/stationery-studio/. docs/
