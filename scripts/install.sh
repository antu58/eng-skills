#!/bin/sh
set -eu

usage() {
    echo "Usage: $0 --target codex|antigravity|pi|claude|agents|all [--uninstall]"
}

target=
mode=install
while [ "$#" -gt 0 ]; do
    case "$1" in
        --target)
            if [ "$#" -lt 2 ] || [ -n "$target" ]; then usage >&2; exit 2; fi
            target=$2
            shift ;;
        --uninstall) mode=uninstall ;;
        -h|--help) usage; exit 0 ;;
        *) usage >&2; exit 2 ;;
    esac
    shift
done

case "$target" in
    all) targets="codex antigravity pi claude agents" ;;
    codex|antigravity|pi|claude|agents) targets=$target ;;
    *) usage >&2; exit 2 ;;
esac

: "${HOME:?Set HOME before installing skills}"
root=$(CDPATH='' cd -P "$(dirname "$0")/.." && pwd -P)

# Check every destination before installing any link.
for pass in check apply; do
    for agent in $targets; do
        case "$agent" in
            codex) dir=$HOME/.codex/skills ;;
            antigravity) dir=$HOME/.gemini/config/skills ;;
            pi) dir=$HOME/.pi/agent/skills ;;
            claude) dir=$HOME/.claude/skills ;;
            agents) dir=$HOME/.agents/skills ;;
        esac
        for skill in eng-shape eng-verify eng-evolve; do
            src=$root/skills/$skill
            dest=$dir/$skill
            if [ "$mode" = install ] && [ ! -f "$src/SKILL.md" ]; then
                echo "Missing $src/SKILL.md" >&2
                exit 1
            fi
            if [ -L "$dest" ] && [ "$(readlink "$dest")" = "$src" ]; then
                if [ "$pass" = apply ] && [ "$mode" = uninstall ]; then
                    unlink "$dest"
                    echo "Removed $dest"
                fi
            elif [ -e "$dest" ] || [ -L "$dest" ]; then
                echo "Keeping unrelated path: $dest" >&2
                if [ "$mode" = install ]; then exit 1; fi
            elif [ "$pass" = apply ] && [ "$mode" = install ]; then
                mkdir -p "$dir"
                ln -s "$src" "$dest"
                echo "Linked $dest"
            fi
        done
    done
done
