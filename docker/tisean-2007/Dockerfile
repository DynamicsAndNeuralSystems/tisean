# TISEAN 3.0.1 as it was built in 2007: the original release, unmodified,
# compiled with the compilers of its day (gcc 4.1 and g77 3.4 from Debian 4.0
# "etch", April 2007).
#
# A historical artifact, for reproducing published results and for comparing
# old output with this repository's fixed programs. It keeps every bug of
# 3.0.1, including the crashes and hangs fixed since (CHANGELOG.md).
#
# NOT TO BE USED FOR NAVIGATION. Do not rely on it for anything that matters, do not feed
# it data you did not make yourself, and do not give it network access.
# For real work, build this repository from source (README.md).
#
#   docker build -t tisean:3.0.1-2007 docker/tisean-2007
#   docker run --rm --network none -u "$(id -u):$(id -g)" -v "$PWD":/work \
#       tisean:3.0.1-2007 d2 -M1,4 data.dat
#
# The final image holds only the statically linked programs, the original
# source tarball and its license: no shell, no package manager, no 2007
# libraries. The 2007 system exists only in the build stage.

# The original release from the TISEAN website, checked against its SHA-256.
# Same files as the tag upstream-3.0.1 in this repository (plus two empty
# directories). Fetched in a current image: etch has no sha256sum and no
# current TLS, and ADD --checksum is ignored by Docker's legacy builder.
FROM alpine:3.21@sha256:bc21487101ae47172509130ee1092cc273a831968d64b617776d1f69c81e42ab AS fetch
RUN wget -q -O /TISEAN_3.0.1.tar.gz https://www.pks.mpg.de/tisean/TISEAN_3.0.1.tar.gz \
 && echo "cd6662505a2e411218f5d34ccb8bf206a6148b6c79b1cc8e4fa4dc11dfd00534  /TISEAN_3.0.1.tar.gz" | sha256sum -c -

# Debian 4.0 "etch", from Debian's archive of end-of-life releases
FROM debian/eol:etch@sha256:9fb6015b4c3f348fdfae6f6e7b22e5bf6f64de9cdcd45ed4c388300c48a47453 AS build

# Only the release itself: its packages are still signed with a valid key.
# (The security archive's key expired in 2012, so it is left out.)
RUN echo 'deb http://archive.debian.org/debian etch main' > /etc/apt/sources.list \
 && apt-get update \
 && apt-get install -y gcc g77 make libc6-dev \
 && rm -rf /var/lib/apt/lists/*

# The original release, fetched and checked in the stage above
COPY --from=fetch /TISEAN_3.0.1.tar.gz /src/TISEAN_3.0.1.tar.gz

# Static linking, so the programs need nothing from 2007 at run time.
# make -k and "|| true": as in 2007, a program that fails to build is skipped
# rather than stopping the build (with these compilers all 80 build).
RUN cd /src && tar xzf TISEAN_3.0.1.tar.gz && cd Tisean_3.0.1 \
 && CC=gcc FC=g77 CFLAGS='-O2 -static' FFLAGS=-O LDFLAGS=-static ./configure --prefix=/opt/tisean \
 && mkdir -p /opt/tisean/bin \
 && (make -k || true) && (make -k install || true) \
 && mkdir -p /opt/tisean/share \
 && cp COPYING /opt/tisean/share/COPYING \
 && ls /opt/tisean/bin | wc -l > /opt/tisean/share/program-count

FROM scratch
LABEL org.opencontainers.image.title="TISEAN 3.0.1 (2007 build)" \
      org.opencontainers.image.description="Historical artifact: TISEAN 3.0.1 built with gcc 4.1 and g77 3.4 (Debian etch). Not to be used for navigation." \
      org.opencontainers.image.licenses="GPL-2.0-or-later"
COPY --from=build /opt/tisean/bin/ /bin/
COPY --from=build /opt/tisean/share/ /share/tisean/
COPY --from=build /src/TISEAN_3.0.1.tar.gz /share/tisean/source/TISEAN_3.0.1.tar.gz
ENV PATH=/bin
USER 65534:65534
WORKDIR /work
