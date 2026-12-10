#!/bin/sh
# Privacy guard: fail when the path or the content of a shipped file matches a private term.
#
#   sh scripts/check-private-terms.sh            files git would ship: tracked, plus untracked files .gitignore lets in
#   sh scripts/check-private-terms.sh --staged   the staged version of every staged file (pre-commit hook)
#
# Patterns are extended regular expressions, one per line, matched case-insensitively. They are read from
# scripts/private-terms.txt, scripts/private-terms.local.txt (ignored by git) and $PRIVATE_TERMS_FILE when set.
# Only the matched text is printed, never whole lines.

set -euf # -f: file names are split on newlines below and must never be globbed

mode=shipped
case ${1:-} in
--staged) mode=staged ;;
'') ;;
*) echo "usage: sh scripts/check-private-terms.sh [--staged]" >&2; exit 2 ;;
esac

cd "$(git rev-parse --show-toplevel)"
patterns=$(mktemp "${TMPDIR:-/tmp}/private-terms.XXXXXX")
trap 'rm -f "$patterns"' EXIT
trap 'exit 130' INT TERM

for file in scripts/private-terms.txt scripts/private-terms.local.txt ${PRIVATE_TERMS_FILE:+"$PRIVATE_TERMS_FILE"}; do
	if [ -f "$file" ]; then
		# Strip CR so a pattern file saved or pasted with CRLF line endings still matches.
		tr -d '\r' <"$file" | grep -v -e '^[[:space:]]*#' -e '^[[:space:]]*$' >>"$patterns" || true
	fi
done
if [ ! -s "$patterns" ]; then
	echo "check-private-terms: no patterns found in scripts/private-terms.txt" >&2
	exit 2
fi
# grep exits 2 on an invalid pattern; the per-file greps below would then pass every file silently.
pattern_status=0
printf 'x\n' | grep -q -i -E -f "$patterns" || pattern_status=$?
if [ "$pattern_status" -gt 1 ]; then
	echo "check-private-terms: a pattern is not a valid extended regular expression (see the grep error above)" >&2
	exit 2
fi

if [ "$mode" = staged ]; then
	files=$(git -c core.quotePath=false diff --cached --name-only --diff-filter=ACMR)
else
	files=$(git -c core.quotePath=false ls-files --cached --others --exclude-standard)
fi

found=0
checked=0
newline='
'
IFS=$newline
for file in $files; do
	case $file in
	scripts/private-terms.txt) continue ;;
	scripts/private-terms.local.txt)
		# Listed only when tracked or force-added: it holds the private terms themselves.
		echo "$file: holds private terms and must never be committed" >&2
		found=1
		continue ;;
	esac
	if [ "$mode" = shipped ] && [ ! -f "$file" ]; then
		continue
	fi
	checked=$((checked + 1))
	if printf '%s\n' "$file" | grep -q -i -E -f "$patterns"; then
		echo "$file: the path matches a private term" >&2
		found=1
	fi
	if [ "$mode" = staged ]; then
		matches=$(git show ":$file" | grep -n -o -i -I -E -f "$patterns" || true)
	else
		matches=$(grep -n -o -i -I -E -f "$patterns" -- "$file" || true)
	fi
	if [ -n "$matches" ]; then
		printf '%s\n' "$matches" | awk -v file="$file" '{ print file ":" $0 }' >&2
		found=1
	fi
done
unset IFS

if [ "$found" = 1 ]; then
	echo "check-private-terms: private terms found (patterns: scripts/private-terms.txt). Remove them before publishing." >&2
	exit 1
fi
echo "check-private-terms: $checked $mode file(s) are clean."
