#!/bin/sh
set -eu
source_dir=$(CDPATH= cd -- "$(dirname "$0")" && pwd)
if [ "$#" -ne 1 ]; then
    echo "Usage: $0 NEW_DIRECTORY" >&2
    exit 2
fi
mkdir -- "$1"
cd -- "$1"
if [ -f "$source_dir/zed.tar.gz" ]; then
    # The release package carries the Zed source, so it needs no network here.
    tar -xzf "$source_dir/zed.tar.gz"
    git apply --no-index --check "$source_dir/community.patch"
    git apply --no-index "$source_dir/community.patch"
else
    # A clone fetches one commit. Git verifies that the content matches its id.
    commit=$(cat "$source_dir/UPSTREAM")
    git init -q .
    timeout 900 git fetch -q --depth 1 https://github.com/zed-industries/zed.git "$commit"
    git checkout -q --detach FETCH_HEAD
    test "$(git rev-parse HEAD)" = "$commit"
    git apply --check "$source_dir/community.patch"
    git apply "$source_dir/community.patch"
fi
sh "$source_dir/check.sh"
