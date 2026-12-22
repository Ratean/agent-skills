#!/bin/sh
# Install the skills from github.com/Ratean/agent-skills and the third-party skills they use.
#
#   sh install.sh [options]
#   curl -fsSL https://raw.githubusercontent.com/Ratean/agent-skills/main/install.sh | sh -s -- [options]
#
# Run `sh install.sh --help` for the options. POSIX sh; works on macOS and Linux.

if [ -n "${ZSH_VERSION:-}" ]; then emulate sh; fi # run as POSIX sh even when started with zsh
set -eu

usage() {
	cat <<'EOF'
Install the skills from github.com/Ratean/agent-skills and the third-party skills they use.

Usage: sh install.sh [options]

  --skill NAME     Install only this skill and what it needs; repeatable. Default: all skills.
  --agent NAME     Install for this agent (skills CLI --agent: claude-code, codex, cursor,
                   gemini-cli, github-copilot, opencode, ...); repeatable.
                   Default: the agents the skills CLI detects.
  --project        Install into the current project instead of for your user.
  --deps-only      Install only the third-party skills (when ours came from `npx skills add`).
  --no-deps        Do not install third-party skills.
  --required-only  Skip third-party skills that are only optional.
  --target DIR     Copy the skill folders into DIR with git instead of using the skills CLI.
  --dry-run        Print what would run and change nothing.
  --print-data     Print the dependency data in use and exit (for maintainers).
  --force-into-checkout
                   Install even when the skills folder belongs to a checkout of this repository,
                   overwriting its skills with the published ones (for maintainers).
  -h, --help       Show this help.

The skills CLI (`npx skills`, needs Node.js) is used when npx is available. Without npx, or with
--target, every source is cloned with git and its skill folders are copied into DIR
(default: ~/.agents/skills, or ./.agents/skills with --project).
EOF
}

# BEGIN GENERATED DATA: python3 scripts/check-dependencies.py --fix rewrites this block from dependencies.json
EMBEDDED_DATA='
repo Ratean/agent-skills
skill spec spec-shell
skill spec-shell -
skill ticket-spec spec,spec-shell
skill code-review contract-and-schema-design,java-kotlin-development,spec-shell,test
skill investigation -
skill java-kotlin-development contract-and-schema-design,investigation,spec-shell
skill test -
skill contract-and-schema-design investigation,java-kotlin-development
skill web-development spec-shell
skill web-test -
skill web-code-review -
skill product-design spec-shell
skill web-asset-generation -
skill kotlin-multiplatform-development spec-shell
skill kotlin-multiplatform-test spec-shell
skill mobile-code-review kotlin-multiplatform-development,kotlin-multiplatform-test,spec-shell
skill mobile-asset-generation -
dep grilling mattpocock/skills skills/productivity/grilling spec,spec-shell -
dep frontend-design anthropics/skills skills/frontend-design - web-development,product-design
dep playwright openai/skills skills/.curated/playwright - web-development,product-design
dep design-system-patterns wshobson/agents plugins/ui-design/skills/design-system-patterns - web-development
dep interaction-design wshobson/agents plugins/ui-design/skills/interaction-design - web-development
dep web-component-design wshobson/agents plugins/ui-design/skills/web-component-design - web-development
dep web-design-guidelines vercel-labs/agent-skills skills/web-design-guidelines - product-design
dep vercel-react-best-practices vercel-labs/agent-skills skills/react-best-practices - web-development
dep vercel-composition-patterns vercel-labs/agent-skills skills/composition-patterns - web-development
dep ios-design-guidelines ehmo/platform-design-skills skills/ios - product-design
dep android-design-guidelines ehmo/platform-design-skills skills/android - product-design
dep impeccable pbakaus/impeccable .agents/skills/impeccable - product-design
dep ui-research emilkowalski/skills skills/ui-research - product-design
dep break-ui emilkowalski/skills skills/break-ui - product-design
dep emil-design-eng emilkowalski/skills skills/emil-design-eng - product-design
dep mobile-design-ios ivan-magda/mobile-design-skills plugin/skills/mobile-design-ios - product-design
dep mobile-design-android ivan-magda/mobile-design-skills plugin/skills/mobile-design-android - product-design
'
# END GENERATED DATA

say() { printf '%s\n' "$*"; }
warn() { printf 'install.sh: %s\n' "$*" >&2; }
die() { warn "$*"; exit 1; }

# The directory of this script when it runs from a checkout; empty when piped into sh.
script_dir() {
	case $0 in
	*/install.sh) (cd "$(dirname "$0")" && pwd -P) ;;
	install.sh) pwd -P ;;
	esac
}

