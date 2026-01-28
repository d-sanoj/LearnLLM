# Course tasks. Activate a module's virtual environment first.
MODULE ?=

.PHONY: verify lint check
verify:  ## run every lesson's tests twice (optionally MODULE=00-orientation)
	python scripts/verify_lessons.py $(if $(MODULE),--module $(MODULE),)

lint:  ## style and import checks on the shared scripts
	ruff check scripts
	ruff format --check scripts

check: lint verify  ## everything
