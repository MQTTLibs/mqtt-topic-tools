# MQTT Topic Tools

Validate publish topics and ordinary subscription filters, then check which topics
match a filter. Pure Python, no dependencies, no broker required. Python 3.10+.

```bash
python -m pip install .
mqtt-topics validate 'factory/+/temperature' --filter
mqtt-topics match 'factory/+/temperature' factory/line1/temperature factory/line1/humidity
```

The match command prints one JSON result per input topic. A nonmatch is a valid
result and exits 0; malformed input exits 2. This makes batch inspection predictable.

```python
from mqtt_topic_tools import matches, validate_topic

assert matches('factory/+/temperature', 'factory/line1/temperature')
assert matches('factory/#', 'factory')
assert not matches('#', '$SYS/broker/uptime')
validate_topic('factory/line1/temperature')  # raises ValueError on invalid input
```

Rules follow [MQTT 3.1.1 section 4.7](https://docs.oasis-open.org/mqtt/mqtt/v3.1.1/os/mqtt-v3.1.1-os.html):
`+` consumes exactly one level (including an empty level); a final `#` consumes zero
or more levels. A leading wildcard does not match a topic beginning with `$`.
Topics preserve case, whitespace, empty levels and Unicode representation. Strings
must be nonempty, contain no NUL or surrogate, and fit in 65,535 UTF-8 bytes.
Control characters/noncharacters discouraged by the specification are not rejected.

Scope: ordinary MQTT 3.1.1/5 topic filters. MQTT 5 shared subscription envelopes
(`$share/group/filter`), topic aliases and broker ACL policies are not supported.
This is a local validation helper, not a broker authorization engine.

## Development

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
```

## Türkçe

Broker açmadan MQTT topic ve abonelik filtrelerini doğrular, eşleşmeleri JSON olarak
gösterir. `+`, `#`, boş seviyeler ve `$SYS` davranışları test kapsamındadır.
Hata düzeltmelerinde beklenen davranışı gösteren bir test ekleyebilirsiniz. MIT lisanslıdır.
