# Fastest Run-Length Decoder in Python 3.13

[![make.fun · u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/15315980484c-lgtm/rle-decoder-makefun/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/15315980484c-lgtm/rle-decoder-makefun/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)

A run-length decoder built for speed in pure Python 3.13 (standard library
only). Each run reads the single `/input/<id>.in` file — one line of
letter/count pairs such as `a3b1c12`, up to 100,000 pairs decoding to up to
1,000,000 letters — and writes the decoded string plus a single LF to
`/output/<id>.out`, byte exact.

## Approach

No `re` import and no Python-level per-character loop. The hot path is
entirely C-implemented primitives:

- `bytes.translate` maps every letter to a space, so `bytes.split()` yields
  the count tokens and `map(int, ...)` parses them in C.
- A second `bytes.translate` deletes digits and the trailing LF, leaving
  just the letters in order.
- `map(mul, ...)` repeats each precomputed single-byte letter by its count,
  and one `b"".join(...)` assembles the output.

On a synthetic worst case (100k pairs, ~1M decoded letters) this runs in
roughly 35 ms locally, about 20% faster than a tight digit-by-digit
Python loop, and it also wins on small inputs and large-count inputs.

## Run

```sh
python3 -P -s main.py            # grader mode: /input/<id>.in -> /output/<id>.out
python3 main.py in.txt out.txt   # local mode: explicit paths (testing only)
```

If `/input` is missing or contains no `.in` file, the program exits 0
without writing anything.

## Test

```sh
python3 main.test.py
```

The suite (12 tests) covers basic and adjacent-letter pairs, multi-digit
counts, empty input, the full alphabet, a 100k-pair case checked against a
naive decoder, end-to-end argv mode including output file mode `0644`, and
graceful exit when `/input` is missing or empty.

## License

MIT — see [LICENSE](LICENSE).
