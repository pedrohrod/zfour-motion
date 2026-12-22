PYTHON ?= python3
CXX ?= g++
.PHONY: base full check check-all export test check-themes dist dist-check
tracer.so: tracer.cpp
	$(CXX) -std=c++17 -O3 -ffast-math -shared -fPIC $< -o $@
base: tracer.so
	$(PYTHON) render.py
	$(PYTHON) export.py
full: tracer.so
	$(PYTHON) expanded.py
	$(PYTHON) export.py --all
check: tracer.so
	$(PYTHON) validate.py
check-all: tracer.so
	$(PYTHON) validate.py --all
export: tracer.so
	$(PYTHON) export.py
test: tracer.so
	$(PYTHON) -m unittest discover -s tests -t . -v
check-themes: tracer.so
	$(PYTHON) validate.py --dir themes/light
	$(PYTHON) validate.py --dir themes/dark
dist:
	$(PYTHON) dist.py
dist-check:
	$(PYTHON) -m unittest tests.test_dist -v
