import unittest
from regulix_ghs_validator import (
    lookup_multilingual_phrase,
    resolve_signal_word,
    validate_cas_checksum,
    validate_hp_code,
    validate_un_number,
)


class ValidatorTests(unittest.TestCase):
    def test_hp_codes(self):
        r1 = validate_hp_code("h225")
        self.assertTrue(r1["valid"])
        self.assertEqual(r1["normalized"], "H225")
        self.assertEqual(r1["groups"], ["physical"])

        r2 = validate_hp_code("P305 + P351 + P338")
        self.assertTrue(r2["valid"])
        self.assertTrue(r2["is_combined"])
        self.assertEqual(r2["normalized"], "P305+P351+P338")

        self.assertFalse(validate_hp_code("H225+P210")["valid"])
        self.assertFalse(validate_hp_code("H999")["valid"])

    def test_signal_word_precedence(self):
        self.assertEqual(resolve_signal_word(["警告", "危险"], lang="zh-CN"), "危险")
        self.assertEqual(resolve_signal_word(["Warning", "Danger"], lang="de"), "Gefahr")
        self.assertEqual(resolve_signal_word(["Warning"], lang="pt-BR"), "Atenção")
        self.assertIsNone(resolve_signal_word([]))

    def test_cas_checksum(self):
        self.assertTrue(validate_cas_checksum("64-17-5")["valid"])
        self.assertTrue(validate_cas_checksum("67-64-1")["valid"])
        self.assertFalse(validate_cas_checksum("64-17-6")["valid"])

    def test_un_number(self):
        self.assertEqual(validate_un_number("un 1170")["normalized"], "UN1170")
        self.assertFalse(validate_un_number("UN0000")["valid"])

    def test_multilingual_lookup(self):
        ja = lookup_multilingual_phrase("H314", lang="ja")
        self.assertEqual(ja["text"], "重篤な皮膚の薬傷及び眼の損傷")


if __name__ == "__main__":
    unittest.main()
