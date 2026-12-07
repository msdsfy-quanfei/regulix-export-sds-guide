"""Regulix UN GHS & Export SDS Compliance Validation Utilities (https://51ghs.com/)."""
from .validator import (
    SIGNAL_WORDS,
    STATUTORY_PHRASES,
    lookup_multilingual_phrase,
    resolve_signal_word,
    validate_cas_checksum,
    validate_hp_code,
    validate_un_number,
)

__version__ = "2026.12.0"
__all__ = [
    "SIGNAL_WORDS",
    "STATUTORY_PHRASES",
    "lookup_multilingual_phrase",
    "resolve_signal_word",
    "validate_cas_checksum",
    "validate_hp_code",
    "validate_un_number",
]
