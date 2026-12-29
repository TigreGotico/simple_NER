# simple_NER

<!-- agent-hint
covers: what the library does, how to install it and a first run
source: simple_NER/annotators/factory.py, pyproject.toml
generated: no
verify: python -c 'import re,subprocess as s,sys;b=re.findall(r"```python\n((?:(?!```).)*?)```\n\n```text\n(.*?)```",open(sys.argv[1]).read(),re.S);sys.exit(not b or any(s.run([sys.executable,"-c",k],capture_output=True,text=True).stdout.split(chr(10))[-o.count(chr(10))-1:]!=o.split(chr(10)) for k,o in b))' readme.md
see: docs/index.md
-->

simple_NER finds entities such as e-mail addresses, phone numbers, amounts, places and times in a text.
It uses rules, word lists and parsers, not a trained model. Each kind of entity has its own annotator, and a pipeline runs several of them.

## Install

simple_NER needs Python 3.11 or a later version.

```bash
uv pip install --prerelease=allow simple_NER
```

## Quickstart

```python
from simple_NER.annotators.factory import create_pipeline

pipe = create_pipeline(["email", "phone", "url", "currency"])
text = "Call +1-800-555-0100, mail info@example.com or pay $5.50 at https://example.com"
for entity in pipe.process(text):
    print(entity.entity_type, "|", entity.value, "|", entity.confidence)
```

```text
email | info@example.com | 1.0
phone_number | +1-800-555-0100 | 0.85
url | https://example.com | 0.95
money | $5.50 | 0.9
```

The factory also prints log lines when you import it. The output above leaves them out.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Annotators](docs/annotators.md) | Each annotator, its arguments, its data fields and its limits. |
| [Pipelines and custom rules](docs/pipeline.md) | Overlap strategies, the command line, rules, word lists and your own annotator. |
| [OVOS plugin](docs/opm.md) | The intent transformer for OpenVoiceOS. |

The `examples/` folder holds scripts. Some of them import modules that the package does not have.

## License

MIT, as declared in `pyproject.toml`.
