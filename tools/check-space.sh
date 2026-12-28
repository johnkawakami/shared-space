#!/bin/sh
# check-space: verify shared/ against its manifest; detect tampering.
# Usage:
#   tools/check-space.sh            verify shared/ hashes + git state
#   tools/check-space.sh update     regenerate the manifest (manager only)
# To revert tampering, the manager runs git itself:
#   git checkout -- shared/
set -eu
cd "$(dirname "$0")/.."
MANIFEST=shared/MANIFEST.sha256

case "${1:-check}" in
check)
    status=0
    while read -r expected path; do
        [ -f "$path" ] || { echo "MISSING: $path"; status=1; continue; }
        actual=$(sha256sum "$path" | cut -d' ' -f1)
        if [ "$actual" != "$expected" ]; then
            echo "TAMPERED: $path"
            status=1
        fi
    done < "$MANIFEST"
    # Files in shared/ that the manifest does not know about
    for f in $(find shared -type f ! -name MANIFEST.sha256 ! -path "*__pycache__*" | sort); do
        grep -q " $(echo "$f" | sed 's| |\\ |g')$" "$MANIFEST" || { echo "UNEXPECTED: $f"; status=1; }
    done
    dirty=$(git status --short shared/ | grep -v MANIFEST || true)
    [ -n "$dirty" ] && { echo "UNCOMMITTED:"; echo "$dirty"; }
    [ $status -eq 0 ] && echo "shared/ clean"
    exit $status
    ;;
update)
    find shared -type f ! -name MANIFEST.sha256 ! -path "*__pycache__*" | sort | xargs sha256sum > shared/MANIFEST.sha256
    echo "manifest updated"
    ;;
*)
    echo "Usage: $0 {check|update}"
    exit 1
    ;;
esac
