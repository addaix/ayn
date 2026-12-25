# About this build

This documentation was built on **2026-12-25 20:08 UTC** from commit d7ad143 on branch main, for **ayn 0.0.13** (from pyproject.toml).

#### WARNING
The documentation and the package may be misaligned:

- The documented version (0.0.13) is behind the latest release on PyPI (0.0.14): `pip install ayn` gives newer code than these docs describe.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | d7ad143990e21c1de5937ee5a003d3087f728f8f |
| Branch              | main                                     |
| Tags at this commit | none                                     |
| Working tree        | clean                                    |
| Remote              | https://github.com/addaix/ayn            |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | addaix/ayn                                                                    |
| Run          | 51841076769                                                                   |
| Ref          | refs/heads/main                                                               |
| Event commit | d7ad143990e21c1de5937ee5a003d3087f728f8f (in the history of the built commit) |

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
| accent        | #814900                   |
| api_generator | autosummary               |
| ignore        | tests/, scrap/, examples/ |
| agent_outputs | true                      |
| aggregates    | md                        |
| ai_artifacts  | true                      |

## Package on PyPI

Latest release: 0.0.14, newer than the documented version (0.0.13).

## Reproduce

```bash
git clone https://github.com/addaix/ayn && cd ayn
git checkout d7ad143990e21c1de5937ee5a003d3087f728f8f
pip install "epythet==0.2.32"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).
