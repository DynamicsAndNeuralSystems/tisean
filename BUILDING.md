# Building and installing TISEAN

The [README](README.md) has the short version: `./configure && make`, then run the programs through `./tisean` in the source tree, with nothing installed.
This page has the rest.

## What you need

A C compiler, a Fortran compiler, `make`, and `python3` for the tests.

| System | Install |
|---|---|
| Debian, Ubuntu | `sudo apt install build-essential gfortran git python3` |
| Fedora | `sudo dnf install gcc gcc-gfortran make git python3` |
| macOS | `brew install gcc` (for gfortran; the C compiler is Apple's clang) |
| Windows | use WSL and follow the Linux instructions |

## Build and test

```sh
./configure
make
python3 tests/run_tests.py
```

The programs are built in `source_c/`, `source_f/` and `source_f/randomize/`.
`./tisean <program>` runs any of them from there, and `./tisean --list` lists them; all 80 should be there.

The tests run programs on known data and compare their output with reference output in `tests/expected/`, to a relative tolerance of 1e-6 (1e-5 for the single-precision `c1`).
They cover the programs used by [hctsa](https://github.com/benfulcher/hctsa) (`boxcount`, `c1`, `c2d`, `c2g`, `c2t`, `d2`, `false_nearest`, `lyap_r`, `lyap_spec`, `nrlazy`, `nstat_z`) with hctsa's command lines, every bug fixed here, `--version` and the `tisean` command.
Twenty-three of the 33 cases that test results and fixes fail on TISEAN 3.0.1; the `fsle` and `nul_line` cases catch their out-of-range reads only in a build with AddressSanitizer.
`python3 tests/run_tests.py d2_henon upo_henon` runs only the cases named; if a program a case needs was not built, the run stops with "not found".
Continuous integration runs them on every change with GCC 14, clang on macOS, FORTRAN 77 (f2c) and AddressSanitizer ([.github/workflows/ci.yml](.github/workflows/ci.yml)).

## Install

The recommended way: the programs in a directory of their own, and only `tisean` on your PATH, so generic names such as `delay`, `rms` or `events` don't collide with other software.

```sh
./configure --prefix=$HOME/.local/tisean
make && make install
ln -s $HOME/.local/tisean/bin/tisean $HOME/.local/bin/tisean     # ~/.local/bin is on PATH on most Linux systems
tisean --list
```

`tisean` follows the link and finds the programs next to the real script.
To have every program on your PATH instead, use `--prefix=$HOME/.local` (programs in `~/.local/bin`), or the default `/usr/local` with `sudo make install`.

To check an installed copy:

```sh
python3 tests/run_tests.py --bindir $HOME/.local/tisean/bin
```

## Choosing the compilers

`configure` takes the compilers from `CC` and `FC`, and otherwise looks for them; it tries `gfortran -std=legacy`, then `gfortran`, then older names.
If it finds no Fortran compiler it says so and builds only the C programs, so check that `make` built all 80.

```sh
CC=gcc-14 FC=gfortran-14 ./configure          # a particular version
CC=clang ./configure                          # clang for C, gfortran for Fortran
```

On macOS, Homebrew installs gfortran with its version in the name (`gfortran-15`); if `configure` does not find it, name it:

```sh
FC=$(ls "$(brew --prefix)"/bin/gfortran-* | sort -V | tail -1) ./configure
```

Compiler flags go in `CFLAGS`, `FFLAGS` and `LDFLAGS` as usual.

## FORTRAN 77 (f2c and fort77)

The Fortran programs are FORTRAN 77 and build without gfortran, with `f2c` and its `fort77` driver (Debian and Ubuntu packages `f2c` and `fort77`):

```sh
CC=gcc FC=fort77 FFLAGS=-O LDFLAGS=/usr/lib/x86_64-linux-gnu/libf2c.a ./configure
make
```

The trap is the library. The shared libf2c brings an empty `MAIN__` that wins at link time, so every program exits silently with status 0.
`configure` tests a compiler by running a small program, so with the shared library it finds no working Fortran compiler and builds only the C programs; link the static `libf2c.a`, as above.
Name `fort77` rather than `f77`: on many systems `f77` is gfortran.

70 of the 80 programs build this way. The tests then pass for every case whose programs were built; continuous integration runs exactly those.

## AddressSanitizer and bounds checking

To look for memory errors, as continuous integration does:

```sh
CC=gcc FC=gfortran CFLAGS="-O1 -g -fsanitize=address -fno-omit-frame-pointer" FFLAGS="-O -fcheck=bounds" ./configure
make
ASAN_OPTIONS=detect_leaks=0 python3 tests/run_tests.py
```

The programs do not free their memory before exiting, so leaks are not errors: `detect_leaks=0` turns those reports off.

## The original 3.0.1

The README section [The original 3.0.1](README.md#the-original-301-and-reproducing-old-results) has the 2007 build, as ready-made programs and as a Docker image, and how to rebuild it.
The file `INSTALL` is the authors' own note from the original release, kept as it was.
