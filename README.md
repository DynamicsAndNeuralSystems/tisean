# TISEAN

TISEAN is a package of about 80 programs for nonlinear time-series analysis: embedding, correlation dimension, Lyapunov exponents, nonlinear prediction and noise reduction, surrogate data, and more.
It was written by Rainer Hegger, Holger Kantz and Thomas Schreiber, and is described in R. Hegger, H. Kantz and T. Schreiber, *Practical implementation of nonlinear time series methods: The TISEAN package*, Chaos **9**, 413 (1999), [doi:10.1063/1.166424](https://doi.org/10.1063/1.166424).
The original release is on the [TISEAN website](https://www.pks.mpg.de/tisean/).

This repository keeps TISEAN running, in two forms, both from TISEAN 3.0.1, the authors' last release (2007):

- **A current version**, for new work: the same programs, fixed up to modern standards. It builds with today's compilers (GCC, clang, gfortran) on Linux and macOS, with bug fixes, hardening against bad input, a modern command-line interface (`--help` and the like), tooling for use by people or agents, and tests on every change.
- **The original, preserved**, for reproducing published results: 3.0.1 exactly as released, built with the compilers of 2007, as long-term binaries. They are statically linked programs for x86-64 Linux that need nothing installed, plus a Docker image, kept as releases of this repository in case the 2007 tools disappear. See [the original 3.0.1](#the-original-301-and-reproducing-old-results).

This is not an official TISEAN release.

## Quick start

You need a C compiler, a Fortran compiler, `make`, `git` and `python3`:

```sh
sudo apt install build-essential gfortran git python3     # Debian, Ubuntu; on macOS: brew install gcc
```

Get it, build it, and check the build against the reference output:

```sh
git clone https://github.com/DynamicsAndNeuralSystems/tisean.git && cd tisean
./configure && make
python3 tests/run_tests.py     # every case should pass
```

Try it on the Hénon map:

```sh
./tisean henon -l1000 -V0 -o henon.dat       # 1000 points of the Hénon map
./tisean d2 -d1 -M1,4 -t10 -V0 henon.dat     # correlation dimension: writes henon.dat.d2, .c2, .h2
./tisean --format tsv mutual -V0 henon.dat   # mutual information, as a table
```

Nothing is installed. To install it, and for macOS, other compilers and the FORTRAN 77 build, see [BUILDING.md](BUILDING.md). Windows: use WSL.

**Not to be used for navigation.** Fixed and tested, but like every version of TISEAN it comes with no warranty (see the GPL).

## Using TISEAN

Each program does one job and is run from the command line.
`tisean --list` lists them; `<program> -h` (or `--help`) shows its options, and `--version` prints the version.
The full manual is in [docs/](docs/) (open `index.html`) and on the [TISEAN website](https://www.pks.mpg.de/tisean/Tisean_3.0.1/index.html).

Programs read a data file named on the command line (or standard input) and write to standard output or to files named after the input (`henon.dat.d2`).
`-V0` turns off the progress messages.
A program that cannot do what was asked exits with a nonzero status and a message on standard error, so a script or an agent can rely on the status:

| Status | Meaning |
|---|---|
| 0 | done (also for `-h`, `--help` and `--version`) |
| 26 | a data file cannot be opened |
| 27 | an option the program does not know |
| 28 | a required option is missing (the usage follows) |
| other | the program's own checks, for instance a series too short for the embedding |

Most programs write their results to files named after the input (`data.dat.d2`), replacing any from an earlier run; `-o` names the output instead.

### The `tisean` command

`tisean d2 -M1,4 data.dat` is the same as `d2 -M1,4 data.dat`.
`tisean` looks for the programs next to itself first, so you can install TISEAN in a directory of its own and put only `tisean` (or a link to it) on your PATH, as [BUILDING.md](BUILDING.md) shows; generic names such as `delay`, `rms` or `events` then don't collide with other software.

`--format tsv` or `--format json` converts what a program writes to standard output, and `--convert` converts output files written earlier:

```sh
tisean --format json mutual -V0 data.dat > mutual.json
tisean --format tsv --convert data.dat.d2
```

TSV has a header row (`block`, `c1`, `c2`, ...) and one row per data line; blank lines in the output, which separate blocks such as embedding dimensions, become the block number.
JSON records the program, version, arguments and exit status, and per block the comment lines and the rows; nan and inf become `null`.
The programs' own output is unchanged. The conversion needs only `sh` and `awk`.

Bug reports and fixes for any program are welcome.

## The original 3.0.1, and reproducing old results

A published result is only as good as the ability to rerun it.
Results from the 1990s are often hard to reproduce today, because the exact code, compilers and systems they were computed with are gone.
The original 3.0.1 is kept runnable here, exactly as released, so that results computed with TISEAN don't share that fate.

TISEAN 3.0.1 was released in March 2007. Some of the fixes here change results, so a published result computed with 3.0.1 may not be reproduced exactly by the current programs.
[CHANGELOG.md](CHANGELOG.md) lists the changes by program and says for each whether it changes the output.
For the exact 2007 results, the original 3.0.1 is kept here built with the compilers of 2007. Three ways to run it, easiest first.

**1. The programs.** 80 statically linked programs, in a tarball, that run on any x86-64 Linux with nothing installed:

```sh
curl -LO https://github.com/DynamicsAndNeuralSystems/tisean/releases/latest/download/tisean-3.0.1-2007-bin.tar.gz
tar xzf tisean-3.0.1-2007-bin.tar.gz && cd tisean-3.0.1-2007
bin/henon -l1000 -V0 -o henon.dat && bin/d2 -d1 -M1,4 -t10 -V0 henon.dat && ls henon.dat.*
```

**2. The same programs as a Docker image**, run with the network off:

```sh
curl -LO https://github.com/DynamicsAndNeuralSystems/tisean/releases/latest/download/tisean-3.0.1-2007.image.tar.gz
docker load < tisean-3.0.1-2007.image.tar.gz
docker run --rm --network none -u "$(id -u):$(id -g)" -v "$PWD":/work tisean:3.0.1-2007 henon -l1000 -V0 -o henon.dat
docker run --rm --network none -u "$(id -u):$(id -g)" -v "$PWD":/work tisean:3.0.1-2007 d2 -d1 -M1,4 -t10 -V0 henon.dat
```

**3. Rebuilt from the original source**, with the compilers of 2007 (gcc 4.1 and g77 3.4). They only run on a system of their day, so the build runs inside a Docker container of Debian 4.0 "etch", from the recipe in this repository, which downloads all of it:

```sh
git clone https://github.com/DynamicsAndNeuralSystems/tisean.git && cd tisean
docker build -t tisean:3.0.1-2007 docker/tisean-2007     # then run it as in 2
```

**Not to be used for navigation.** It keeps every bug of 3.0.1, including the crashes and hangs fixed here, and runs a long-unsupported system: use it to compare with old results, on data you made yourself, with the network off.

**The original source.** The first commit is the 3.0.1 tarball exactly as released, tagged `upstream-3.0.1`; `git diff upstream-3.0.1` shows everything that differs.
The authors' own later fixes (2007–2015, by Rainer Hegger, with fixes from Piotr Held), prepared for a 3.0.2 that was never released, are merged with their original commits and tagged `authors-2015`.
Many of the fixes since were developed for [hctsa](https://github.com/benfulcher/hctsa), which runs eleven TISEAN programs on large numbers of time series.

**The 2007 build.** [docker/tisean-2007/Dockerfile](docker/tisean-2007/Dockerfile) builds the original 3.0.1, unmodified; the image holds only the 80 programs, the release tarball and its license.
[ARCHIVE.md](docker/tisean-2007/ARCHIVE.md) is its archive record, and says how to use the programs decades from now.
The recipe downloads files that may disappear, so each version of it that builds is attached to a release named `tisean-3.0.1-2007-…`, with the tarball and the image used above.

**What the programs need.** This holds for the tarball; the Docker image is the same programs, and needs Docker.
An x86-64 processor, and a Linux kernel: Linux keeps its old system calls, and static programs from the 1990s still run.
One legacy kernel feature, the vsyscall page, which the 2007 C library uses to read the clock: current kernels emulate it by default (`vsyscall=xonly`), but a kernel built or booted with `vsyscall=none` will likely crash these programs.
Where these are gone, an x86-64 emulator can run them: they are statically linked, and use only a dozen Linux system calls.
The source in the tarball is C and FORTRAN 77, which current compilers still build.
[Software Heritage](https://www.softwareheritage.org/) archives public GitHub repositories; a copy of the release kept somewhere else doesn't hurt.

## Citing

If you use TISEAN, please cite R. Hegger, H. Kantz and T. Schreiber, Chaos **9**, 413 (1999), [doi:10.1063/1.166424](https://doi.org/10.1063/1.166424), and, for the surrogate data programs, T. Schreiber and A. Schmitz, *Surrogate time series*, Physica D **142**, 346 (2000), [doi:10.1016/S0167-2789(00)00043-9](https://doi.org/10.1016/S0167-2789(00)00043-9).

For a reproducible result, also give the version of the programs used: the commit hash of this repository (`git rev-parse HEAD` in the clone), or, for the original, the release `tisean-3.0.1-2007` and the tag `upstream-3.0.1`.

## Maintenance

Maintained by the [Dynamics and Neural Systems group](https://github.com/DynamicsAndNeuralSystems) at the University of Sydney.

## License

TISEAN is licensed under the GNU General Public License, version 2 or later (see [COPYING](COPYING)).
The copyright to each program is held by the authors named in its source code.
Changes in this repository are under the same license.
