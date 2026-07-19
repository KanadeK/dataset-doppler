.PHONY: verify demo package release-check

verify:
	python scripts/verify.py

demo:
	python scripts/generate_sample_data.py
	python scripts/demo.py
	python scripts/generate_demo_asset.py

package:
	python scripts/package_release.py

release-check:
	python scripts/release_check.py
