# TISEAN

TISEAN is a package of about 80 programs for nonlinear time-series analysis: embedding, correlation dimension, Lyapunov exponents, nonlinear prediction and noise reduction, surrogate data, and more.
It was written by Rainer Hegger, Holger Kantz and Thomas Schreiber, and is described in R. Hegger, H. Kantz and T. Schreiber, *Practical implementation of nonlinear time series methods: The TISEAN package*, Chaos **9**, 413 (1999), [doi:10.1063/1.166424](https://doi.org/10.1063/1.166424).
The original release is on the [TISEAN website](https://www.pks.mpg.de/tisean/).

This repository has TISEAN 3.0.1, the authors' last release (2007), in two forms:

- **The current version, for new work.** The same programs, with bug fixes, builds for today's compilers on Linux and macOS, a modern command line, and tests that run on every change. It is built from source, as in the [quick start](#quick-start).
- **The original, archived, for reproducing published results and for the historical record.** 3.0.1 exactly as released, built with the compilers of 2007, in three forms: statically linked programs that run on any x86-64 Linux, the same programs as a Docker image, and a recipe that rebuilds them from the original source. See [the original 3.0.1](#the-original-301).

This is not an official TISEAN release.

## What is different from 3.0.1

- **Fixes**: crashes, hangs, out-of-range reads and wrong results. [CHANGELOG.md](CHANGELOG.md) lists them by program and says for each whether it changes the output.
- **Builds**: `./configure && make` works with GCC, clang and gfortran on Linux and macOS. Tests compare the programs' output with reference output, and continuous integration runs them on every change, including with AddressSanitizer and as FORTRAN 77.
- **Command line**: `--help` and `--version` on every program, a `tisean` command that runs any of them, with output as TSV or JSON, and [exit statuses](#using-tisean) a script can rely on.
- **History**: the first commit is the 3.0.1 tarball exactly as released, tagged `upstream-3.0.1`, and `git diff upstream-3.0.1` shows everything that differs. The authors' own fixes from 2007–2015 (Rainer Hegger's, with fixes from Piotr Held), prepared for a 3.0.2 that was never released, are merged with their original commits and tagged `authors-2015`. Many fixes since were developed for [hctsa](https://github.com/benfulcher/hctsa), which runs eleven TISEAN programs on large numbers of time series.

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

**No warranty.** Fixed and tested, but like every version of TISEAN it comes with no warranty (see the GPL).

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

## The original 3.0.1

A published result is only as good as the ability to rerun it, and results from the 1990s are often hard to reproduce today, because the exact code, compilers and systems they were computed with are gone.
Some of the fixes here change results, so a result computed with 3.0.1 may not be reproduced exactly by the current version; [CHANGELOG.md](CHANGELOG.md) says which programs that affects.
For the exact 2007 results, and as a record of the work, 3.0.1 is archived here as released, built the way it was built in 2007:

- The source is the release from the TISEAN website, checked against its SHA-256; it holds the same files as the tag `upstream-3.0.1`.
- It is compiled unmodified, with gcc 4.1 and g77 3.4 on Debian 4.0 "etch" (2007), in build images pinned by digest, and statically linked, so the programs need nothing from 2007 at run time.
- The Docker image holds only the 80 programs, the release tarball (source and documentation) and its license: no shell and no 2007 system.
- Continuous integration checks every build: 80 programs, no shell, and `d2` reproduces the reference output.
- The recipe downloads files that may disappear, so each version of it that builds is kept as a release named `tisean-3.0.1-2007-…`, with the tarball, the image and [ARCHIVE.md](docker/tisean-2007/ARCHIVE.md), its archive record.

**Chain of custody.** Every link can be checked by hand, and continuous integration checks them on every build of the 2007 programs:

| Link | Identity |
|---|---|
| The release on the TISEAN website, [`TISEAN_3.0.1.tar.gz`](https://www.pks.mpg.de/tisean/TISEAN_3.0.1.tar.gz) | SHA-256 `cd6662505a2e411218f5d34ccb8bf206a6148b6c79b1cc8e4fa4dc11dfd00534` |
| The tag `upstream-3.0.1`, the first commit of this repository | commit `bc54f4b3eadbf3f5abccf97e80b56a002735610f`, holding the same 890 files, byte for byte (the tarball also has two empty directories, which git cannot hold) |
| The copy kept in the 2007 Docker image, `/share/tisean/source/TISEAN_3.0.1.tar.gz` | the same SHA-256 as the release on the website |
| Each 2007 release (`tisean-3.0.1-2007-…`) | its `SHA256SUMS` lists the SHA-256 of the programs tarball and the image |

Three ways to run it, easiest first.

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

**Use it with care.** It keeps every bug of 3.0.1, including the crashes and hangs fixed here, and runs a long-unsupported system: use it to compare with old results, on data you made yourself, with the network off.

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
