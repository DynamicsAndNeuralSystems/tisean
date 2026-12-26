#!/bin/sh
# The version line: where the programs came from and when they were built.
#   TISEAN (<repository>) <tag or branch> <commit> <commit date>[ modified], built <date>
# The repository is the first line of the file VERSION. The tag (or else the
# branch), commit and its date come from git; in a tarball made by git archive
# (as GitHub's are) the commit and date are in VERSION, where git archive has
# filled them in. Uncommitted changes add "modified"; with neither git nor a
# filled-in VERSION the source is "unknown". The build date is today (UTC), or
# SOURCE_DATE_EPOCH if set, for reproducible builds.
#   sh version.sh            the line
#   sh version.sh --c        a C header that defines TISEAN_VERSION
#   sh version.sh --fortran  a Fortran subroutine tsnver() that prints it and stops
dir=$(cd "$(dirname "$0")" && pwd)
v=$(sed -n 1p "$dir/VERSION")
case $v in
  *'$Format:'*)
    c=unknown
    # only this source tree's own repository, not one it happens to sit in
    if [ "$(git -C "$dir" rev-parse --show-toplevel 2>/dev/null)" = "$dir" ]; then
      c=$(git -C "$dir" log -1 --format='%h %cs' 2>/dev/null) || c=unknown
      ref=$(git -C "$dir" describe --tags --exact-match 2>/dev/null) ||
        ref=$(git -C "$dir" symbolic-ref --short -q HEAD 2>/dev/null) || ref=
      [ -n "$ref" ] && c="$ref $c"
      git -C "$dir" diff --quiet HEAD 2>/dev/null || c="$c modified"
    fi
    v=$(printf '%s\n' "$v" | sed "s|[$]Format:[^$]*[$]|$c|") ;;
esac
if [ -n "$SOURCE_DATE_EPOCH" ]; then
  built=$(date -u -d "@$SOURCE_DATE_EPOCH" +%Y-%m-%d 2>/dev/null || date -u -r "$SOURCE_DATE_EPOCH" +%Y-%m-%d)
else
  built=$(date -u +%Y-%m-%d)
fi
v="$v, built $built"
case $1 in
  --c) printf '#define TISEAN_VERSION "%s"\n' "$v" ;;
  --fortran)
    # FORTRAN 77: statements in columns 7-72, so the line goes in pieces on
    # continuation lines
    printf '%s\n' "$v" | awk '{
      print "      subroutine tsnver()"
      print "c the version, written by version.sh; prints it and stops"
      print "      write(istdout(),'"'"'(a)'"'"')"
      s = $0; sep = ""
      while (length(s) > 0) { printf "     .%s\"%s\"\n", sep, substr(s, 1, 50); s = substr(s, 51); sep = "//" }
      print "      stop"
      print "      end"
    }' ;;
  *) printf '%s\n' "$v" ;;
esac