# Dependency data as lines: `repo OWNER/NAME`, `skill NAME REQUIRES`, `dep NAME REPO PATH REQUIRED_BY OPTIONAL_FOR`.
# Lists are comma-separated, `-` when empty. A checkout's dependencies.json wins over the embedded copy;
# python3 or python reads it, and a missing or broken interpreter (a Windows Store stub) falls back to the copy.
load_data() {
	if [ -n "$SCRIPT_DIR" ] && [ -f "$SCRIPT_DIR/dependencies.json" ]; then
		for python in python3 python; do
			command -v "$python" >/dev/null 2>&1 || continue
			if lines=$("$python" - "$SCRIPT_DIR/dependencies.json" 2>/dev/null <<'PY'
import json, sys
if sys.version_info < (3,):
    sys.exit(1)
with open(sys.argv[1], encoding="utf-8") as file:
    data = json.load(file)
csv = lambda values: ",".join(values) or "-"
print("repo", data["repository"])
for name, entry in data["skills"].items():
    print("skill", name, csv(entry["requires"]))
for entry in data["dependencies"]:
    print("dep", entry["name"], entry["repo"], entry["path"], csv(entry["required_by"]), csv(entry["optional_for"]))
PY
			) && [ -n "$lines" ]; then
				printf '%s\n' "$lines" | tr -d '\r'
				return 0
			fi
		done
	fi
	printf '%s\n' "$EMBEDDED_DATA" | sed '/^$/d'
}

all_skills() { printf '%s\n' "$DATA" | awk '$1 == "skill" { printf "%s ", $2 }'; }
requires_of() { printf '%s\n' "$DATA" | awk -v name="$1" '$1 == "skill" && $2 == name && $3 != "-" { gsub(",", " ", $3); print $3 }'; }

# Close the chosen skills over `requires`, keeping the order of dependencies.json.
resolve_skills() {
	queue=$1
	chosen=" "
	while :; do
		set -- $queue
		[ $# -gt 0 ] || break
		head=$1
		shift
		queue=$*
		case $chosen in *" $head "*) continue ;; esac
		chosen="$chosen$head "
		queue="$queue $(requires_of "$head")"
	done
	SELECTED=""
	for name in $(all_skills); do
		case $chosen in *" $name "*) SELECTED="$SELECTED $name" ;; esac
	done
}

# Third-party skills the selected skills use, as `NAME REPO PATH required|optional`.
needed_deps() {
	printf '%s\n' "$DATA" | awk -v selected=" $SELECTED " -v required_only="$REQUIRED_ONLY" '
		function uses(list,   count, i, names) {
			count = split(list, names, ",")
			for (i = 1; i <= count; i++) if (index(selected, " " names[i] " ")) return 1
			return 0
		}
		$1 == "dep" {
			if (uses($5)) print $2, $3, $4, "required"
			else if (required_only != 1 && uses($6)) print $2, $3, $4, "optional"
		}'
}

# Print a command, then run it unless this is a dry run. Arguments are words without spaces.
run() {
	say "+ $*"
	[ "$DRY_RUN" = 1 ] && return 0
	"$@" </dev/null
}

agents_note() {
	case $1 in
	"$HOME/.agents/skills")
		say "Agents that read $1: Codex, Cline, Warp, Zed, Pi, Kimi Code CLI and Dexto."
		say "Claude Code reads ~/.claude/skills: run again with --target ~/.claude/skills, or symlink the folders." ;;
	"$HOME/.claude/skills") say "Claude Code reads $1." ;;
	*/.agents/skills) say "Project directory read by Codex, Cursor, Gemini CLI, GitHub Copilot, OpenCode, Amp, Cline and others." ;;
	*/.claude/skills) say "Project directory read by Claude Code." ;;
	*) say "Point your agent at $1, or copy or symlink the folders into the directory it reads." ;;
	esac
}

# The checkout of this repository whose skills/ folder DIR is (it holds dependencies.json and install.sh),
# printed as a resolved path; nothing when DIR is an ordinary skills directory.
checkout_of() {
	if [ -d "$1" ]; then
		dir=$(cd "$1" && pwd -P) || return 0
	else
		parent=$(cd "$(dirname "$1")" 2>/dev/null && pwd -P) || return 0
		dir="$parent/$(basename "$1")"
	fi
	[ "$(basename "$dir")" = skills ] || return 0
	root=$(dirname "$dir")
	if [ -f "$root/dependencies.json" ] && [ -f "$root/install.sh" ]; then printf '%s\n' "$root"; fi
}

