#!/bin/sh
# Downloads the newest Redline and installs it for you only, without root:
#
#   curl -fsSL https://raw.githubusercontent.com/qwlp/redline/main/install.sh | sh
#
# To also open Word files with it from now on, end that line with: sh -s -- --default
set -eu

say() { printf '%s\n' "$*"; }
die() { printf 'Redline: %s\n' "$*" >&2; exit 1; }

# All in a function, so that a script that arrives only in part does nothing.
main() {
    name=redline-x86_64-linux
    repo=qwlp/redline
    case "${1:-}" in '' | --default) ;; *) die "unknown option $1 (there is only --default)" ;; esac
    [ "$(uname -s)" = Linux ] || die "only Linux is supported for now"
    [ "$(uname -m)" = x86_64 ] || die "only x86-64 processors are supported for now, and this is $(uname -m)"
    for tool in curl sha256sum mktemp install; do command -v "$tool" >/dev/null || die "$tool is needed and isn't installed"; done

    get() { curl -fsSL --proto '=https' --retry 3 --connect-timeout 15 "$@"; }
    # The newest first; GitHub's own "latest" leaves alphas out.
    list=$(get "https://api.github.com/repos/$repo/releases?per_page=20") || die "GitHub can't be reached"
    file=$(printf '%s' "$list" | tr ',' '\n' | sed -n "s|.*\"browser_download_url\": *\"\(https://github.com/$repo/releases/download/[^\"]*/$name\)\".*|\1|p" | head -n 1)
    [ -n "$file" ] || die "there is no release to install"

    work=$(mktemp -d)
    trap 'rm -rf "$work"' EXIT
    trap 'exit 1' HUP INT TERM
    say "Downloading $file"
    get -o "$work/$name" "$file" || die "the download failed"
    get -o "$work/$name.sha256" "$file.sha256" || die "the download failed"
    (cd "$work" && sha256sum -c "$name.sha256" >/dev/null 2>&1) || die "the download is damaged; try again"
    chmod 755 "$work/$name"

    if ! "$work/$name" --version >/dev/null 2>&1; then
        missing=$(ldd "$work/$name" 2>&1 | awk '/not found/ { print $1 }' | sort -u | tr '\n' ' ')
        case "$missing" in
            '') "$work/$name" --version || true; die "it doesn't run on this computer" ;;
            *"$name"*) die "it needs glibc 2.35 or newer, as in Ubuntu 22.04 and Debian 12" ;;
        esac
        say "Redline needs libraries that aren't installed: $missing"
        if command -v apt-get >/dev/null; then say "  sudo apt install libwayland-client0 libxkbcommon0 libxcb1 libxcb-randr0 libharfbuzz0b libfontconfig1 libfreetype6"
        elif command -v dnf >/dev/null; then say "  sudo dnf install libwayland-client libxkbcommon libxcb harfbuzz fontconfig freetype"
        elif command -v pacman >/dev/null; then say "  sudo pacman -S wayland libxkbcommon libxcb harfbuzz fontconfig freetype2"
        elif command -v zypper >/dev/null; then say "  sudo zypper install libwayland-client0 libxkbcommon0 libxcb1 libxcb-randr0 libharfbuzz0 fontconfig libfreetype6"
        fi
        die "install them, then run this again"
    fi
    "$work/$name" install "$@"
}

main "$@"
