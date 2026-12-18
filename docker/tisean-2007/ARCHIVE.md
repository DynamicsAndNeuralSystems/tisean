# TISEAN 3.0.1, built the way it was built in 2007

*An archive record for the release kit of the 2007 build (docker/tisean-2007/Dockerfile).
Written for whoever finds this folder later: a student, a
scientist checking an old paper, or one of our nieces and nephews.*

## What this is

In the 1990s three physicists, Rainer Hegger, Holger Kantz and Thomas
Schreiber, wrote a set of small programs called **TISEAN**. They study
time series: lists of numbers measured one after another, like a heartbeat,
the weather or the voltage in a circuit. Given such a list, the programs ask
questions like "is this chaos or just noise?" and "how many hidden variables
are driving it?". Hundreds of published papers used them.

The last version the authors released was **TISEAN 3.0.1, in March 2007**
(the newest file in the release is dated 8 March 2007). Programs like these
slowly stop working as computers change. Compilers get stricter, operating
systems move on, and one day the old instructions no longer build anything.

This folder keeps TISEAN 3.0.1 **working, exactly as it was**. It holds the
original programs, compiled with the same kind of tools people had in 2007,
packed in a box (a container image) that still runs on a modern computer.

## Why keep it

If someone wants to check a result published with TISEAN in, say, 2010,
they need the program as it was then, bugs and all, not a newer, fixed one.
Newer versions give different answers in some cases, because bugs were fixed.
This archive lets anyone run the old one and compare.

## Handle with care

```
 +--------------------------------------------------------------------+
 |                            WARNING                                 |
 |                                                                    |
 |   NOT TO BE USED FOR NAVIGATION.                                   |
 |                                                                    |
 |   This product is intended for historical reference only. Do not   |
 |   use it to steer ships, land aircraft, dose patients, forecast    |
 |   weather you intend to go out in, or settle arguments about       |
 |   whether the stock market is chaotic. Results may be bugs from    |
 |   2007 working exactly as designed.                                |
 |                                                                    |
 |   Press any key to acknowledge. (There is no shell. Pressing       |
 |   keys will not help.)                                             |
 +--------------------------------------------------------------------+
```

In plain words:

- **Not to be used for navigation.** Don't rely on it for anything that matters.
- It has known bugs: on some inputs it crashes, hangs or reads memory it
  shouldn't. They are listed in the repository's CHANGELOG.md.
- Run it with the network switched off (`--network none`), on data you made
  yourself.
- For real work, build the current TISEAN from source.

## What is in the box

| Item | What it is |
|---|---|
| `tisean-3.0.1-2007-bin.tar.gz` | The same programs as a plain archive, for use without Docker. |
| `tisean-3.0.1-2007.image.tar.gz` | **The artifact.** A container image with the 80 TISEAN programs, the original source code and its license. Nothing else: no operating system, not even a command shell. |
| `TISEAN_3.0.1.tar.gz` | The original release, as the authors published it. |
| `debs/` | The 16 software packages used to build it: the GNU C compiler 4.1.1, the GNU FORTRAN 77 compiler g77 3.4.6, `make`, and the C library. |
| `debian-eol-etch.image.tar.gz` | The operating system it was built on: Debian 4.0 "etch", released April 2007. |
| `tisean-build-3.0.1-2007.image.tar.gz` | The workshop: etch with the compilers installed and the build done. A spare copy. |
| `Dockerfile` | The recipe, fetching its ingredients from the internet. |
| `Dockerfile.offline` | The same recipe, using only the ingredients in this folder. |
| `SHA256SUMS` | A fingerprint of every file, to check nothing has changed. |
| `README.txt` | The short version of this page. |

## Where everything came from (provenance)

- **The source code**: `TISEAN_3.0.1.tar.gz`, downloaded from the authors'
  website at the Max Planck Institute for the Physics of Complex Systems,
  www.pks.mpg.de/tisean/TISEAN_3.0.1.tar.gz. Its SHA-256 fingerprint is
  `cd6662505a2e411218f5d34ccb8bf206a6148b6c79b1cc8e4fa4dc11dfd00534`.
  Two copies fetched separately in December 2026 matched. It holds 910
  entries, the same files as the tag `upstream-3.0.1` in the
  repository (the tarball also has two empty folders, which git cannot store).
- **The operating system**: the Docker image `debian/eol:etch`, kept by
  Debian's end-of-life image project, fingerprint
  `sha256:9fb6015b4c3f348fdfae6f6e7b22e5bf6f64de9cdcd45ed4c388300c48a47453`.
- **The compilers**: Debian etch packages from archive.debian.org, checked
  against Debian's signatures when installed. Debian's security-update archive
  for etch was left out: its signing key expired in 2012, and updates from
  after 2007 would make the build less like 2007 anyway.

## How it was made

1. Start the 2007 operating system (Debian etch).
2. Install gcc 4.1.1 and g77 3.4.6 from Debian's archive.
3. Unpack the original TISEAN release and build it with those compilers, the
   way its own instructions say (`./configure`, `make`, `make install`).
   One change from a 2007 build: every program is linked *statically*, so it
   carries everything it needs inside itself and the 2007 system can be left
   behind. All 80 programs built.
4. Copy only the finished programs, the source tarball and the license into
   an empty image. That empty image is the artifact.

Made on 18 December 2026.

## How we know it is right

- **Same answer twice.** The recipe was run twice, once fetching from the
  internet and once from this folder alone with the network switched off. The
  80 programs came out **byte for byte identical**.
- **Same answer as today.** The 2007 `d2` program (correlation dimension)
  gave the same numbers, to 6 significant digits, as the current version
  on the same test data.
