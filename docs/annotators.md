# Annotators

<!-- agent-hint
covers: which annotators exist, what each one finds, its arguments and its limits
source: simple_NER/annotators/
generated: no
verify: python -c 'import re,subprocess as s,sys;b=re.findall(r"```python\n((?:(?!```).)*?)```\n\n```text\n(.*?)```",open(sys.argv[1]).read(),re.S);sys.exit(not b or any(s.run([sys.executable,"-c",k],capture_output=True,text=True).stdout.split(chr(10))[-o.count(chr(10))-1:]!=o.split(chr(10)) for k,o in b))' docs/annotators.md
see: pipeline.md
-->

This page lists the annotators that the factory knows. `get_annotator(name, **arguments)` makes one.

## Example

```python
from datetime import datetime
from simple_NER.annotators.factory import get_annotator

def show(name, text, **arguments):
    found = get_annotator(name, **arguments).extract_entities(text)
    print(name, [(e.entity_type, e.value) for e in found])

show("locations", "I flew from Lisbon, Portugal to Berlin")
show("names", "Yesterday I met John Smith and Mary in Paris.")
show("temporal", "remind me tomorrow at 5 pm", anchor_date=datetime(2025, 1, 15))
show("numbers", "I have twenty five cats")
show("date", "born on 12 March 1990 and 2024-02-29")
show("currency", "It costs $5.50 or 20 euros")
show("organization", "I work at Acme Corp")
show("hashtag", "I like #OpenSource")
```

```text
locations [('City', 'Lisbon'), ('Country', 'Portugal'), ('City', 'Berlin')]
names [('Noun', 'John Smith'), ('Noun', 'Mary'), ('Noun', 'Paris')]
temporal [('relative_date', 'tomorrow at 5 pm')]
numbers [('written_number', 'twenty five')]
date [('date', '2024-02-29'), ('date', '12 March 1990')]
currency [('money', '$5.50'), ('money', '20 eur')]
organization [('organization', 'work at Acme Corp')]
hashtag [('hashtag', '#OpenSource')]
```

## Factory names

| Names | Class | Entity types | Arguments | Fields in `data` |
| :--- | :--- | :--- | :--- | :--- |
| `email` | `EmailAnnotator` | `email` | `confidence`, `lang` | none |
| `email_regex` | `EmailNER` | `email` | none | none |
| `url`, `urls` | `URLAnnotator` | `url` | `confidence` | `protocol`, `start`, `end` |
| `phone`, `phone_number` | `PhoneAnnotator` | `phone_number` | `confidence`, `min_length`, `require_country_code` | `digits`, `digit_count`, `type`, `has_country_code`, `start`, `end` |
| `currency`, `money` | `CurrencyAnnotator` | `money`, `currency` | `confidence` | `amount`, `currency`, `currency_symbol`, `start`, `end` |
| `locations`, `countries`, `cities` | `LocationNER` | `Country`, `Country_code`, `Capital City`, `City` | `lowercase`, `include_countries`, `include_capitals`, `include_cities`, `confidence`, `label_confidence` | `start`, `end` and the fields of the place |
| `names` | `NamesNER` | `Noun` | `confidence_threshold`, `min_word_length`, `confidence` | `pattern`, `sentence_initial` |
| `organization`, `org`, `company` | `OrganizationAnnotator` | `organization` | `confidence`, `strict_mode` | `org_type`, `start`, `end` |
| `hashtag`, `hashtags`, `tag` | `HashtagAnnotator` | `hashtag` | `confidence`, `min_length`, `max_length` | `tag`, `type`, `length`, `start`, `end` |
| `temporal`, `datetime`, `duration` | `TemporalNER` | `relative_date`, `duration` | `anchor_date`, `extract_datetime`, `extract_duration`, `confidence`, `lang` | date or duration fields and `spoken` |
| `numbers`, `written_numbers` | `NumberNER` | `written_number` | `ordinals`, `short_scale`, `case_sensitive`, `confidence`, `lang` | `number`, `start`, `end` |
| `date`, `dates` | `DateAnnotator` | `date` | `confidence`, `prefer_us_format`, `lang` | `year`, `month`, `day`, `format`, `start`, `end` |
| `lookup`, `wordlist` | `LookUpNER` | your labels | `lang`, `case_sensitive`, `confidence`, `label_confidence` | `source`, `language`, `start`, `end` |

`list_available_annotators()` prints the names. The names `datetime` and `duration` make the same object as `temporal`.
The modules also export `DateTimeNER` and `TimedeltaNER` for `TemporalNER`, and `CitiesNER` for `LocationNER`.

## Defaults and limits

- `include_cities` is `True` and `strict_mode` is `True`. With `strict_mode`, the organization patterns cover company and school names, not hospitals.
- `organization` ignores letter case, so a match can start before the name, such as `work at Acme Corp`.
- `names` is a capital-letter heuristic. It also returns places, and it uses the English stopword list.
  A single capital word at the start of a sentence gets confidence 0.55, under the default threshold of 0.65.
- `temporal` reads the first date expression and the first duration that `chronologia` finds.
  It drops a result without a time keyword or an ordinal, such as `2025-06-01`. Use `date` for that.
- Without `anchor_date`, `temporal` counts from the time when you make the annotator.
- `numbers` does not return digits.
- `currency` can cut a written name short: it returns `20 eur` for `20 euros`.
- `lookup` starts with no words. Add them with `add_wordlist(label, words)` or `add_word(label, word)`.

## Languages

Only `temporal`, `numbers`, `date`, `lookup` and `email` accept `lang`. The default is `en-us`.
`phone`, `currency` and `organization` read the pattern files of the English folder in `simple_NER/locale/`.
The other folders there are not reachable through the constructor.

---
[Home](index.md) · [Pipelines and custom rules →](pipeline.md)
