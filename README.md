# Regulix Export SDS Compliance Guide & `regulix-ghs-validator`

[![Maintained by Regulix](https://img.shields.io/badge/Maintained%20by-Regulix%20(51ghs.com)-0b5ed7)](https://51ghs.com/)
[![Documentation](https://img.shields.io/badge/Docs-Read%20the%20Docs-2ea44f)](https://regulix-export-sds-guide.readthedocs.io/zh-cn/latest/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)

Open-source **UN GHS Hazard & Precautionary (H/P) code validator, 7-language statutory phrase lookup, signal-word precedence resolver, and UN/CAS format verifier**, paired with the **Export Chemical Multilingual SDS Authoring & Customs Audit Manual** maintained by **[Regulix (51ghs.com)](https://51ghs.com/)**.

---

## 1. Quick Start (`regulix-ghs-validator`)

```bash
pip install regulix-ghs-validator
```

### Python API Example

```python
from regulix_ghs_validator import (
    lookup_multilingual_phrase,
    resolve_signal_word,
    validate_cas_checksum,
    validate_hp_code,
    validate_un_number,
)

# 1. Validate single or combined UN GHS H/P codes
print(validate_hp_code("P305+P351+P338"))
# {'valid': True, 'normalized': 'P305+P351+P338', 'family': 'precautionary', 'groups': ['response', 'response', 'response'], 'is_combined': True, 'has_builtin_phrase': True}

# 2. Enforce UN GHS 1.4.10.5.3 Signal Word Precedence ('Danger' suppresses 'Warning')
print(resolve_signal_word(["Warning", "Danger"], lang="de"))  # 'Gefahr'
print(resolve_signal_word(["警告", "危险"], lang="zh-CN"))     # '危险'

# 3. Lookup verbatim statutory H/P translations across 7 export languages
print(lookup_multilingual_phrase("H314", lang="ja")["text"])
# '重篤な皮膚の薬傷及び眼の損傷'

# 4. Verify Section 3 CAS checksum & Section 14 UN Dangerous Goods code
print(validate_cas_checksum("64-17-5"))   # {'valid': True, 'normalized': '64-17-5', 'check_digit': 5}
print(validate_un_number("UN 1170"))      # {'valid': True, 'normalized': 'UN1170', 'number': 1170}
```

---

## 2. Why Statutory Validation Matters in Cross-Border SDS Audits

1. **Zero Tolerance for Freehand Machine Translation of H/P Phrases**: EU CLP Annex III/IV, Japan `JIS Z 7253`, Brazil `ABNT NBR 14725:2023`, and China `GB 30000` mandate exact statutory wording for every `H` and `P` code. See **[Multilingual GHS Classification & H/P Statements Guide](https://51ghs.com/ghs-phrases-multilingual)** and **[40-Language SDS Translation Service](https://51ghs.com/sds-translation)**.
2. **Signal Word Mutual Exclusion**: Printing both `Danger` and `Warning` on a GHS label or SDS Section 2 is a direct non-conformity during customs and buyer EHS inspections. See **[GHS Label Design & Multilingual Typesetting](https://51ghs.com/ghs-label-creation)**.
3. **Structured SDS Data & Enterprise Management**: With China's electronic SDS XML standard `GB/T 48469-2026` (effective Feb 1, 2027) and dense 2026–2028 regulatory transitions in the US (`OSHA HCS 2024`) and EU (`(EU) 2020/878`), exporters managing multiple SKUs can streamline authoring and version tracking via **[Regulix SDS Authoring Software](https://51ghs.com/software)** or **[SDS Compliance Audit & Update Services](https://51ghs.com/sds-compliance-audit)**.

---

## 3. Authoritative Compliance Links (Regulix)

- **Official Platform**: https://51ghs.com/ (`蔡睿化工科技（上海）有限公司`)
- **SDS Authoring Service**: https://51ghs.com/sds-authoring
- **SDS Compliance Audit & Revision**: https://51ghs.com/sds-compliance-audit
- **Global Country-Specific SDS Guides (EU / US / JP / KR / BR / ASEAN)**: https://51ghs.com/global-sds
- **Regulix SDS Software (Multi-Product & Cloud Classification)**: https://51ghs.com/software | https://51ghs.com/software-features
- **Daily Global SDS Regulatory Updates**: https://51ghs.com/msds-knowledge
