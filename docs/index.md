# simple_NER documentation

<!-- agent-hint
covers: a first run, the reading order of the docs and one line for each page
source: docs/
generated: no
verify: diff <(ls docs/*.md | grep -v index.md | xargs -n1 basename | sort) <(grep -o '([a-z0-9-]*\.md)' docs/index.md | tr -d '()' | sort -u) && python -c 'import re,subprocess as s,sys;b=re.findall(r"```python\n((?:(?!```).)*?)```\n\n```text\n(.*?)```",open(sys.argv[1]).read(),re.S);sys.exit(not b or any(s.run([sys.executable,"-c",k],capture_output=True,text=True).stdout.split(chr(10))[-o.count(chr(10))-1:]!=o.split(chr(10)) for k,o in b))' docs/index.md
see: ../readme.md
-->

simple_NER extracts entities from a text with rules, word lists and parsers.

## Quickstart

```bash
uv pip install --prerelease=allow simple_NER
```

```python
from simple_NER.annotators.factory import get_annotator

for entity in get_annotator("email").extract_entities("write to info@example.com"):
    print(entity.entity_type, entity.value, entity.spans)
```

```text
email info@example.com [(9, 25)]
```

## Pages

| Page | What you get there |
| :--- | :--- |
| [Annotators](annotators.md) | Each annotator, its arguments, its data fields and its limits. |
| [Pipelines and custom rules](pipeline.md) | Overlap strategies, the command line, rules, word lists and your own annotator. |
| [OVOS plugin](opm.md) | The intent transformer for OpenVoiceOS. |
