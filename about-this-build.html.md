# About this build

This documentation was built on **2026-12-25 20:27 UTC** from commit fbe8c4e on branch main, for **ayn 0.0.14** (from pyproject.toml).

#### NOTE
Nothing suggests a mismatch: the tree was clean at the commit above, and the documented version is the one on PyPI.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | fbe8c4e78568590c85753640951fcfb08738a8b2 |
| Branch              | main                                     |
| Tags at this commit | none                                     |
| Working tree        | clean                                    |
| Remote              | https://github.com/addaix/ayn            |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | addaix/ayn                                                                    |
| Run          | 51843277540                                                                   |
| Ref          | refs/heads/main                                                               |
| Event commit | fbe8c4e78568590c85753640951fcfb08738a8b2 (in the history of the built commit) |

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

Latest release: 0.0.14, the same as the documented version.

## Reproduce

```bash
git clone https://github.com/addaix/ayn && cd ayn
git checkout fbe8c4e78568590c85753640951fcfb08738a8b2
pip install "epythet==0.2.32"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).
