#!/bin/sh
# Installs Agentice Community for the current user. No root, no changes outside your home directory.
#   install.sh              download, check and install this version
#   install.sh --uninstall  remove the program and keep your chats and settings
set -eu

VERSION=0.1.1
SHA256=e6fc6958c280e6c61d85cba95eb706038e615d72a4a5b747e465bbc66d18b069
ARCHIVE=Agentice-Community-Native.tar.zst
URL=${AGENTICE_URL:-https://github.com/GyberExperiments/agentice-community/releases/download/v$VERSION/$ARCHIVE}

say() { printf '%s\n' "$*"; }
fail() { say "$*" >&2; exit 1; }

# Runs on every exit: an interrupted upgrade gets the old version back.
cleanup() {
    trap '' HUP INT TERM
    if [ -e "$work/old" ] && [ ! -e "$app" ]; then
        mv "$work/old" "$app" || { say "The previous version is in $work/old" >&2; return; }
    fi
    rm -rf "$work"
}

main() {
    case ${HOME:-} in /*) ;; *) fail "HOME must be an absolute path." ;; esac
    data=${XDG_DATA_HOME:-}
    case $data in /*) ;; *) data=$HOME/.local/share ;; esac
    app=$HOME/.local/opt/agentice-community
    command=$HOME/.local/bin/agentice-community
    entry=$data/applications/agentice-community.desktop
    icon=$data/icons/hicolor/256x256/apps/agentice-community.png

    for kept in workspace tour; do
        [ ! -e "$app/$kept" ] ||
            fail "$app holds your chats and settings. Move them or change XDG_DATA_HOME, then run this again."
    done

    case ${1:-} in
        "") ;;
        --uninstall)
            rm -rf "$app"
            rm -f "$command" "$entry" "$icon"
            say "Removed. Your chats and settings are still in $data/agentice-community"
            return ;;
        *) fail "Usage: install.sh [--uninstall]" ;;
    esac

    [ "$(uname -s)-$(uname -m)" = Linux-x86_64 ] || fail "This preview runs on x86-64 Linux only."
    missing=
    for tool in curl tar zstd python3 sha256sum; do
        command -v "$tool" >/dev/null 2>&1 || missing="$missing $tool"
    done
    [ -z "$missing" ] || fail "Install these first:$missing"
    glibc=$(getconf GNU_LIBC_VERSION 2>/dev/null | cut -d' ' -f2) || glibc=
    [ -n "$glibc" ] && [ "$(printf '%s\n' 2.35 "$glibc" | sort -V | head -n1)" = 2.35 ] ||
        fail "glibc 2.35 or newer is required (Ubuntu 22.04, Debian 12, Fedora 36). Found: ${glibc:-none}"

    mkdir -p "$HOME/.local/opt" "$HOME/.local/bin"
    work=$(mktemp -d "$HOME/.local/opt/.agentice-community.XXXXXX")
    trap cleanup EXIT
    trap 'exit 1' HUP INT TERM

    say "Downloading Agentice Community $VERSION (about 130 MB)"
    curl -fL --proto '=https,file' --connect-timeout 20 --speed-limit 1024 --speed-time 60 --retry 3 \
        --progress-bar -o "$work/$ARCHIVE" "$URL"
    printf '%s  %s\n' "$SHA256" "$work/$ARCHIVE" | sha256sum -c - >/dev/null 2>&1 ||
        fail "The download does not match the published checksum. Nothing was installed."
    tar --zstd --no-same-owner -xf "$work/$ARCHIVE" -C "$work"
    new=$work/Agentice-Community-Native

    # The old version stays in place until the new one is complete.
    [ ! -e "$app" ] || mv "$app" "$work/old"
    mv "$new" "$app" || fail "Could not install into $app"

    # Replace links instead of writing through them into somebody's dotfiles.
    rm -f "$command"
    cat >"$command" <<'RUN'
#!/bin/sh
exec "$HOME/.local/opt/agentice-community/run.sh" "$@"
RUN
    chmod 755 "$command"
    # A home directory with unusual characters gets no menu entry; the command still works.
    if python3 -I "$app/source/desktop.py" >"$work/entry" 2>/dev/null; then
        mkdir -p "${entry%/*}" "${icon%/*}"
        rm -f "$entry" "$icon"
        cp "$work/entry" "$entry"
        cp "$app/brand/png/icon-256.png" "$icon"
    fi

    say "Installed in $app"
    case :$PATH: in
        *:"$HOME/.local/bin":*) run=agentice-community ;;
        *) run=$command ;;
    esac
    say "See it work, no model key needed:  $run --tour"
    say "Open your project:                 $run /path/to/project"
}

# The whole script is read before anything runs, so a cut-off download does nothing.
{ main "$@"; }
