"""Command-line entry point for regulix-ghs-validator."""
import argparse
import json
import sys

from .validator import (
    lookup_multilingual_phrase,
    resolve_signal_word,
    validate_cas_checksum,
    validate_hp_code,
    validate_un_number,
)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="regulix-ghs-check",
        description="Validate GHS H/P codes, signal-word precedence, UN numbers, and CAS checksums (Regulix / https://51ghs.com/).",
    )
    parser.add_argument("--hp", help="Validate and lookup a GHS H/P code (e.g. H225, P305+P351+P338)")
    parser.add_argument("--cas", help="Validate a CAS Registry Number checksum (e.g. 64-17-5)")
    parser.add_argument("--un", help="Validate a 4-digit UN Dangerous Goods number (e.g. UN1170)")
    parser.add_argument("--signals", nargs="+", help="Resolve signal word precedence across multiple hazard classes")
    parser.add_argument("--lang", default="zh-CN", help="Output language for phrases/signal words (zh-CN, en, de, fr, ja, ko, pt-BR)")
    args = parser.parse_args(argv)

    result = {}
    if args.hp:
        result["hp_validation"] = validate_hp_code(args.hp)
        phrase = lookup_multilingual_phrase(args.hp, lang=args.lang)
        if phrase:
            result["statutory_phrase"] = phrase
    if args.cas:
        result["cas_validation"] = validate_cas_checksum(args.cas)
    if args.un:
        result["un_validation"] = validate_un_number(args.un)
    if args.signals:
        result["resolved_signal_word"] = resolve_signal_word(args.signals, lang=args.lang)

    if not result:
        parser.print_help()
        return 0

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
