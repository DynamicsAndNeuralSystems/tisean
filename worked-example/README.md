# Worked example: the correlation dimension of the Hénon map

A short, complete analysis with a known answer, to check that an installation of TISEAN gives the same numbers as everyone else's.

```sh
worked-example/run.sh ~/.local/bin          # installed programs
worked-example/run.sh source_c source_f     # or a source tree after make
```

It prints

```
correlation dimension D2 = 1.20 (the Henon map: about 1.21)
correlation sums match the reference output: this installation reproduces the example
```

and exits with status 0, or says where the output differs and exits with status 1.

## What it does

```sh
henon -l10000 -V0 -o henon.dat          # 10000 points of the Hénon map
d2 -d1 -M1,4 -t20 -V0 henon.dat         # correlation sums, embedding dimensions 1 to 4
av-d2 -a2 -V0 henon.dat.d2 > henon.av   # local slopes of the correlation sums, smoothed
```

`henon` iterates the Hénon map, x' = 1 - 1.4x² + 0.3y, y' = x, from a fixed starting point, so its output is the same everywhere.
`d2` computes the correlation sum C(ε), the fraction of pairs of delay vectors closer than ε, for embedding dimensions 1 to 4, leaving out pairs closer than 20 steps in time (`-t20`).
`av-d2` smooths the local slopes d log C / d log ε.
Where the slopes level off, for embedding dimension 2 and up and length scales from about 0.003 to 0.03, their value is the correlation dimension D2.
The script averages them there and gets 1.20; the accepted value for the Hénon map is about 1.21 (P. Grassberger and I. Procaccia, *Measuring the strangeness of strange attractors*, Physica D **9**, 189 (1983)).

To see the plateau yourself, plot the columns of `henon.av` (length scale, slope) on a logarithmic length axis, one curve per block.

## The check

`expected/henon.dat.d2` is the output of `d2` above.
The script compares every number in its own `henon.dat.d2` with it, to a relative tolerance of 1e-5.
The current programs and the original 3.0.1 programs from the 2007 build (`docker/tisean-2007`) both match it.
