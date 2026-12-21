PYTHON ?= python3
CXX ?= g++
.PHONY: base full check check-all export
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
