#!/bin/sh
# The worked example: the correlation dimension of the Henon map.
#   worked-example/run.sh [directories with the TISEAN programs]
# e.g. ~/.local/bin, or source_c source_f in a source tree after make.
# Without arguments the programs are taken from PATH. Prints the estimate
# and checks the correlation sums against expected/, so that two installations
# (or this one and the 2007 build) can be compared.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
for d in "$@"; do PATH=$(cd "$d" && pwd):$PATH; done
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cd "$tmp"

henon -l10000 -V0 -o henon.dat          # 10000 points of the Henon map
d2 -d1 -M1,4 -t20 -V0 henon.dat         # correlation sums, embedding 1 to 4
av-d2 -a2 -V0 henon.dat.d2 > henon.av   # local slopes, smoothed

# the estimate: mean local slope for embedding 2 to 4, length scales 0.003-0.03
awk 'NF == 0 { block++; next } block >= 1 && block <= 3 && $1 >= 0.003 && $1 <= 0.03 { s += $2; n++ }
     END { printf "correlation dimension D2 = %.2f (the Henon map: about 1.21)\n", s / n }' henon.av

# the check: every number in henon.dat.d2 against the reference, relative 1e-5
if awk 'function bad(a, b) { return (a - b > 1e-5 * (a < 0 ? -a : a) + 1e-300) || (b - a > 1e-5 * (a < 0 ? -a : a) + 1e-300) }
        FNR == NR { if ($0 !~ /^#/ && NF) ref[++r] = $0; next }
        $0 ~ /^#/ || NF == 0 { next }
        { got++; split(ref[got], x); if (NF != 2 || bad(x[1], $1) || bad(x[2], $2)) { print "differs at line " got ": " $0 " (expected " ref[got] ")"; failed = 1; exit 1 } }
        END { if (!failed && got != r) { print "got " got " lines, expected " r; exit 1 } }' \
     "$here/expected/henon.dat.d2" henon.dat.d2; then
  echo "correlation sums match the reference output: this installation reproduces the example"
else
  echo "correlation sums DIFFER from the reference output" >&2
  exit 1
fi
