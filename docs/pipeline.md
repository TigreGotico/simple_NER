# Pipelines and custom rules

<!-- agent-hint
covers: how to combine annotators, process batches, cache and show results, use the command line, and add your own rules
source: simple_NER/pipeline.py, simple_NER/rules/, simple_NER/utils/, simple_NER/cli.py
generated: no
verify: python -c 'import re,subprocess as s,sys;b=re.findall(r"```python\n((?:(?!```).)*?)```\n\n```text\n(.*?)```",open(sys.argv[1]).read(),re.S);sys.exit(not b or any(s.run([sys.executable,"-c",k],capture_output=True,text=True).stdout.split(chr(10))[-o.count(chr(10))-1:]!=o.split(chr(10)) for k,o in b))' docs/pipeline.md
see: opm.md
-->

This page shows how to run several annotators together and how to add entities of your own.

## Example

```python
from simple_NER import Entity, SimpleNER
from simple_NER.annotators.ahocorasick_wrapper import AhocorasickAnnotatorWrapper
from simple_NER.annotators.base import BaseAnnotator
from simple_NER.annotators.factory import create_pipeline, register_annotator
from simple_NER.rules import RuleNER
from simple_NER.rules.rx import RegexNER
from ahocorasick_ner.datasets import ProgrammingLanguageNER


class TicketAnnotator(BaseAnnotator):
    def annotate(self, text):
        for word in text.split():
            if word.startswith("T-"):
                yield Entity(word, "ticket", source_text=text)


register_annotator("ticket", TicketAnnotator)
pipe = create_pipeline(["ticket", "email"])
pipe.add_annotator(AhocorasickAnnotatorWrapper(ProgrammingLanguageNER(), min_word_len=2))
print(pipe.process("T-12 is a Python bug, mail a@b.io"))

rules = RuleNER()
rules.add_rule("name", "my name is {person}")
print(list(rules.extract_entities("my name is jarbas")))

regex = RegexNER()
regex.add_rule("code", r"[A-Z]{2}[0-9]{3}")
print(list(regex.extract_entities("ref AB123")))

words = SimpleNER()
words.add_entity_examples("person", ["Kevin"])
print(words.in_place_annotation("where is Kevin"))
print(words.is_match("where is Kevin", "person"))
```

```text
[ticket:T-12, email:a@b.io, programming_language:Python]
[person:jarbas]
[code:AB123]
where is Kevin(person)
True
```

## Pipeline

`create_pipeline(names, dedup_strategy="keep_all", **arguments)` returns a `NERPipeline`.
It gives the same arguments to each annotator, so `lang` raises `TypeError` with an annotator that does not take it.
It skips a name that it does not know, with a warning. It raises `ValueError` when no name is valid.

| Method | What it does |
| :--- | :--- |
| `process(text)` | Returns the list of entities. |
| `process_generator(text)` | Yields the entities one at a time, without overlap removal. |
| `add_annotator(annotator)`, `remove_annotator(name)` | Changes the list. |

| `dedup_strategy` | Result |
| :--- | :--- |
| `keep_all` | All entities. |
| any of `keep_longest`, `keep_higher_confidence`, `keep_first` | Of overlapping spans, the longest one. Between equal lengths, the highest confidence, then the first annotator in the list. |

The three strategies that remove overlaps give the same result. Set the strategy in the constructor or with `pipe.dedup_strategy = "keep_longest"`.
The span comes from `start` and `end` in `data`, or from `spans` when `data` has none. For `locations`, `lookup` and the dictionary wrapper below, `end` is the index of the last character.
For the other annotators, it is the index after it. So a location loses against a name on the same words, whatever the confidence.

`AsyncNERPipeline`, in the same module, adds `process_async(text)` and `process_batch_async(texts, max_concurrency=10)`.
The annotators run one after another on the event loop.

## Entity

An `Entity` has `value`, `entity_type`, `confidence`, `source_text`, `data`, `rules`, `spans` and `as_json()`.
Each key of `data` is also an attribute. `spans` holds the character positions of `value` in the source text.

## Batches, cache and display

```python
from tempfile import TemporaryDirectory
from simple_NER.annotators.factory import create_pipeline
from simple_NER.utils.batch import BatchProcessor
from simple_NER.utils.cache import FileCache, LRUCache
from simple_NER.utils.visualization import visualize_entities_json

pipe = create_pipeline(["email"])
texts = ["write to a@b.io", "no address here"]
results = BatchProcessor(pipe, batch_size=100).process_batch(texts)
print(results)

with TemporaryDirectory() as folder:
    for cache in (LRUCache(max_size=100), FileCache(cache_dir=folder)):
        cache.set(texts[0], results[0])
        print(cache.get(texts[0]), cache.get("other text"))

print(list(visualize_entities_json(results[0])["by_type"]))
```

```text
[[email:a@b.io], []]
[email:a@b.io] None
[email:a@b.io] None
['email']
```

| Module | What it has |
| :--- | :--- |
| `simple_NER.utils.batch` | `BatchProcessor` runs a pipeline on a list or a generator of texts. `StreamingProcessor` does it for a stream (`process_stream`) or the lines of a file (`process_file`). |
| `simple_NER.utils.cache` | `LRUCache` keeps results in memory, and `FileCache` keeps them in a folder. A pipeline does not use a cache on its own: call `get` before `process`, and `set` after it. |
| `simple_NER.utils.visualization` | Shows entities as a table (`visualize_entities_table`), as colored terminal text (`visualize_text_terminal`), as HTML (`visualize_text_html`) or as a dictionary (`visualize_entities_json`). |

`visualize_text_html` escapes only the words of the entities, not the text around them. Do not give it text that you do not trust.

## Command line

```bash
python -m simple_NER.cli -a email,url --format csv "write to a@b.io or see https://x.org"
```

The options are `-a` (names, default `email,names`), `-f` (input file), `-o` (output file), `--format` (`text`, `json`, `csv`),
`--dedup`, `--spans` and `--list-annotators`. With no text argument, the tool reads standard input.

## Dictionaries from datasets

`AhocorasickAnnotatorWrapper(ner, lang="en-us", confidence=0.9, *, min_word_len=5)` puts any
[ahocorasick-ner](https://github.com/TigreGotico/ahocorasick-ner) tagger into a pipeline. Give `confidence` and `min_word_len` by name.
That package has loaders that fill a tagger from Hugging Face datasets. They need its `datasets` extra.

---
[← Annotators](annotators.md) · [Home](index.md) · [OVOS plugin →](opm.md)
