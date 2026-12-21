#!/bin/bash
# Uploads files to the "screenshots" release and replaces assets with the same
# name. Every workflow uploads only its own file, so parallel runs do not clash.
# Needs GH_TOKEN and GH_REPO.
#
# Usage: scripts/release-upload.sh <file>...

set -e

TAG=screenshots

if ! gh release view "$TAG" > /dev/null 2>&1; then
	# Two workflows may create it at the same time, the second one just fails.
	gh release create "$TAG" --prerelease --title "Screenshots" \
		--notes "Newest screenshots of every workflow, used to build the GitHub Pages site. Replaced by every run on main." \
		|| gh release view "$TAG" > /dev/null
fi

for _ in 1 2 3; do
	gh release upload "$TAG" "$@" --clobber && exit 0
	sleep 5
done
exit 1
