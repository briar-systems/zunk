#!/bin/sh
# installs the zunk release binary.
#
# ZUNK_VERSION      version to install, as 1.2.3 or v1.2.3. the latest release by default
# ZUNK_INSTALL_DIR  folder to install into, without asking. ~/.local/bin by default
# ZUNK_BASE_URL     where the releases are, for testing
#
# the archive is checked against the release's SHA256SUMS before it is unpacked. on a mismatch
# or a missing entry nothing is installed

set -eu

err() { echo "install.sh: $*" >&2; exit 1; }

# curl, trying again up to five times after an answer that may pass, as a 503. a missing file fails at once
fetch() { curl -fsSL --retry 5 "$@"; }

main() {
    base="${ZUNK_BASE_URL:-https://github.com/briar-systems/zunk/releases}"

    command -v curl >/dev/null || err "curl is required"

    case "$(uname -s)-$(uname -m)" in
        Linux-x86_64) target="linux-x86_64" ;;
        Linux-aarch64|Linux-arm64) target="linux-aarch64" ;;
        Darwin-arm64|Darwin-aarch64) target="darwin-aarch64" ;;
        Darwin-x86_64) target="darwin-x86_64" ;;
        *) err "there is no zunk for $(uname -s) on $(uname -m). the releases: https://github.com/briar-systems/zunk/releases" ;;
    esac

    # the given version, or the one the latest release's address leads to
    version="${ZUNK_VERSION:-${1:-}}"
    if [ -n "$version" ]; then
        tag="v${version#v}"
    else
        tag="$(curl -fsSI --retry 5 "$base/latest" | tr -d '\r' | grep -i '^location:' | sed 's|.*/tag/||')"
        [ -n "$tag" ] || err "could not find out the latest release"
    fi
    version="${tag#v}"
    printf 'zunk %s (%s)\n' "$version" "$target"

    # a terminal is asked for the folder, also when this script comes from a pipe
    default="$HOME/.local/bin"
    dir="${ZUNK_INSTALL_DIR:-}"
    if [ -z "$dir" ] && [ -t 1 ] && (: < /dev/tty) 2>/dev/null; then
        printf 'install into [%s]: ' "$default"
        IFS= read -r dir < /dev/tty || dir=''
    fi
    [ -n "$dir" ] || dir="$default"
    case "$dir" in
        "~")   dir="$HOME" ;;
        "~/"*) dir="$HOME/${dir#"~/"}" ;;
    esac

    archive="zunk-$version-$target.tar.gz"
    tmp="$(mktemp -d)"
    trap 'rm -rf "$tmp"' EXIT

    fetch -o "$tmp/$archive" "$base/download/$tag/$archive" || err "could not download $archive"
    fetch -o "$tmp/SHA256SUMS" "$base/download/$tag/SHA256SUMS" || err "could not download SHA256SUMS of $tag"

    want="$(awk -v f="$archive" '$2 == f || $2 == "*" f { print $1; exit }' "$tmp/SHA256SUMS")"
    [ -n "$want" ] || err "SHA256SUMS of $tag has no entry for $archive"
    if command -v sha256sum >/dev/null; then
        got="$(sha256sum "$tmp/$archive" | awk '{ print $1 }')"
    elif command -v shasum >/dev/null; then
        got="$(shasum -a 256 "$tmp/$archive" | awk '{ print $1 }')"
    else
        err "sha256sum or shasum is required to check $archive"
    fi
    [ "$got" = "$want" ] || err "$archive does not match its checksum. SHA256SUMS says $want, the download is $got"

    # into the folder under another name first, so that a zunk that runs is replaced in one step
    tar -xzf "$tmp/$archive" -C "$tmp" zunk
    mkdir -p "$dir"
    install -m 755 "$tmp/zunk" "$dir/.zunk.new"
    mv -f "$dir/.zunk.new" "$dir/zunk"
    printf 'installed %s\n' "$dir/zunk"

    case ":$PATH:" in
        *":$dir:"*) printf 'run zunk in a project to begin\n' ;;
        *) printf '%s is not on your PATH, so add it or run %s\n' "$dir" "$dir/zunk" ;;
    esac
}

main "$@"
