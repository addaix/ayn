# Changelog

All notable changes to this project are documented in this file.

The format is inspired by [Keep a Changelog](https://keepachangelog.com/);
each section corresponds to a git version tag (which is also the release
published to PyPI). Entries are commit subjects and PR titles, verbatim.

## [0.0.15] - 2026-12-25

- The LangServe export works, and __version__ is the installed version ([#25](https://github.com/addaix/ayn/pull/25))

## [0.0.14] - 2026-12-25

- Client addresses, Claude configuration and Quick Start that work as written ([#24](https://github.com/addaix/ayn/pull/24))

## [0.0.13] - 2026-12-23

- The exported FastAPI app accepts JSON bodies ([#23](https://github.com/addaix/ayn/pull/23))

## [0.0.12] - 2026-12-22

- A pydantic value is written by its own serializer on both encoding paths ([#21](https://github.com/addaix/ayn/issues/21)) ([#22](https://github.com/addaix/ayn/pull/22))

## [0.0.11] - 2026-12-22

- The stdlib encoder calls model_dump on pydantic models only ([#20](https://github.com/addaix/ayn/pull/20))

## [0.0.10] - 2026-12-21

- Untrack the committed __pycache__ files (.gitignore already ignores them) ([#19](https://github.com/addaix/ayn/pull/19))

## [0.0.9] - 2026-12-21

- MCP encoding nits: more Latin letters, a stricter depth test, a Mock-like object as its str() ([#16](https://github.com/addaix/ayn/pull/16))

## [0.0.8] - 2026-12-21

### Fixed

- fix(mcp): result encoding edge cases left by the review of [#12](https://github.com/addaix/ayn/issues/12) ([#14](https://github.com/addaix/ayn/pull/14))

## [0.0.7] - 2026-12-14

### Fixed

- fix(mcp): await async handlers, answer JSON, keep tool names valid ([#12](https://github.com/addaix/ayn/pull/12))

## [0.0.2] - 2026-05-18

- ci: migrate old CI to uv (wads-migrate setup-to-pyproject + ci-to-uv); drop legacy setup.cfg/setup.py
- CI
- Add CI workflow and .gitignore file for project setup
- bunch of stuff
- Initial commit

### Fixed

- fix(ci): exclude misc/ from pytest collection
