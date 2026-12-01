import argparse
import json

from . import matches, validate_filter, validate_topic


def main(argv=None):
    parser = argparse.ArgumentParser(description="Validate and match MQTT topic filters offline")
    commands = parser.add_subparsers(dest="command", required=True)
    validate = commands.add_parser("validate")
    validate.add_argument("value")
    validate.add_argument("--filter", action="store_true", dest="is_filter")
    match = commands.add_parser("match")
    match.add_argument("filter")
    match.add_argument("topics", nargs="+")
    args = parser.parse_args(argv)
    try:
        if args.command == "validate":
            (validate_filter if args.is_filter else validate_topic)(args.value)
            print(json.dumps({"valid": True, "value": args.value}))
        else:
            results = [{"topic": topic, "matches": matches(args.filter, topic)} for topic in args.topics]
            print(json.dumps(results, ensure_ascii=False, indent=2))
    except (ValueError, TypeError) as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
