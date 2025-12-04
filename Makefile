# Course tasks. Activate a module's virtual environment first.
MODULE ?=

.PHONY: verify
verify:  ## run every lesson's tests twice (optionally MODULE=00-orientation)
	python scripts/verify_lessons.py $(if $(MODULE),--module $(MODULE),)
