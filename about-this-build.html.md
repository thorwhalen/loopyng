# About this build

This documentation was built on **2026-12-24 05:18 UTC** from commit 2be0e34 on branch main, for **loopyng 0.2.6** (from pyproject.toml).

#### NOTE
Nothing suggests a mismatch: the tree was clean at the commit above, and the documented version is the one on PyPI.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | 2be0e34d1e995b2a99e8e0aca1384313ce78cc2f |
| Branch              | main                                     |
| Tags at this commit | 0.2.6                                    |
| Working tree        | clean                                    |
| Remote              | https://github.com/thorwhalen/loopyng    |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | thorwhalen/loopyng                                                            |
| Run          | 51516055042                                                                   |
| Ref          | refs/heads/main                                                               |
| Event commit | e9f1b02521003f76f009edc3571df89ed38a04a7 (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.32  |
| Sphinx   | 9.1.1   |
| docutils | 0.22.4  |
| Python   | 3.12.16 |

## Configuration as resolved

|               |                           |
|---------------|---------------------------|
| theme         | auto (Sphinx theme furo)  |
| accent        | #006194                   |
| api_generator | autosummary               |
| ignore        | tests/, scrap/, examples/ |
| agent_outputs | true                      |
| aggregates    | md                        |
| ai_artifacts  | true                      |

## Package on PyPI

Latest release: 0.2.6, the same as the documented version.

## Reproduce

```bash
git clone https://github.com/thorwhalen/loopyng && cd loopyng
git checkout 2be0e34d1e995b2a99e8e0aca1384313ce78cc2f
pip install "epythet==0.2.32"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).
