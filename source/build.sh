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
# Compiled in and shown by the licenses command of the editor. From Zed's own release of this commit: the dependencies are the same.
cp -- "$root/source/licenses.md" assets/licenses.md
export CARGO_TARGET_DIR="$PWD/target" RUSTUP_TOOLCHAIN=1.97.1
export CARGO_BUILD_JOBS="${CARGO_BUILD_JOBS:-6}" CARGO_PROFILE_RELEASE_FAST_DEBUG=0 CARGO_INCREMENTAL=0
export RUSTFLAGS="-C symbol-mangling-version=v0 --cfg tokio_unstable -C link-arg=-fuse-ld=mold"
# Keep the paths of the build machine out of the binary.
export RUSTFLAGS="$RUSTFLAGS --remap-path-prefix=${CARGO_HOME:-$HOME/.cargo}=/cargo"
export RUSTFLAGS="$RUSTFLAGS --remap-path-prefix=${RUSTUP_HOME:-$HOME/.rustup}=/rustup"
export CFLAGS="${CFLAGS:-} -ffile-prefix-map=${CARGO_HOME:-$HOME/.cargo}=/cargo"
export CXXFLAGS="${CXXFLAGS:-} -ffile-prefix-map=${CARGO_HOME:-$HOME/.cargo}=/cargo"
if [[ -n "${BUILD_SOURCE_PREFIX:-}" ]]; then
    [[ $BUILD_SOURCE_PREFIX = /* && $BUILD_SOURCE_PREFIX != *[[:space:]]* ]]
    export RUSTFLAGS="$RUSTFLAGS --remap-path-prefix=$BUILD_SOURCE_PREFIX=/build"
    export CFLAGS="${CFLAGS:-} -ffile-prefix-map=$BUILD_SOURCE_PREFIX=/build"
    export CXXFLAGS="${CXXFLAGS:-} -ffile-prefix-map=$BUILD_SOURCE_PREFIX=/build"
fi
timeout 7200 cargo build --locked --profile release-fast -p zed --bin zed
mkdir -p "$root/bin"
timeout 120 strip --strip-unneeded -o "$root/bin/editor.new" target/release-fast/zed
mv -- "$root/bin/editor.new" "$root/bin/editor"
