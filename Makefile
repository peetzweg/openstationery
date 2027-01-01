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
	node edition27/browser/related.test.mjs
	node edition27/browser/community.test.mjs
	node edition27/browser/photo.test.mjs
	node edition27/browser/preview.test.mjs
	node edition27/browser/notebook.test.mjs
	node edition27/browser/metadata.test.mjs
	node edition27/browser/mockup.test.mjs
	node edition27/browser/public.test.mjs
	node edition27/browser/language.test.mjs
	node edition27/browser/filters.test.mjs

site: $(OUT)/e27env/.ready edition27/browser/node_modules/.ready
	$(E27_PYTHON) edition27/build.py gallery
	cp -R build/openstationery/. docs/
	node edition27/browser/cards.mjs

.PHONY: web social test-worker check-sharing pages
web: $(OUT)/e27env/.ready edition27/browser/node_modules/.ready
	$(E27_PYTHON) edition27/web.py
	node edition27/browser/cards.mjs

social: edition27/browser/node_modules/.ready
	node edition27/browser/cards.mjs
	node edition27/browser/film.mjs

worker/node_modules/.ready: worker/package.json worker/package-lock.json
	npm ci --prefix worker
	touch $@

test-worker: worker/node_modules/.ready edition27/browser/node_modules/.ready
	npm --prefix worker test
	cd worker && node --test browser.test.mjs

check-sharing:
	node edition27/browser/metadata.test.mjs

pages: check-sharing worker/node_modules/.ready
	worker/node_modules/.bin/wrangler pages deploy docs --project-name=openstationery --branch=main

.PHONY: preflight proof
preflight: $(OUT)/e27env/.ready
	$(E27_PYTHON) edition27/manifest.py
	$(E27_PYTHON) edition27/test_manifest.py
	$(E27_PYTHON) edition27/preflight.py $(SERIES)

proof: $(OUT)/e27env/.ready
	test -n "$(SERIES)"
	$(E27_PYTHON) edition27/build.py proof $(SERIES)
