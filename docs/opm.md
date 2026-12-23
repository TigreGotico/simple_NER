# OVOS plugin

<!-- agent-hint
covers: what the intent transformer does in OpenVoiceOS and how to configure it
source: simple_NER/opm.py, pyproject.toml
generated: no
verify: python -c 'import re,subprocess as s,sys;b=re.findall(r"```python\n((?:(?!```).)*?)```\n\n```text\n(.*?)```",open(sys.argv[1]).read(),re.S);sys.exit(not b or any(s.run([sys.executable,"-c",k],capture_output=True,text=True).stdout.split(chr(10))[-o.count(chr(10))-1:]!=o.split(chr(10)) for k,o in b))' docs/opm.md
see: annotators.md
-->

The package registers the intent transformer `simple-ner-transformer` in the `opm.transformer.intent` group, with priority 50.
It adds the entities of the utterance to the data of the matched intent.

## Example

The plugin needs `ovos-plugin-manager`.

```bash
uv pip install --prerelease=allow simple_NER ovos-plugin-manager
```

```python
from ovos_bus_client.session import Session
from ovos_plugin_manager.templates.pipeline import IntentHandlerMatch
from simple_NER.opm import SimpleNERIntentTransformer

intent = IntentHandlerMatch(match_type="a.skill:run", match_data={}, skill_id="a.skill",
                            utterance="mail bob@example.com tomorrow",
                            updated_session=Session(lang="en-US"))
plugin = SimpleNERIntentTransformer({"annotators": ["email", "temporal"]})
print(plugin.transform(intent).match_data)
```

```text
{'email': 'bob@example.com', 'date_time': 'tomorrow'}
```

## Configure it

Add the plugin to `mycroft.conf`:

```json
{
  "intent_transformers": {
    "simple-ner-transformer": {
      "annotators": ["email", "temporal", "numbers", "date"],
      "confidence_threshold": 0.5,
      "lang": "en-us"
    }
  }
}
```

| Key | Default | Effect |
| :--- | :--- | :--- |
| `annotators` | `email`, `names`, `locations`, `temporal`, `numbers` | Factory names to run. |
| `confidence_threshold` | 0.5 | Entities under this value are dropped. |
| `lang` | `en-us` | Used when the matched intent carries no session. The language of the intent session comes first. |

**Set `annotators`.** The plugin gives `lang` to each annotator. Only `email`, `temporal`, `numbers`, `date` and `lookup` accept it.
With another factory name in the list, such as `phone` or `names`, the plugin logs an error and adds nothing.
The default list holds `names` and `locations`, so it adds nothing. The plugin skips a name that the factory does not know, with a warning.

The keys in `match_data` are `email`, `person`, `location`, `date_time`, `duration`, `number`, `organization`, `url`, `phone` and `currency`.
A type with no entry in that list keeps its lower-case name. The first entity of a key stays, and a key that the intent has is not changed.

---
[← Pipelines and custom rules](pipeline.md) · [Home](index.md)
