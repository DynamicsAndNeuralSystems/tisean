#!/bin/sh
# Copy the programs out of the 2007 image into a plain tarball that needs no
# Docker: tisean-3.0.1-2007/{bin/, COPYING, TISEAN_3.0.1.tar.gz, ARCHIVE.md}.
# The tarball is reproducible: same image, same bytes.
#   docker/tisean-2007/make-tarball.sh [image] [output directory]
set -eu
image=${1:-tisean:3.0.1-2007}
out=${2:-.}
here=$(cd "$(dirname "$0")" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
d=$tmp/tisean-3.0.1-2007
mkdir -p "$d"
c=$(docker create "$image" x)
docker cp "$c":/bin "$d/bin"
docker cp "$c":/share/tisean/COPYING "$d/COPYING"
docker cp "$c":/share/tisean/source/TISEAN_3.0.1.tar.gz "$d/TISEAN_3.0.1.tar.gz"
docker rm "$c" >/dev/null
cp "$here/ARCHIVE.md" "$d/ARCHIVE.md"
chmod -R u+rwX,go+rX,go-w "$d"
tar -C "$tmp" --sort=name --mtime=2007-03-08T00:00:00Z --owner=0 --group=0 \
    --numeric-owner -cf - tisean-3.0.1-2007 | gzip -n -9 > "$out/tisean-3.0.1-2007-bin.tar.gz"
echo "$out/tisean-3.0.1-2007-bin.tar.gz: $(ls "$d/bin" | wc -l) programs"
