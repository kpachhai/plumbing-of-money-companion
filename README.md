# The Plumbing of Money: companion code

Every runnable file from [The Plumbing of Money](https://the-plumbing-of-money-course.netlify.app),
a free course on how money actually moves. Starters to fill in, solutions to check
yourself against, and the small double-entry library the whole course is built on.

This repository is generated from the course repository and is safe to fork. The
lessons themselves live with the course and are licensed separately; everything
here is MIT.

## Layout

```
miniledger/                     the two-tier double-entry library, built in module 1
module-00-orientation/
  code/                         starters, with `# TODO(you)` where the work is
  solutions/                    the completed versions
module-01-money-at-rest/
...
module-07-frontier/
```

Each exercise is a single file that runs on its own and asserts what the lesson
claims. A starter stops at its `# TODO(you)` marker with a `NotImplementedError`;
the matching solution runs clean and prints what it measured.

## Running them

Python 3.11 or newer. Most files need nothing but the standard library:

```bash
python3 module-07-frontier/solutions/htlc_dvp.py
```

A handful of exercises plot or use arrays, and need two packages:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install numpy matplotlib
```

Run a starter from anywhere; the files locate `miniledger/` relative to
themselves, so the working directory does not matter.

## What is worth reading even without the course

- `miniledger/` is a complete double-entry ledger in about 300 lines, with a
  two-tier bank model on top. Every posting must balance and the sheet is
  re-checked after each one.
- `module-07-frontier/solutions/htlc_dvp.py` settles a trade across two ledgers
  that cannot see each other, and proves the end state is both-or-neither.
- `module-06-tokenised-money/solutions/stress_harness.py` builds a stablecoin
  issuer and runs six seeded scenarios through it.

## Licence

MIT. See `LICENSE`. The course's lesson text and figures are not in this
repository and carry a different licence.
