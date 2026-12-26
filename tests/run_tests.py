#!/usr/bin/env python3
"""Regression tests for the TISEAN programs used by hctsa.

Each case runs one or more TISEAN command lines in a fresh temporary directory
holding a copy of the test data, then compares the exit status, standard output
and every file the commands wrote with the reference copies in tests/expected/.
Numbers are compared with a relative tolerance (output formats and the last
digits of floating-point results can differ between compilers and platforms);
anything else must match exactly.

Usage (from the repository root, after ./configure && make):
    python3 tests/run_tests.py              # run all cases
    python3 tests/run_tests.py d2 c1        # run the cases whose name starts with these
    python3 tests/run_tests.py --update     # rewrite the reference outputs
    python3 tests/run_tests.py --bindir DIR # use installed binaries in DIR
"""

import argparse
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile

BUILT = re.compile(r"built \d{4}-\d\d-\d\d")  # the build date in a version line
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "tests" / "data"
EXPECTED = ROOT / "tests" / "expected"

RTOL = 1e-6
ATOL = 1e-12
# c1 works in single precision, so its results differ more between platforms
RTOL_SINGLE = 1e-5
# upo works in single precision and prints the residual its minimiser leaves
# (about 1e-7), which is rounding error: compare it, in effect, with zero
# repeated_option runs autocor, whose single-precision autocorrelations near zero
# differ by about 1e-7 between f2c and gfortran
ATOL_CASE = {"upo_henon": 1e-5, "repeated_option": 1e-6}