- **It still runs.** The 2007 programs run on a Linux kernel from 2026.

Fingerprints to check against:

| What | SHA-256 |
|---|---|
| The image, as loaded (`docker images --no-trunc`) | `0720e49911a7d64b4849f5948ddc0a354dfe9b33e07709231e33ca6ac08ae91b` |
| The image file `tisean-3.0.1-2007.image.tar.gz` | `03bc02cf9335061e68f976bac716faee1768ec36f3cc6c33b7838a544422130e` |
| The 80 programs (`sha256sum bin/*` inside the image, then `sha256sum` of that list) | `a9dd81a5c8a2af2fe7f015a66107ce6f4867a37df759ef24a1be1652df656f59` |

To check every file in this folder: `sha256sum -c SHA256SUMS`.

## How to use it

You need Docker (www.docker.com).

```sh
docker load -i tisean-3.0.1-2007.image.tar.gz
docker run --rm --network none -u "$(id -u):$(id -g)" -v "$PWD":/work \
    tisean:3.0.1-2007 d2 -M1,4 mydata.dat
```

This runs the program `d2` on the file `mydata.dat` in your current folder,
and writes its results there. Replace `d2 -M1,4` with any TISEAN program and
its options; `-h` shows a program's options. The original documentation is in
the release tarball (open `index.html`).

## How to rebuild it from this folder alone

```sh
docker load -i debian-eol-etch.image.tar.gz
docker build --network none -f Dockerfile.offline -t tisean:3.0.1-2007 .
```

## Without Docker: the programs alone

The release also has `tisean-3.0.1-2007-bin.tar.gz`, the same 80 programs as a
plain archive, with no container around them:

```sh
tar xzf tisean-3.0.1-2007-bin.tar.gz
cd tisean-3.0.1-2007
bin/d2 -M1,4 mydata.dat
```

Inside are `bin/` (the programs), `COPYING` (the license),
`TISEAN_3.0.1.tar.gz` (the source code and the original manual) and this
record. Nothing needs installing. The programs are statically linked: each
one carries everything it needs from 2007, and asks the computer only for the
basic services of the Linux kernel (open a file, read, write, allocate
memory, exit).

## Fifty years from now

Docker may be gone by then; that is why the plain archive exists. Here is
what the programs need, from the most likely to the least.

1. **A Linux computer with an x86-64 processor** (64-bit Intel or AMD).
   The programs talk to the Linux kernel directly, and Linux has kept those
   basic services unchanged since the 1990s; its developers treat breaking
   old programs as a bug. Unpack the archive and run the programs, as above.
2. **A Linux computer with a different processor** (ARM, RISC-V, or whatever
   comes next). Use an emulator that runs x86-64 Linux programs one at a time,
   such as QEMU's user mode: `qemu-x86_64 bin/d2 -M1,4 mydata.dat`. QEMU has
   emulated old processors faithfully for decades; something like it will
   still exist.
3. **No Linux at all.** Use a full-system emulator (QEMU, or its successor)
   to run any x86-64 Linux, then step 1 inside it.
4. **No emulator either.** The source code is in `TISEAN_3.0.1.tar.gz`: C and
   FORTRAN 77, two of the most widely re-implemented programming languages
   there are. Build it with the compilers of your day (the repository this
   came from shows the changes it took to build with modern compilers).
   The methods themselves are described in the paper cited in the manual, so
   even without the code the calculations can be done again.

The data are plain text: one number per line, or several in columns. Any
computer that can read a text file can prepare input for these programs and
read their output.

To check that the archive is the one described here, compare its SHA-256
fingerprint with `SHA256SUMS` in the release it came from.

## Notes from the archivist

- **On the compilers.** g77, the FORTRAN 77 compiler used here, was already
  being retired from GCC when TISEAN 3.0.1 came out. Building TISEAN with it
  in 2026 is a little like restoring a clock with tools from the clockmaker's
  own workbench, if the workbench had to be fetched from a museum basement.
- **On the operating system.** Debian 4.0 "etch" was named after the
  Etch A Sketch in Toy Story. Its signing key for security updates expired in
  2012, so it now does exactly one thing: build this.
- **On the box.** The finished image has no shell, no network tools, and no
  package manager. If you try to log in, nothing happens. This is the most
  secure computer in the house, mainly because it can't do anything.
- **On the bugs.** They are original. Please don't fix them here; they have
  been fixed in the current version, and here they are part of the exhibit.
  A program that hangs on a three-number file is doing what it did in 2007.
- **On chaos.** If the programs tell you your data are chaotic, that is a
  scientific finding. If they tell you your life is chaotic, that is not what
  they measure.

## Rights

TISEAN is free software under the GNU General Public License, version 2 or
later. Copyright © 1998-2007 Rainer Hegger, Holger Kantz and Thomas Schreiber.
The license (`COPYING`) and the complete source code travel inside the image.
The Debian packages carry their own free-software licenses.

## Where copies live

The recipe can stop working on its own: it downloads the release from the
TISEAN website, the system from Docker Hub and the packages from
archive.debian.org, and any of them may go away. So the result is kept, not
just the recipe. Each time a new version of the recipe builds,
continuous integration attaches the image to a release of the repository,
named `tisean-3.0.1-2007-` followed by a fingerprint of the recipe.
When the recipe no longer builds, it checks the latest of those instead.

To use one, download `tisean-3.0.1-2007.image.tar.gz` and `SHA256SUMS` from
the release, check the one against the other, and

    docker load < tisean-3.0.1-2007.image.tar.gz
