#!/bin/bash
set -euo pipefail
root=$(cd -- "$(dirname "$0")/.." && pwd)
if [[ $# != 1 ]]; then
    echo "Usage: $0 NEW_BUILD_DIRECTORY" >&2
    exit 2
fi
"$root/source/apply.sh" "$1"
cd -- "$1"
product=$(<"$root/PRODUCT_NAME")
[[ $product =~ ^[A-Za-z][A-Za-z0-9]*$ ]]
export COMMUNITY_APP_ID="${product}Community" COMMUNITY_NAME="$product Community"
export PRODUCT_ICON_PNG="$root/brand/icon.png"
export ZED_UPDATE_EXPLANATION="Install a new $COMMUNITY_NAME build to update this preview."
"$root/brand/gen-icons.sh" --check
export CARGO_TARGET_DIR="$PWD/target" RUSTUP_TOOLCHAIN=1.97.1
export CARGO_BUILD_JOBS="${CARGO_BUILD_JOBS:-6}" CARGO_PROFILE_DEV_DEBUG=0 CARGO_PROFILE_TEST_DEBUG=0 CARGO_INCREMENTAL=0
export RUSTFLAGS="-C symbol-mangling-version=v0 --cfg tokio_unstable -C link-arg=-fuse-ld=mold"
if [[ -n "${BUILD_SOURCE_PREFIX:-}" ]]; then
    [[ $BUILD_SOURCE_PREFIX = /* && $BUILD_SOURCE_PREFIX != *[[:space:]]* ]]
    export RUSTFLAGS="$RUSTFLAGS --remap-path-prefix=$BUILD_SOURCE_PREFIX=/build"
    export CFLAGS="${CFLAGS:-} -ffile-prefix-map=$BUILD_SOURCE_PREFIX=/build"
    export CXXFLAGS="${CXXFLAGS:-} -ffile-prefix-map=$BUILD_SOURCE_PREFIX=/build"
fi
timeout 3600 cargo build --locked -p zed --bin zed --features util/debug-embed
mkdir -p "$root/bin"
timeout 120 strip --strip-unneeded -o "$root/bin/editor.new" target/debug/zed
mv -- "$root/bin/editor.new" "$root/bin/editor"
