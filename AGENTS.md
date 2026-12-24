# simple_NER

Rule-based named entity recognition with a factory of annotators, pipelines and an OVOS intent transformer.

## Map

| Path | Content |
| :--- | :--- |
| `simple_NER/__init__.py` | `Entity` and `SimpleNER`. |
| `simple_NER/annotators/` | Annotators and the factory. |
| `simple_NER/pipeline.py` | `NERPipeline` and `AsyncNERPipeline`. |
| `simple_NER/rules/` | `RuleNER` and `RegexNER`. |
| `simple_NER/opm.py` | OVOS intent transformer. |
| `simple_NER/locale/`, `simple_NER/res/` | Pattern files and word lists. |
| `test/` | Pytest tests. |

## Setup and test

```bash
uv venv
uv pip install --prerelease=allow -e ".[test]"
.venv/bin/pytest test
```

## Rules

- Branch from `dev` and open the pull request against `dev`.
- Do not edit `simple_NER/version.py` or `CHANGELOG.md`.
- The root readme file is `readme.md`. `pyproject.toml` and `MANIFEST.in` name it.
- Each `python` block in the docs that a `text` block follows is run by the `verify` command of its page.
