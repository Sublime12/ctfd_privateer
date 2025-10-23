#!/usr/bin/env sh

set -e
repo_root="$(git rev-parse --show-toplevel)"
git -C "$repo_root" config core.hooksPath script/hook
echo "Hooks linked: $(git -C "$repo_root" config core.hooksPath)"