# A real install must not replace the working tree of a checkout (a maintainer whose ~/.agents is this
# repository) with the published skills. Copying a checkout's skills onto themselves is harmless.
guard_checkout() {
	[ "$DEPS_ONLY" = 0 ] || return 0 # third-party skills never share a folder name with ours
	checkout=$(checkout_of "$1")
	[ -n "$checkout" ] || return 0
	[ "$2" = git ] && [ "$LOCAL_SOURCE" = "$checkout" ] && return 0
	source="$OWN_REPO from GitHub"
	[ "$2" = git ] && [ -n "$LOCAL_SOURCE" ] && source="the skills of $LOCAL_SOURCE"
	problem="$1 is the skills folder of the checkout $checkout; installing would overwrite its working tree with $source"
	if [ "$FORCE_INTO_CHECKOUT" = 1 ]; then
		warn "$problem (--force-into-checkout given)"
	elif [ "$DRY_RUN" = 1 ]; then
		say "Dry run: a real run would refuse: $problem. Use --target DIR, or --force-into-checkout."
	else
		die "refusing: $problem. Install elsewhere with --target DIR (or --project in another directory), or pass --force-into-checkout to overwrite it."
	fi
}

# Replace DEST with a copy of the skill folder SRC (without .git, caches and Finder files).
install_folder() {
	src=$1
	dest=$2
	label=$3
	if [ "$DRY_RUN" = 1 ]; then
		say "+ copy $label -> $dest"
		return 0
	fi
	if [ ! -f "$src/SKILL.md" ]; then
		warn "$label has no SKILL.md; skipped"
		return 1
	fi
	if [ -d "$dest" ] && [ "$(cd "$dest" && pwd -P)" = "$(cd "$src" && pwd -P)" ]; then
		say "= $dest is the source itself; left as is"
		return 0
	fi
	rm -rf "$dest"
	mkdir -p "$dest"
	(cd "$src" && tar -cf - --exclude=.git --exclude=__pycache__ --exclude=.DS_Store .) | (cd "$dest" && tar -xf -)
	say "  copied $label -> $dest"
}

install_with_cli() {
	scope="--global"
	[ "$PROJECT" = 1 ] && scope=""
	agent_args=""
	for agent in $AGENTS; do agent_args="$agent_args --agent $agent"; done
	if [ "$DEPS_ONLY" = 0 ]; then
		skill_args=""
		for name in $SELECTED; do skill_args="$skill_args --skill $name"; done
		# shellcheck disable=SC2086 # word splitting is intended; every word is validated
		run npx -y skills add "$OWN_REPO" $scope --yes $skill_args $agent_args || FAILED="$FAILED $OWN_REPO"
	fi
	for repo in $DEP_REPOS; do
		skill_args=""
		for name in $(printf '%s\n' "$DEPS" | awk -v repo="$repo" '$2 == repo { print $1 }'); do
			skill_args="$skill_args --skill $name"
		done
		# shellcheck disable=SC2086
		run npx -y skills add "$repo" $scope --yes $skill_args $agent_args || FAILED="$FAILED $repo"
	done
}

