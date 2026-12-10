#!/bin/sh
# Run the unit tests of every shipped skill: `python3 -m unittest` inside each skills/*/scripts folder
# that has test_*.py files.

set -eu
cd "$(git rev-parse --show-toplevel)"
export PYTHONDONTWRITEBYTECODE=1

folders=$(git -c core.quotePath=false ls-files --cached --others --exclude-standard 'skills/*/scripts/test_*.py' |
	sed 's|/[^/]*$||' | sort -u)
[ -n "$folders" ] || { echo "run-skill-tests: no tests found"; exit 0; }

failed=""
newline='
'
IFS=$newline
for folder in $folders; do
	echo "== $folder"
	if ! (cd "$folder" && python3 -m unittest discover -s . -p 'test_*.py'); then
		failed="$failed $folder"
	fi
done
unset IFS

if [ -n "$failed" ]; then
	echo "run-skill-tests: failures in:$failed" >&2
	exit 1
fi
echo "run-skill-tests: all skill tests pass."