# name: (list of command lines, expected exit status of the last command,
#        timeout in seconds, relative tolerance)
# Command lines for the programs hctsa uses follow the way hctsa calls them
# (hctsa/Operations).
CASES = {
    # d2 and the programs that read its output (NL_d2, NL_GPCorrSum)
    "d2_henon": (["d2 -d1 -M1,4 -t10 -V0 henon.dat"], 0, 60, RTOL),
    # d2 stops early once it has -N pairs at every length scale; its status
    # file then read one past the end of the list of length scales
    "d2_early_stop": (["d2 -d1 -M1,2 -t10 -N100 -V0 henon.dat"], 0, 60, RTOL),
    "d2_c2g_c2t_henon": (["d2 -d1 -M1,4 -t10 -V0 henon.dat",
                          "c2g -V0 henon.dat.c2",
                          "c2t -V0 henon.dat.c2"], 0, 60, RTOL),
    "d2_gpcorrsum_lorenz": (["d2 -d5 -M1,3 -t20 -R0.5 -N1000 -#20 -V0 lorenz.dat"],
                            0, 60, RTOL),
    # c1 and c2d (NL_c1)
    "c1_c2d_henon": (["c1 -d1 -m1 -M4 -t10 -n500 -V0 -o henon.c1 henon.dat",
                      "c2d -a2 -V0 henon.c1"], 0, 60, RTOL_SINGLE),
    # used to hang: 520 points, delay 2, m = 5 gives 512 embedded points
    "c1_powerof2_nohang": (["c1 -d2 -m1 -M5 -t1 -n100 -l520 -V0 -o h520.c1 henon.dat"],
                           0, 60, RTOL_SINGLE),
    # false_nearest (NL_FNN)
    "fnn_lorenz_delay5": (["false_nearest -d5 -m1 -M1,6 -t10 -V0 lorenz.dat"], 0, 60, RTOL),
    "fnn_henon_ties": (["false_nearest -d1 -m1 -M1,5 -t1 -V0 henon_q1.dat"], 0, 60, RTOL),
    # used to segfault: (M+1)*d >= length
    "fnn_too_short": (["false_nearest -d19 -m1 -M1,5 -t1 -l100 -V0 henon.dat"], 54, 60, RTOL),
    # lyap_r (NL_LargestLyap)
    "lyap_r_lorenz": (["lyap_r -d5 -m3 -t20 -s30 -V0 -o lorenz.lyap lorenz.dat"], 0, 60, RTOL),
    "lyap_r_henon_ties": (["lyap_r -d1 -m2 -t1 -s10 -V0 -o henon_q1.lyap henon_q1.dat"],
                          0, 60, RTOL),
    # used to loop for ever: no neighbors within the acceptance radius
    "lyap_r_not_estimable": (["lyap_r -d1 -m3 -t1 -s20 -V0 -o binary.lyap binary.dat"],
                             54, 60, RTOL),
    # lyap_spec (NL_LyapSpec), with and without a Theiler window
    "lyap_spec_henon": (["lyap_spec -m1,2 -k30 -V0 -o henon.lyaps henon.dat"], 0, 120, 1e-4),
    "lyap_spec_henon_theiler": (["lyap_spec -m1,2 -k30 -t5 -V0 -o henon.lyaps henon.dat"],
                                0, 120, 1e-4),
    # boxcount (NL_BoxCountEntropyRate, NL_Dimensions)
    "boxcount_henon": (["boxcount -M1,4 -d1 -Q2.0 -#20 -V0 -o henon.box henon.dat"],
                       0, 60, RTOL),
    # nstat_z (SY_nstat_z)
    "nstat_z_lorenz": (["nstat_z -# 5 -d5 -m3 -V0 lorenz.dat"], 0, 60, RTOL),
    # nrlazy (PP_SchreiberDenoise)
    "nrlazy_lorenz": (["nrlazy -m1,5 -d1 -i2 -v0.5 -V0 -o lorenz.laz lorenz.dat"], 0, 60, RTOL),

    # Programs hctsa does not use, for bugs fixed since 3.0.1
    # delay: the file output (-o) used the first component's delays for every
    # component, so it differed from the stdout output
    "delay_multivariate": (["delay -M2 -F2,2 -D1,3 -V0 henon2.dat",
                            "delay -M2 -F2,2 -D1,3 -V0 -o henon2.del henon2.dat"], 0, 60, RTOL),
    # mem_spec: the file and stdout outputs were normalized differently
    "mem_spec_henon": (["mem_spec -p20 -P10 -V0 henon.dat",
                        "mem_spec -p20 -P10 -V0 -o henon.spec henon.dat"], 0, 60, RTOL),
    # polynom -L: closed its output file twice (aborts under glibc)
    "polynom_cast": (["polynom -m2 -p2 -L20 -V0 -o henon.pol henon.dat"], 0, 60, RTOL),
    # randomize: the final write called writecfile with the wrong arguments
    "randomize_auto": (["randomize_auto_exp_random -n1 -I1 -D5 -l200 -V0 -a0.5 -S200 -s50 -z40 "
                        "-o henon.rnd henon.dat"], 0, 60, RTOL),
    # fsle and lyap_k -M1: read past the end of the data (seen with AddressSanitizer)
    "fsle_henon": (["fsle -d1 -m2 -t0 -V0 -o henon.fsle henon.dat"], 0, 60, RTOL),
    "lyap_k_m1": (["lyap_k -M1 -m1 -d1 -s20 -V0 -o henon.lyk henon.dat"], 0, 60, RTOL),
    # every C program: a last line without a newline made the input routine loop
    # until it ran out of memory
    "no_final_newline": (["delay -M1 -m2 -V0 no_newline.dat"], 0, 60, RTOL),
    # boxcount and lyap_r read past the end of the data on a series shorter than
    # the embedding (seen with AddressSanitizer on a 3-point file)
    "boxcount_too_short": (["boxcount -V0 -o three.box three.dat"], 100, 60, RTOL),
    "lyap_r_too_short": (["lyap_r -V0 -o three.lyap three.dat"], 100, 60, RTOL),
    # every C program: a line starting with a NUL byte made the input routine
    # read the byte before its buffer (seen with AddressSanitizer)
    "nul_line": (["delay -M1 -m2 -V0 nul_line.dat"], 0, 60, RTOL),
    # options taking three numbers (arima-model -P): given after a space, the
    # value was checked from its third character, so "-P 1,0,1" was rejected
    "arima_option_space": (["arima-model -P1,0,1 -l100 -V0 henon.dat",
                            "arima-model -P 1,0,1 -l100 -V0 henon.dat"], 0, 60, 1e-4),
    # lzo-run, lfo-run, lzo-test: on a series with fewer points than the number of
    # neighbors (-k), the neighborhood grew for ever; lzo-test's length check
    # ran before the data were read
    "lzo_run_too_short": (["lzo-run -V0 three.dat"], 101, 60, RTOL),
    "lfo_run_too_short": (["lfo-run -V0 three.dat"], 101, 60, RTOL),
    "lzo_test_too_short": (["lzo-test -V0 three.dat"], 71, 60, RTOL),
    # --version prints the version line from version.sh and exits, without reading input
    "version_c": (["d2 --version"], 0, 60, RTOL),
    "version_fortran": (["henon --version"], 0, 60, RTOL),
    # --help is the same as -h: the usage message, exit status 0
    "help_long_c": (["d2 --help"], 0, 60, RTOL),
    "help_long_fortran": (["henon --help"], 0, 60, RTOL),
    # every C program: a data file that cannot be opened is an error; it used to
    # fall back to standard input, so an interactive run waited for typed data
    "missing_datafile": (["corr -V0 no_such_file.dat"], 26, 60, RTOL),
    # the Fortran programs: likewise, a data file that cannot be opened is an
    # error; they printed a message and exited with status 0
    "missing_datafile_fortran": (["autocor -V0 no_such_file.dat"], 26, 60, RTOL),
    # the Fortran programs: usage shown because a required option is missing
    # exits with status 28; -h and --help still exit with 0
    "missing_required_option": (["henon -V0"], 28, 60, RTOL),
    # every program: an option it does not know is an error; it used to be
    # ignored, so a mistyped option ran with the default
    "unknown_option_c": (["d2 -d1 -M1,2 -t10 -Q7 -V0 henon.dat"], 27, 60, RTOL),
    "unknown_option_fortran": (["autocor -Q7 -V0 henon.dat"], 27, 60, RTOL),
    # an option given twice is not an unknown option, in C or Fortran, with
    # its value attached or as the next argument; output as with it given once
    "repeated_option": (["autocor -V0 -V0 -l500 -l 500 henon.dat",
                         "d2 -d1 -M1,2 -t10 -V0 -V0 henon.dat"], 0, 60, RTOL_SINGLE),
    "unknown_option_no_input": (["henon -l10 -Q7 -V0"], 27, 60, RTOL),
    # upo: the fixed point and the period-2 orbit of the Henon map (a = 1.4, b = 0.3),
    # which are 0.6314 and (0.9758, -0.4758).  The kernel fit puts them at 0.6338
    # and (0.9819, -0.4915) at these bandwidths.
    "upo_henon": (["upo -m2 -v0.05 -p1 -n300 -V0 henon.dat",
                   "upo -m2 -v0.1 -p2 -n300 -V0 henon.dat"], 0, 60, 1e-4),
}


