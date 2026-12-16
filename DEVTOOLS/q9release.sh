#!/bin/sh
#-------------------------------------------------------------------------------------------------
# File:        q9release.sh
#
# Description: Release of the Q9 distributions (qmake release in $Q9SDK/Q9, DOC/05_ports.md).
#              Checks that the ZIP files of one version in Q9-Dist/ZIP were built from the
#              current, clean and pushed Q9SDK commit (version and Q9SDK lines of their
#              BUILD.txt, DEV-BUILD.txt or SDK-BUILD.txt) and that every port and the SDK layer
#              has one, puts them with SHA256SUMS and NOTES.md into Q9-Dist/RELEASE/<version>
#              and, in mode draft, tags the commit v<version> and creates a draft release on
#              GitHub with the files; publishing the draft is left to a person. The add-on
#              packages (flux, drivewire) are not part of it.
#              Usage: q9release.sh check|draft <version> <Q9SDK> <Q9-Dist>
# Owner:       afoe / cla
# Version:     0.1
#
# Edition History:
#   #  Date        Comments                                                         By
#   -- ----------  ---------------------------------------------------------------  ---
#   1  2026-12-17  First version                                                    cla
#-------------------------------------------------------------------------------------------------
set -eu

#-------------------------------------------------------------------------------------------------
# Function:    die
# Description: Report an error and end.
# Parameter:   $*                                      message
#-------------------------------------------------------------------------------------------------
die() {
    echo "release: $*" >&2
    exit 1
}

[ "$#" -eq 4 ] || die "usage: q9release.sh check|draft <version> <Q9SDK> <Q9-Dist>"
mode=$1
version=$2
sdk=$3
dist=$4
case $mode in check|draft) ;; *) die "mode must be check or draft, not $mode" ;; esac
printf '%s\n' "$version" | grep -Eq '^[0-9]+\.[0-9]+\.[0-9]+(-[0-9A-Za-z.]+)?$' ||
    die "VERSION must look like 0.1.0 or 0.1.0-rc1, not '$version' (qmake all -DVERSION=...)"
tag=v$version

# 1. the Q9SDK commit: clean, contained in origin/main, not yet tagged
[ -z "$(git -C "$sdk" status --porcelain --untracked-files=no)" ] ||
    die "$sdk has uncommitted changes (git status)"
git -C "$sdk" fetch -q origin main ||
    die "cannot fetch origin of $sdk"
git -C "$sdk" merge-base --is-ancestor HEAD origin/main ||
    die "HEAD of $sdk is not in origin/main: merge and push first"
head=$(git -C "$sdk" rev-parse --short HEAD)
if git -C "$sdk" rev-parse -q --verify "refs/tags/$tag" >/dev/null ||
        [ -n "$(git -C "$sdk" ls-remote --tags origin "refs/tags/$tag")" ]; then
    die "tag $tag exists already"
fi

# 2. the ZIP files of the version: build file with this version and this commit
work=$(mktemp -d "${TMPDIR:-/tmp}/q9release.XXXXXX")
trap 'rm -rf "$work"' EXIT
: > "$work/zips"
: > "$work/ports"
for zip in "$dist"/ZIP/q9-*-"$version".zip; do
    [ -f "$zip" ] || continue
    case ${zip##*/} in q9-flux-*|q9-drivewire-*) continue ;; esac
    info=$(unzip -Z1 "$zip" | grep -E '^(DEV-|SDK-)?BUILD\.txt$' | head -1 || true)
    [ -n "$info" ] || die "${zip##*/} has no BUILD.txt"
    unzip -p "$zip" "$info" > "$work/build"
    v=$(awk '$1 == "version" { print $2; exit }' "$work/build")
    c=$(awk '$1 == "Q9SDK" { print $2; exit }' "$work/build")
    [ "$v" = "$version" ] || die "${zip##*/}: version '$v' in $info"
    [ "$c" = "$head" ] || die "${zip##*/}: built from Q9SDK $c, HEAD is $head: build again"
    awk '$1 == "port" { print $2 }' "$work/build" >> "$work/ports"
    echo "$zip" >> "$work/zips"
done
[ -s "$work/zips" ] || die "no ZIP files of $version in $dist/ZIP: qmake all -DVERSION=$version"
grep -q "/q9-sdk-$version\.zip\$" "$work/zips" || die "no SDK layer q9-sdk-$version.zip"
find "$sdk/Q9" -mindepth 4 -name q9makefile | LC_ALL=C sort | while read -r f; do
    grep -q '^PORT_NAME' "$f" || continue
    p=$(awk '$1 == "PORT_ARCH" { a = $3 } $1 == "PORT_CPU" { c = $3 } $1 == "PORT_NAME" { n = $3 }
             END { print a "/" c "/" n }' "$f")
    grep -qx "$p" "$work/ports" || die "no ZIP file of $version for the port $p"
done

# 3. the release folder
out=$dist/RELEASE/$version
rm -rf "$out"
mkdir -p "$out"
while read -r zip; do cp "$zip" "$out/"; done < "$work/zips"
(cd "$out" && shasum -a 256 q9-*.zip > SHA256SUMS)
{
    echo "Q9 SDK $version"
    echo
    echo "Built from Q9SDK $head with the repositories:"
    echo
    git -C "$sdk" submodule status | awk '{ printf "- %s %s\n", substr($2, 5), substr($1, 1, 7) }'
    echo
    echo "| File | Content |"
    echo "|---|---|"
    for zip in "$out"/q9-*.zip; do
        name=${zip##*/}
        info=$(unzip -Z1 "$zip" | grep -E '^(DEV-|SDK-)?BUILD\.txt$' | head -1)
        what=$(unzip -p "$zip" "$info" | awk '$1 == "port" { print "port " $2; exit }
                                              $1 == "layer" { $1 = ""; print "layer" $0; exit }')
        echo "| \`$name\` | $what |"
    done
    echo
    echo "Check the files with \`shasum -a 256 -c SHA256SUMS\`. Each ZIP file has its own"
    echo "README and INSTALL. The emulators of the Q9 project (add-on package flux) and the"
    echo "DriveWire server (add-on package drivewire) are built with qmake in \$Q9SDK/DEVTOOLS."
} > "$out/NOTES.md"
echo "Release $version of Q9SDK $head in $out:"
(cd "$out" && ls -1 q9-*.zip)

[ "$mode" = draft ] || { echo "check only: no tag, no release (mode draft creates them)"; exit 0; }

# 4. tag and draft release
command -v gh >/dev/null || die "gh (GitHub CLI) is needed for the draft release"
git -C "$sdk" tag -a "$tag" -m "Q9 SDK $version" HEAD
git -C "$sdk" push -q origin "refs/tags/$tag"
(cd "$out" && gh release create "$tag" --repo "$(cd "$sdk" && gh repo view --json nameWithOwner -q .nameWithOwner)" \
    --draft --verify-tag --title "Q9 SDK $version" --notes-file NOTES.md q9-*.zip SHA256SUMS)
echo "Draft release $tag created; publish it on GitHub after a look at it."
