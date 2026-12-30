SHELL := /bin/bash
.PHONY: srpm

spec ?= riseup-vpn.spec
outdir ?= .

UPSTREAM_NAME := bitmask-vpn
UPSTREAM_URL  := https://github.com/leapcode/$(UPSTREAM_NAME)
VERSION       := $(shell awk '/^Version:/ {print $$2; exit}' $(spec))
TARBALL       := $(UPSTREAM_NAME)-$(VERSION).tar.gz
SOURCE_URL    := $(UPSTREAM_URL)/archive/$(VERSION)/$(TARBALL)

srpm:
	@set -euo pipefail; \
	mkdir -p "$(outdir)"; \
	if [ ! -f "$(TARBALL)" ]; then \
		echo "Downloading $(SOURCE_URL)..."; \
		curl -fL --retry 3 --retry-delay 2 -o "$(TARBALL)" "$(SOURCE_URL)"; \
	fi; \
	gzip -t "$(TARBALL)"; \
	rpmbuild -bs \
		--define "_sourcedir $(CURDIR)" \
		--define "_srcrpmdir $(outdir)" \
		"$(spec)"
