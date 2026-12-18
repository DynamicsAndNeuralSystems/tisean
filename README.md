# TISEAN

TISEAN is a package of about 80 programs for nonlinear time-series analysis: embedding, correlation dimension, Lyapunov exponents, nonlinear prediction and noise reduction, surrogate data, and more.
It was written by Rainer Hegger, Holger Kantz and Thomas Schreiber, and is described in R. Hegger, H. Kantz and T. Schreiber, *Practical implementation of nonlinear time series methods: The TISEAN package*, Chaos **9**, 413 (1999), [doi:10.1063/1.166424](https://doi.org/10.1063/1.166424).
The original release is on the [TISEAN website](https://www.pks.mpg.de/tisean/).

This repository keeps TISEAN running, in two forms, both from TISEAN 3.0.1, the authors' last release (2007):

- **A current version**, for new work: the same programs, fixed up to modern standards. It builds with today's compilers (GCC, clang, gfortran) on Linux and macOS, with bug fixes, hardening against bad input, a modern command line (`--help` and `--version` on every program, and one `tisean` command with TSV and JSON output), and tests on every change.
- **The original, preserved**, for reproducing published results: 3.0.1 exactly as released, built with the compilers of 2007, as long-term binaries. They are statically linked programs for x86-64 Linux that need nothing installed, plus a Docker image, kept as releases of this repository in case the 2007 tools disappear. See [the original 3.0.1](#the-original-301-and-reproducing-old-results).

This is not an official TISEAN release.

## Quick start

You need a C compiler, a Fortran compiler, `make`, `git` and `python3`:

```sh
sudo apt install build-essential gfortran git python3     # Debian, Ubuntu; on macOS: brew install gcc
```

To try it, paste this: it checks out a clean copy into a new folder `tisean-try`, builds it there, checks the build against the reference output, and runs it on the Hénon map.

```sh
git clone https://github.com/DynamicsAndNeuralSystems/tisean.git tisean-try && cd tisean-try
./configure --prefix="$PWD/inst" && make && make install
python3 tests/run_tests.py --bindir inst/bin     # every case should pass
export PATH="$PWD/inst/bin:$PATH"
henon -l1000 -V0 -o henon.dat && d2 -d1 -M1,4 -t10 -V0 henon.dat && ls henon.dat.*
```

Nothing is installed outside `tisean-try`; `cd .. && rm -rf tisean-try` removes it all.

To install it for good (here into `~/.local/bin`):

```sh
./configure --prefix=$HOME/.local
make
make install
```

Try it on the Hénon map:

```sh
henon -l1000 -V0 -o henon.dat              # 1000 points of the Hénon map
d2 -d1 -M1,4 -t10 -V0 henon.dat            # correlation dimension: writes henon.dat.d2, .c2, .h2
tisean --format tsv mutual -V0 henon.dat   # mutual information, as a table
```

Windows: use WSL.

## Using TISEAN

Each program does one job and is run from the command line.
`tisean --list` lists them; `<program> -h` (or `--help`) shows its options, and `--version` prints the version.
The full manual is in [docs/](docs/) (open `index.html`) and on the [TISEAN website](https://www.pks.mpg.de/tisean/Tisean_3.0.1/index.html).

Programs read a data file named on the command line (or standard input) and write to standard output or to files named after the input (`henon.dat.d2`).
`-V0` turns off the progress messages.
A program that cannot do what was asked exits with a nonzero status and a message, for instance when the series is too short for the embedding or a data file cannot be opened.

### The `tisean` command

`tisean d2 -M1,4 data.dat` is the same as `d2 -M1,4 data.dat`.
`tisean` looks for the programs next to itself first, so you can install TISEAN in a directory of its own and put only `tisean` on your PATH; generic names such as `delay`, `rms` or `events` then don't collide with other software.

`--format tsv` or `--format json` converts what a program writes to standard output, and `--convert` converts output files written earlier:

```sh
tisean --format json mutual -V0 data.dat > mutual.json
tisean --format tsv --convert data.dat.d2
```

TSV has a header row (`block`, `c1`, `c2`, ...) and one row per data line; blank lines in the output, which separate blocks such as embedding dimensions, become the block number.
JSON records the program, version, arguments and exit status, and per block the comment lines and the rows; nan and inf become `null`.
The programs' own output is unchanged. The conversion needs only `sh` and `awk`.

## Checking your installation

```sh
python3 tests/run_tests.py                         # after make: the programs in source_c/ and source_f/
python3 tests/run_tests.py --bindir ~/.local/bin   # or the installed programs
```

The tests run programs on known data and compare their output with reference output in `tests/expected/`, to a relative tolerance of 1e-6 (1e-5 for the single-precision `c1`).
They cover the programs used by [hctsa](https://github.com/benfulcher/hctsa) (`boxcount`, `c1`, `c2d`, `c2g`, `c2t`, `d2`, `false_nearest`, `lyap_r`, `lyap_spec`, `nrlazy`, `nstat_z`) with hctsa's command lines, every bug fixed here, `--version` and the `tisean` command.
Continuous integration runs them on every change with GCC, clang, FORTRAN 77 (f2c) and AddressSanitizer.
Bug reports and fixes for any program are welcome.

## The original 3.0.1, and reproducing old results

TISEAN 3.0.1 was released in March 2007. Some of the fixes here change results, so a published result computed with 3.0.1 may not be reproduced exactly by the current programs.
[CHANGELOG.md](CHANGELOG.md) lists the changes by program and says for each whether it changes the output; the git history has every change since the original.

- **The original source.** The first commit is the 3.0.1 tarball exactly as released, tagged `upstream-3.0.1`; `git diff upstream-3.0.1` shows everything that differs.
  The authors' own later fixes (2007–2015, by Rainer Hegger, with fixes from Piotr Held), prepared for a 3.0.2 that was never released, are merged with their original commits and tagged `authors-2015`.
  Many of the fixes since were developed for [hctsa](https://github.com/benfulcher/hctsa), which runs eleven TISEAN programs on large numbers of time series.
- **The 2007 build.** [docker/tisean-2007/Dockerfile](docker/tisean-2007/Dockerfile) builds the original 3.0.1, unmodified, with the compilers of its day: gcc 4.1 and g77 3.4 on Debian 4.0 "etch".
  The image holds only the 80 statically linked programs, the release tarball and its license; [ARCHIVE.md](docker/tisean-2007/ARCHIVE.md) is its archive record.

  ```sh
  docker build -t tisean:3.0.1-2007 docker/tisean-2007
  docker run --rm --network none -u "$(id -u):$(id -g)" -v "$PWD":/work tisean:3.0.1-2007 d2 -M1,4 data.dat
  ```

  **Not to be used for navigation.** It keeps every bug of 3.0.1, including the crashes and hangs fixed here, and runs a long-unsupported system: use it to compare with old results, on data you made yourself, with the network off.
  Its recipe downloads files that may disappear, so each version of the recipe that builds is also attached to a release named `tisean-3.0.1-2007-…`; `docker load < tisean-3.0.1-2007.image.tar.gz` and it runs as above.
  The programs are statically linked, so the same release also has them as a plain archive, `tisean-3.0.1-2007-bin.tar.gz`, that runs on any x86-64 Linux without Docker; ARCHIVE.md says how to use it decades from now.

  **How long will the binaries last? A guess.** They need three things.
  An x86-64 processor: the architecture dates from 2003 and still runs most desktops and servers.
  A Linux kernel that keeps its old system calls: Linux treats breaking old programs as a bug, and static programs from the 1990s still run.
  And one legacy kernel feature, the vsyscall page, which the 2007 C library uses to read the clock: current kernels emulate it by default (`vsyscall=xonly`), but a kernel built or booted with `vsyscall=none` will likely crash these programs, so boot it with `vsyscall=xonly` or use an emulator.
  Our guess: they run natively into the 2040s, and under an x86-64 emulator for as long as anyone keeps one, which is probably longer than GitHub will be around; [Software Heritage](https://www.softwareheritage.org/) archives public GitHub repositories, and a copy of the release kept elsewhere doesn't hurt.

  **Emulating x86-64 later**, the way people run 1980s Atari programs today, should be easy for these programs.
  x86-64 is documented instruction by instruction in public Intel and AMD manuals, and emulators that run x86-64 Linux programs on other processors already exist (QEMU, Box64, FEX, Apple's Rosetta 2).
  These programs are a small target: statically linked, so there is no operating system to emulate, only ordinary floating-point arithmetic and a dozen Linux system calls (open, read, write, allocate memory, read the clock, exit).
  Beyond that, the source code in the tarball is C and FORTRAN 77, which will still be compilable long after any particular binary stops running.

## Citing

If you use TISEAN, please cite R. Hegger, H. Kantz and T. Schreiber, Chaos **9**, 413 (1999), [doi:10.1063/1.166424](https://doi.org/10.1063/1.166424), and, for the surrogate data programs, T. Schreiber and A. Schmitz, *Surrogate time series*, Physica D **142**, 346 (2000), [doi:10.1016/S0167-2789(00)00043-9](https://doi.org/10.1016/S0167-2789(00)00043-9).

## Maintenance

Maintained by the [Dynamics and Neural Systems group](https://github.com/DynamicsAndNeuralSystems) at the University of Sydney.

## License

TISEAN is licensed under the GNU General Public License, version 2 or later (see [COPYING](COPYING)).
The copyright to each program is held by the authors named in its source code.
Changes in this repository are under the same license.