def find_binaries(bindir):
    """Directories to search for the TISEAN programs, in order."""
    if bindir:
        return [Path(bindir).resolve()]
    return [ROOT / "source_c", ROOT / "source_f", ROOT / "source_f" / "randomize"]


def resolve(cmd, dirs):
    prog, _, rest = cmd.partition(" ")
    for d in dirs:
        exe = d / prog
        if exe.is_file() and os.access(exe, os.X_OK):
            return [str(exe)] + rest.split()
    raise FileNotFoundError(f"{prog} not found in {', '.join(map(str, dirs))} (run make?)")


def run_case(name, dirs):
    """Run a case; return (exit status of the last command, {output name: text})."""
    cmds, _, timeout, _ = CASES[name]
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for f in DATA.iterdir():
            shutil.copy(f, tmp / f.name)
        inputs = {f.name for f in DATA.iterdir()}
        outputs = {}
        status = None
        for i, cmd in enumerate(cmds):
            try:
                proc = subprocess.run(resolve(cmd, dirs), cwd=tmp, capture_output=True,
                                      text=True, errors="replace", timeout=timeout)
            except subprocess.TimeoutExpired:
                return "timeout", {}
            status = proc.returncode
            if proc.stdout:
                outputs[f"stdout.{i + 1}"] = proc.stdout
        for f in sorted(tmp.iterdir()):
            if f.name not in inputs:
                outputs[f.name] = f.read_text(errors="replace")
        return status, outputs


def as_number(tok):
    try:
        return float(tok.replace("D", "E").replace("d", "e"))
    except ValueError:
        return None


def compare(got, want, rtol, atol=ATOL):
    """Return a description of the first difference, or None."""
    gl, wl = got.splitlines(), want.splitlines()
    if len(gl) != len(wl):
        return f"{len(gl)} lines, expected {len(wl)}"
    for n, (g, w) in enumerate(zip(gl, wl), 1):
        gt, wt = g.split(), w.split()
        if len(gt) != len(wt):
            return f"line {n}: {g!r}, expected {w!r}"
        for a, b in zip(gt, wt):
            x, y = as_number(a), as_number(b)
            if x is None or y is None:
                if a != b:
                    return f"line {n}: {g!r}, expected {w!r}"
            elif not (x == y or (math.isnan(x) and math.isnan(y))
                      or abs(x - y) <= atol + rtol * max(abs(x), abs(y))):
                return f"line {n}: {a}, expected {b}"
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("cases", nargs="*", help="run only cases whose name starts with these")
    ap.add_argument("--bindir", help="directory holding the TISEAN programs")
    ap.add_argument("--update", action="store_true", help="rewrite the reference outputs")
    args = ap.parse_args()

    dirs = find_binaries(args.bindir)
    names = [n for n in CASES if not args.cases or any(n.startswith(c) for c in args.cases)]
    failed = []
    for name in names:
        want_status, rtol = CASES[name][1], CASES[name][3]
        status, outputs = run_case(name, dirs)
        problems = []
        if status != want_status:
            problems.append(f"exit status {status}, expected {want_status}")
        ref = EXPECTED / name
        if args.update and not problems and not name.startswith("version_"):
            shutil.rmtree(ref, ignore_errors=True)
            ref.mkdir(parents=True)
            for out, text in outputs.items():
                (ref / out).write_text(text)
        elif not problems:
            want = {f.name: f.read_text() for f in sorted(ref.iterdir())} if ref.is_dir() else {}
            if name.startswith("version_"):  # the version comes from version.sh, not a reference output
                # (the build date is masked: the programs may have been built on another day)
                want = {"stdout.1": BUILT.sub("built -", subprocess.run(
                    ["sh", str(ROOT / "version.sh")], capture_output=True, text=True).stdout)}
                outputs = {k: BUILT.sub("built -", t) for k, t in outputs.items()}
            if set(outputs) != set(want):
                problems.append(f"wrote {sorted(outputs)}, expected {sorted(want)}")
            for out in sorted(set(outputs) & set(want)):
                diff = compare(outputs[out], want[out], rtol, ATOL_CASE.get(name, ATOL))
                if diff:
                    problems.append(f"{out}: {diff}")
        print(f"{'FAIL' if problems else 'ok  '} {name}")
        for p in problems:
            print(f"       {p}")
        if problems:
            failed.append(name)
    print(f"\n{len(names) - len(failed)} of {len(names)} cases passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
