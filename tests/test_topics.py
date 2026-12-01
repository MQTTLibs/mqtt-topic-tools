import unittest
from mqtt_topic_tools import matches, validate_filter, validate_topic


class TopicTests(unittest.TestCase):
    def test_matching_boundaries(self):
        cases = [
            ("a/#", "a", True), ("a/#", "a/", True),
            ("a/+", "a", False), ("a/+", "a/", True),
            ("+/+", "/", True), ("#", "$SYS/load", False),
            ("+/load", "$SYS/load", False), ("$SYS/#", "$SYS/load", True),
            ("a/b", "a/b/c", False), ("a/+", "a/b/c", False),
            ("a/b", "A/b", False), ("a/+/c", "a//c", True),
            ("/a", "a", False), ("#", "/", True),
        ]
        for topic_filter, topic, expected in cases:
            with self.subTest(filter=topic_filter, topic=topic):
                self.assertEqual(matches(topic_filter, topic), expected)

    def test_invalid_filters(self):
        for value in ("", "a#", "a/#/b", "a/b+", "a/++", "\x00", "$share/g/#", "\ud800"):
            with self.subTest(value=repr(value)), self.assertRaises(ValueError):
                validate_filter(value)

    def test_invalid_topics(self):
        for value in ("", "a/+", "a/#", "a\x00b", "\udfff", "é" * 32768):
            with self.subTest(value=repr(value)[:30]), self.assertRaises(ValueError):
                validate_topic(value)

    def test_byte_limit(self):
        self.assertEqual(validate_topic("a" * 65535), "a" * 65535)
        self.assertEqual(validate_topic("é" * 32767 + "a"), "é" * 32767 + "a")

    def test_no_normalization(self):
        self.assertFalse(matches("café", "cafe\u0301"))
        self.assertTrue(matches(" a ", " a "))

    def test_type_error(self):
        with self.assertRaises(TypeError):
            validate_topic(None)
