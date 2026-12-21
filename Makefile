PYTHON ?= python3
CXX ?= g++
.PHONY: base full check check-all export themes check-themes dist dist-check
studio.so: studio.cpp
	$(CXX) -std=c++17 -O3 -ffast-math -shared -fPIC $< -o $@
base: studio.so
	$(PYTHON) render.py
	$(PYTHON) export.py
full: studio.so
	$(PYTHON) expanded.py
	$(PYTHON) export.py --all
check: studio.so
	$(PYTHON) validate.py
check-all: studio.so
	$(PYTHON) validate.py --all
export: studio.so
	$(PYTHON) export.py
themes: studio.so
	ZM_THEME=light $(PYTHON) render.py
	ZM_THEME=dark $(PYTHON) render.py
check-themes: studio.so
	$(PYTHON) validate.py --dir themes/light
	$(PYTHON) validate.py --dir themes/dark
dist:
	$(PYTHON) dist.py
dist-check:
	$(PYTHON) -m unittest tests.test_dist -v
