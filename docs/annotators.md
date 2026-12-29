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
| `lookup`, `wordlist` | `LookUpNER` | names of the built-in lists, and your labels | `lang`, `case_sensitive`, `confidence`, `label_confidence` | `source`, `language`, `start`, `end` |

`list_available_annotators()` prints the names. The names `datetime` and `duration` make the same object as `temporal`.
The modules also export `DateTimeNER` and `TimedeltaNER` for `TemporalNER`, and `CitiesNER` for `LocationNER`.

## Defaults and limits

- `include_cities` is `True` and `strict_mode` is `True`. With `strict_mode`, the organization patterns cover company and school names, not hospitals.
- `organization` ignores letter case, so a match can start before the name, such as `work at Acme Corp`.
- `names` is a capital-letter heuristic. It also returns places, and it uses the English stopword list.
  A single capital word at the start of a sentence gets confidence 0.55, under the default threshold of 0.65.
- `temporal` reads the first date expression and the first duration that `chronologia` finds.
  It drops a result without a time keyword or an ordinal, such as `2025-06-01`. Use `date` for that.
  The date of "until friday" is the friday. The date of a part of the day is its middle: "tomorrow morning" is 09:00 in English.
  "tonight" said after that middle gives the anchor.
  `chronologia` writes the `spoken` field. In a language without a writer the entity has no such field.
- Without `anchor_date`, `temporal` counts from the time when you make the annotator.
- `numbers` does not return digits.
- `currency` can cut a written name short: it returns `20 eur` for `20 euros`.
- `lookup` starts with the word lists of its language, the `.entity` files in `simple_NER/res/<lang>/`. The label is the file name, such as `color` or `animal`.
  `loaded_types` lists the labels. Change them with `add_wordlist(label, words)`, `add_word(label, word)` and `remove_wordlist(label)`.
- `locations` compares with case, so it does not find `lisbon`. `lowercase=True` does not change that. It only lowers the confidence to 0.75.
- `label_confidence` of `locations` and `lookup` is a dictionary of label and confidence, such as `{"City": 0.6}`. Other labels keep `confidence`.

## Languages

Only `temporal`, `numbers`, `date`, `lookup` and `email` accept `lang`. The default is `en-us`.
`phone`, `currency` and `organization` read the pattern files of the English folder in `simple_NER/locale/`,
and their constructors give no way to select another folder. Some annotators read more than English with their defaults:

```python
from simple_NER.annotators.factory import get_annotator

def show(name, text, **arguments):
    print([e.value for e in get_annotator(name, **arguments).extract_entities(text)])

show("lookup", "der Hund ist blau", lang="de-DE")
show("date", "12 mars 1990, 5 maio 2001")
show("date", "12 März 1990, 5 maio 2001", lang="de-DE")
show("currency", "paguei 5 libras")
show("organization", "Siemens GmbH")
show("hashtag", "#тег #标签")
```

```text
['Hund', 'blau']
['12 mars 1990', '5 maio 2001']
['12 März 1990']
['5 libras']
['Siemens GmbH']
['#тег', '#标签']
```

- `date` with exactly `en-us`, the default, knows the month names of English, Spanish, French, German, Portuguese, Italian and Dutch.
  Any other `lang`, `en-US` included, reads only the names in `simple_NER/locale/<lang>/date_months.txt`.
  For a `lang` outside these seven languages, a month name that is not in `DateAnnotator.MONTHS`, such as the Polish `marca`, raises `TypeError`.
- `currency` knows some written currency names of the same languages, such as `libras`.
- `organization` knows company forms and school words of several languages, such as `GmbH` and `Universidade`.
  The marker must be the last word: it finds `Nova Universidade`, but not `Universidade de Lisboa`. It does not find forms with dots, such as `S.A.`.
- `hashtag` accepts the letters of any script.

## Pattern files

The folder `simple_NER/locale/` has one folder for each base language code. A `lang` of `pt-BR` reads `pt`.
The functions of `simple_NER.utils.locale` read the files:

| File | Content | Function |
| :--- | :--- | :--- |
| `<name>.rx` | One regular expression on each line. | `load_rx(name, lang)` |
| `<name>.intent` | One template on each line, such as `{amount} euros`. | `load_intents(name, lang)` |
| `<name>.txt` | One word on each line. | `load_wordlist(name, lang)` |

```python
from simple_NER.utils.locale import intent_to_regex, load_intents, load_rx, load_wordlist

print(len(load_rx("phone", "pt-BR")))
print(load_wordlist("date_months", "pt-PT")[:3])
print(load_intents("currency", "pt")[0].search("custa 5 euros").groupdict())
print(intent_to_regex("send {amount} to {name} now").search("send 50 euros to Alice now").groupdict())
```

```text
2
['janeiro', 'fevereiro', 'março']
{'amount': 'custa 5'}
{'amount': '50 euros', 'name': 'Alice'}
```

`intent_to_regex(template)` turns one template into a regular expression with a named group for each `{name}`.
A group at the start of a template also takes the words before the amount, as in `custa 5`. A group at the end holds one character.
Empty lines and lines that start with `#` are skipped. An expression that does not compile is skipped with no message.
When the language has no such file, the function reads the English one. When English has none, it returns an empty list.

To add a language:

1. Make `simple_NER/locale/<lang>/` in a clone of the repository, with the base code of the language.
2. Add the files that differ from English, such as `date_months.txt`.
3. For `date`, add each month name to `DateAnnotator.MONTHS` too, because the number of the month comes from there.
4. For `lookup`, add `.entity` files to `simple_NER/res/<lang>/`, one word on each line.
5. Give `lang` to the annotator. In your own annotator, `self._load_rx(name)` and `self._load_intents(name)` of `BaseAnnotator` read the files for its `lang`.

---
[Home](index.md) · [Pipelines and custom rules →](pipeline.md)
