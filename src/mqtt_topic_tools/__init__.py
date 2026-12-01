"""MQTT 3.1.1 topic names and filters (also usable by MQTT 5 ordinary filters)."""


def _validate_text(value: str) -> None:
    if not isinstance(value, str):
        raise TypeError("topic must be a string")
    if not value or "\x00" in value:
        raise ValueError("topic must be nonempty and cannot contain U+0000")
    try:
        encoded = value.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ValueError("topic must contain valid UTF-8 characters") from exc
    if len(encoded) > 65535:
        raise ValueError("topic exceeds the 65535-byte MQTT limit")


def validate_topic(topic: str) -> str:
    """Return a valid publish topic or raise ValueError/TypeError."""
    _validate_text(topic)
    if "+" in topic or "#" in topic:
        raise ValueError("publish topics cannot contain wildcards")
    return topic


def validate_filter(topic_filter: str) -> str:
    """Validate an ordinary filter. Shared subscription envelopes are excluded."""
    _validate_text(topic_filter)
    if topic_filter.startswith("$share/"):
        raise ValueError("shared subscriptions are outside this tool's scope")
    levels = topic_filter.split("/")
    for index, level in enumerate(levels):
        if "#" in level and (level != "#" or index != len(levels) - 1):
            raise ValueError("# must occupy the final complete level")
        if "+" in level and level != "+":
            raise ValueError("+ must occupy a complete level")
    return topic_filter


def matches(topic_filter: str, topic: str) -> bool:
    """Match an ordinary subscription filter, preserving empty levels and case."""
    validate_filter(topic_filter)
    validate_topic(topic)
    if topic.startswith("$") and topic_filter[0] in "+#":
        return False
    filters, topics = topic_filter.split("/"), topic.split("/")
    for index, level in enumerate(filters):
        if level == "#":
            return True
        if index >= len(topics) or (level != "+" and level != topics[index]):
            return False
    return len(filters) == len(topics)