install_with_git() {
	command -v git >/dev/null 2>&1 || die "git is needed to install without the skills CLI"
	target=$DEST
	[ -n "$AGENTS" ] && warn "--agent applies to the skills CLI only; copying into $target"
	say "Copying skill folders into $target"
	if [ "$DRY_RUN" = 1 ]; then
		work='$TMPDIR/agent-skills'
	else
		mkdir -p "$target"
		work=$(mktemp -d "${TMPDIR:-/tmp}/agent-skills.XXXXXX")
		trap 'rm -rf "$work"' EXIT
		trap 'exit 130' INT TERM
	fi
	if [ "$DEPS_ONLY" = 0 ]; then
		if [ -n "$LOCAL_SOURCE" ]; then
			source_root=$LOCAL_SOURCE
			say "Using the skills of this checkout: $LOCAL_SOURCE"
		else
			source_root="$work/own"
			run git clone --quiet --depth 1 "https://github.com/$OWN_REPO.git" "$source_root" || {
				FAILED="$FAILED $OWN_REPO"
				source_root=""
			}
		fi
		if [ -n "$source_root" ]; then
			for name in $SELECTED; do
				install_folder "$source_root/skills/$name" "$target/$name" "$OWN_REPO/skills/$name" || FAILED="$FAILED $name"
			done
		fi
	fi
	index=0
	for repo in $DEP_REPOS; do
		index=$((index + 1))
		clone="$work/dep-$index"
		if ! run git clone --quiet --depth 1 "https://github.com/$repo.git" "$clone"; then
			FAILED="$FAILED $repo"
			continue
		fi
		for entry in $(printf '%s\n' "$DEPS" | awk -v repo="$repo" '$2 == repo { print $1 ":" $3 }'); do
			name=${entry%%:*}
			path=${entry#*:}
			label="$repo/$path"
			[ "$path" = . ] && label=$repo
			install_folder "$clone/$path" "$target/$name" "$label" || FAILED="$FAILED $name"
		done
	done
	agents_note "$target"
}

main() {
	SKILLS=""
	AGENTS=""
	PROJECT=0
	DEPS_ONLY=0
	NO_DEPS=0
	REQUIRED_ONLY=0
	TARGET=""
	DRY_RUN=0
	PRINT_DATA=0
	FORCE_INTO_CHECKOUT=0
	option=""
	while [ $# -gt 0 ]; do
		case $1 in
		--skill | --agent | --target)
			[ $# -ge 2 ] || die "$1 needs a value"
			option=$1
			value=$2
			shift 2 ;;
		--skill=* | --agent=* | --target=*)
			option=${1%%=*}
			value=${1#*=}
			shift ;;
		--project) PROJECT=1; shift ;;
		--deps-only) DEPS_ONLY=1; shift ;;
		--no-deps) NO_DEPS=1; shift ;;
		--required-only) REQUIRED_ONLY=1; shift ;;
		--dry-run) DRY_RUN=1; shift ;;
		--print-data) PRINT_DATA=1; shift ;;
		--force-into-checkout) FORCE_INTO_CHECKOUT=1; shift ;;
		-h | --help) usage; exit 0 ;;
		*) die "unknown option: $1 (see --help)" ;;
		esac
		case $option in
		--skill)
			case $value in '' | *[!a-z0-9-]*) die "invalid skill name: $value" ;; esac
			SKILLS="$SKILLS $value" ;;
		--agent)
			case $value in '' | *[!A-Za-z0-9._*-]*) die "invalid agent name: $value" ;; esac
			AGENTS="$AGENTS $value" ;;
		--target) TARGET=$value ;;
		esac
		option=""
	done
	set -f # skill and agent names are split on spaces and never globbed ('*' is a valid --agent)

	SCRIPT_DIR=$(script_dir)
	DATA=$(load_data)
	[ -n "$DATA" ] || die "no dependency data"
	if [ "$PRINT_DATA" = 1 ]; then
		printf '%s\n' "$DATA"
		exit 0
	fi
	OWN_REPO=$(printf '%s\n' "$DATA" | awk '$1 == "repo" { print $2 }')

	[ "$DEPS_ONLY" = 1 ] && [ "$NO_DEPS" = 1 ] && die "--deps-only and --no-deps leave nothing to install"
	for name in $SKILLS; do
		case " $(all_skills)" in
		*" $name "*) ;;
		*) die "unknown skill: $name (choose from: $(all_skills))" ;;
		esac
	done
	if [ -n "$TARGET" ]; then
		case $TARGET in "~"/*) TARGET="$HOME/${TARGET#\~/}" ;; esac
	fi

	resolve_skills "${SKILLS:-$(all_skills)}"
	DEPS=""
	[ "$NO_DEPS" = 0 ] && DEPS=$(needed_deps)
	DEP_REPOS=$(printf '%s\n' "$DEPS" | awk 'NF { print $2 }' | awk '!seen[$0]++')

	if [ "$DEPS_ONLY" = 0 ]; then say "Skills:$SELECTED"; fi
	if [ -n "$DEPS" ]; then
		say "Third-party skills: $(printf '%s\n' "$DEPS" | awk '{ printf "%s%s (%s)", sep, $1, $4; sep = ", " }')"
	else
		say "Third-party skills: none"
	fi
	[ "$DRY_RUN" = 1 ] && say "Dry run: nothing is changed."

	LOCAL_SOURCE=""
	if [ -n "$SCRIPT_DIR" ] && [ -d "$SCRIPT_DIR/skills" ] && [ -f "$SCRIPT_DIR/dependencies.json" ]; then
		LOCAL_SOURCE=$SCRIPT_DIR
	fi
	if [ "$PROJECT" = 1 ]; then DEST="$(pwd -P)/.agents/skills"; else DEST="$HOME/.agents/skills"; fi
	FAILED=""
	if [ -z "$TARGET" ] && command -v npx >/dev/null 2>&1; then
		# The skills CLI keeps its canonical copy in .agents/skills and links agent folders to it, so --agent
		# does not keep it out of DEST.
		guard_checkout "$DEST" cli
		install_with_cli
	else
		[ -z "$TARGET" ] && warn "npx not found (the skills CLI needs Node.js); falling back to git clone and copy"
		[ -n "$TARGET" ] && DEST=$TARGET
		guard_checkout "$DEST" git
		install_with_git
	fi

	if [ -n "$FAILED" ]; then
		warn "failed:$FAILED"
		exit 1
	fi
	[ "$DRY_RUN" = 1 ] || say "Done. Start a new agent session to load the skills."
}

main "$@"
