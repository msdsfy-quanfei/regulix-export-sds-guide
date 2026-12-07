"""Core UN GHS H/P code, signal-word precedence, UN number, and CAS checksum validators."""
from __future__ import annotations

import re
from typing import Dict, Iterable, Optional

SIGNAL_WORDS: Dict[str, Dict[str, str]] = {
    "Danger": {
        "zh-CN": "危险",
        "en": "Danger",
        "de": "Gefahr",
        "fr": "Danger",
        "ja": "危険",
        "ko": "위험",
        "pt-BR": "Perigo",
    },
    "Warning": {
        "zh-CN": "警告",
        "en": "Warning",
        "de": "Achtung",
        "fr": "Attention",
        "ja": "警告",
        "ko": "경고",
        "pt-BR": "Atenção",
    },
}

STATUTORY_PHRASES: Dict[str, dict] = {
  "H220": {
    "type": "hazard",
    "hazard_class": "Flammable gases, Cat. 1A",
    "signal_word": "Danger",
    "translations": {
      "zh-CN": "极易燃气体",
      "en": "Extremely flammable gas",
      "de": "Extrem entzündbares Gas",
      "fr": "Gaz extrêmement inflammable",
      "ja": "極めて可燃性の高いガス",
      "ko": "극인화성 가스",
      "pt-BR": "Gás extremamente inflamável"
    }
  },
  "H225": {
    "type": "hazard",
    "hazard_class": "Flammable liquids, Cat. 2",
    "signal_word": "Danger",
    "translations": {
      "zh-CN": "高度易燃液体和蒸气",
      "en": "Highly flammable liquid and vapour",
      "de": "Flüssigkeit und Dampf leicht entzündbar",
      "fr": "Liquide et vapeurs très inflammables",
      "ja": "引火性の高い液体及び蒸気",
      "ko": "고인화성 액체 및 증기",
      "pt-BR": "Líquido e vapores altamente inflamáveis"
    }
  },
  "H226": {
    "type": "hazard",
    "hazard_class": "Flammable liquids, Cat. 3",
    "signal_word": "Warning",
    "translations": {
      "zh-CN": "易燃液体和蒸气",
      "en": "Flammable liquid and vapour",
      "de": "Flüssigkeit und Dampf entzündbar",
      "fr": "Liquide et vapeurs inflammables",
      "ja": "引火性液体及び蒸気",
      "ko": "인화성 액체 및 증기",
      "pt-BR": "Líquido e vapores inflamáveis"
    }
  },
  "H242": {
    "type": "hazard",
    "hazard_class": "Organic peroxides, Type C/D/E/F",
    "signal_word": "Danger",
    "translations": {
      "zh-CN": "遇热可能起火",
      "en": "Heating may cause a fire",
      "de": "Erwärmung kann Brand verursachen",
      "fr": "Peut s’enflammer sous l’effet de la chaleur",
      "ja": "熱すると火災のおそれ",
      "ko": "열을 가하면 화재를 일으킬 수 있음",
      "pt-BR": "O aquecimento pode provocar incêndio"
    }
  },
  "H272": {
    "type": "hazard",
    "hazard_class": "Oxidizing liquids/solids, Cat. 2/3",
    "signal_word": "Danger",
    "translations": {
      "zh-CN": "可能加剧燃烧；氧化剂",
      "en": "May intensify fire; oxidizer",
      "de": "Kann Brand verstärken; Oxidationsmittel",
      "fr": "Peut aggraver un incendie; comburant",
      "ja": "火災助長のおそれ：酸化性物質",
      "ko": "화재를 강렬하게 함; 산화성 물질",
      "pt-BR": "Pode agravar um incêndio; comburente"
    }
  },
  "H290": {
    "type": "hazard",
    "hazard_class": "Corrosive to metals, Cat. 1",
    "signal_word": "Warning",
    "translations": {
      "zh-CN": "可能腐蚀金属",
      "en": "May be corrosive to metals",
      "de": "Kann gegenüber Metallen korrosiv sein",
      "fr": "Peut être corrosif pour les métaux",
      "ja": "金属腐食のおそれ",
      "ko": "금속을 부식시킬 수 있음",
      "pt-BR": "Pode ser corrosivo para os metais"
    }
  },
  "H301": {
    "type": "hazard",
    "hazard_class": "Acute toxicity (oral), Cat. 3",
    "signal_word": "Danger",
    "translations": {
      "zh-CN": "吞咽会中毒",
      "en": "Toxic if swallowed",
      "de": "Giftig bei Verschlucken",
      "fr": "Toxique en cas d’ingestion",
      "ja": "飲み込むと有毒",
      "ko": "삼키면 유독함",
      "pt-BR": "Tóxico se ingerido"
    }
  },
  "H302": {
    "type": "hazard",
    "hazard_class": "Acute toxicity (oral), Cat. 4",
    "signal_word": "Warning",
    "translations": {
      "zh-CN": "吞咽有害",
      "en": "Harmful if swallowed",
      "de": "Gesundheitsschädlich bei Verschlucken",
      "fr": "Nocif en cas d’ingestion",
      "ja": "飲み込むと有害",
      "ko": "삼키면 유해함",
      "pt-BR": "Nocivo se ingerido"
    }
  },
  "H304": {
    "type": "hazard",
    "hazard_class": "Aspiration hazard, Cat. 1",
    "signal_word": "Danger",
    "translations": {
      "zh-CN": "吞咽并进入呼吸道可能致命",
      "en": "May be fatal if swallowed and enters airways",
      "de": "Kann bei Verschlucken und Eindringen in die Atemwege tödlich sein",
      "fr": "Peut être mortel en cas d’ingestion et de pénétration dans les voies respiratoires",
      "ja": "飲み込んで気道に侵入すると生命に危険のおそれ",
      "ko": "삼켜서 기도로 유입되면 치명적일 수 있음",
      "pt-BR": "Pode ser fatal se ingerido e penetrar nas vias respiratórias"
    }
  },
  "H311": {
    "type": "hazard",
    "hazard_class": "Acute toxicity (dermal), Cat. 3",
    "signal_word": "Danger",
    "translations": {
      "zh-CN": "皮肤接触会中毒",
      "en": "Toxic in contact with skin",
      "de": "Giftig bei Hautkontakt",
      "fr": "Toxique par contact cutané",
      "ja": "皮膚に接触すると有毒",
      "ko": "피부와 접촉하면 유독함",
      "pt-BR": "Tóxico em contato com a pele"
    }
  },
  "H314": {
    "type": "hazard",
    "hazard_class": "Skin corrosion, Cat. 1A/1B/1C",
    "signal_word": "Danger",
    "translations": {
      "zh-CN": "造成严重皮肤灼伤和眼损伤",
      "en": "Causes severe skin burns and eye damage",
      "de": "Verursacht schwere Verätzungen der Haut und schwere Augenschäden",
      "fr": "Provoque de graves brûlures de la peau et de graves lésions des yeux",
      "ja": "重篤な皮膚の薬傷及び眼の損傷",
      "ko": "피부에 심한 화상과 눈에 손상을 일으킴",
      "pt-BR": "Provoca queimadura severa à pele e dano aos olhos"
    }
  },
  "H315": {
    "type": "hazard",
    "hazard_class": "Skin irritation, Cat. 2",
    "signal_word": "Warning",
    "translations": {
      "zh-CN": "造成皮肤刺激",
      "en": "Causes skin irritation",
      "de": "Verursacht Hautreizungen",
      "fr": "Provoque une irritation cutanée",
      "ja": "皮膚刺激",
      "ko": "피부에 자극을 일으킴",
      "pt-BR": "Provoca irritação à pele"
    }
  },
  "H317": {
    "type": "hazard",
    "hazard_class": "Skin sensitization, Cat. 1",
    "signal_word": "Warning",
    "translations": {
      "zh-CN": "可能导致皮肤过敏反应",
      "en": "May cause an allergic skin reaction",
      "de": "Kann allergische Hautreaktionen verursachen",
      "fr": "Peut provoquer une allergie cutanée",
      "ja": "アレルギー性皮膚反応を起こすおそれ",
      "ko": "알레르기성 피부 반응을 일으킬 수 있음",
      "pt-BR": "Pode provocar reações alérgicas na pele"
    }
  },
  "H318": {
    "type": "hazard",
    "hazard_class": "Serious eye damage, Cat. 1",
    "signal_word": "Danger",
    "translations": {
      "zh-CN": "造成严重眼损伤",
      "en": "Causes serious eye damage",
      "de": "Verursacht schwere Augenschäden",
      "fr": "Provoque de graves lésions des yeux",
      "ja": "重篤な眼の損傷",
      "ko": "눈에 심한 손상을 일으킴",
      "pt-BR": "Provoca lesões oculares graves"
    }
  },
  "H319": {
    "type": "hazard",
    "hazard_class": "Eye irritation, Cat. 2",
    "signal_word": "Warning",
    "translations": {
      "zh-CN": "造成严重眼刺激",
      "en": "Causes serious eye irritation",
      "de": "Verursacht schwere Augenreizung",
      "fr": "Provoque une sévère irritation des yeux",
      "ja": "強い眼刺激",
      "ko": "눈에 심한 자극을 일으킴",
      "pt-BR": "Provoca irritação ocular grave"
    }
  },
  "H331": {
    "type": "hazard",
    "hazard_class": "Acute toxicity (inhalation), Cat. 3",
    "signal_word": "Danger",
    "translations": {
      "zh-CN": "吸入会中毒",
      "en": "Toxic if inhaled",
      "de": "Giftig bei Einatmen",
      "fr": "Toxique par inhalation",
      "ja": "吸入すると有毒",
      "ko": "흡입하면 유독함",
      "pt-BR": "Tóxico se inalado"
    }
  },
  "H335": {
    "type": "hazard",
    "hazard_class": "STOT SE, Cat. 3 (Respiratory)",
    "signal_word": "Warning",
    "translations": {
      "zh-CN": "可能引起呼吸道刺激",
      "en": "May cause respiratory irritation",
      "de": "Kann die Atemwege reizen",
      "fr": "Peut irriter les voies respiratoires",
      "ja": "呼吸器への刺激のおそれ",
      "ko": "호흡기 자극을 일으킬 수 있음",
      "pt-BR": "Pode provocar irritação das vias respiratórias"
    }
  },
  "H336": {
    "type": "hazard",
    "hazard_class": "STOT SE, Cat. 3 (Narcotic)",
    "signal_word": "Warning",
    "translations": {
      "zh-CN": "可能引起昏昏欲睡或眩晕",
      "en": "May cause drowsiness or dizziness",
      "de": "Kann Schläfrigkeit und Benommenheit verursachen",
      "fr": "Peut provoquer somnolence ou vertiges",
      "ja": "眠気又はめまいのおそれ",
      "ko": "졸음 또는 현기증을 일으킬 수 있음",
      "pt-BR": "Pode provocar sonolência ou vertigem"
    }
  },
  "H350": {
    "type": "hazard",
    "hazard_class": "Carcinogenicity, Cat. 1A/1B",
    "signal_word": "Danger",
    "translations": {
      "zh-CN": "可能致癌",
      "en": "May cause cancer",
      "de": "Kann Krebs erzeugen",
      "fr": "Peut provoquer le cancer",
      "ja": "発がんのおそれ",
      "ko": "암을 일으킬 수 있음",
      "pt-BR": "Pode provocar câncer"
    }
  },
  "H360": {
    "type": "hazard",
    "hazard_class": "Reproductive toxicity, Cat. 1A/1B",
    "signal_word": "Danger",
    "translations": {
      "zh-CN": "可能对生育能力或胎儿造成伤害",
      "en": "May damage fertility or the unborn child",
      "de": "Kann die Fruchtbarkeit beeinträchtigen oder das Kind im Mutterleib schädigen",
      "fr": "Peut nuire à la fertilité ou au fœtus",
      "ja": "生殖能又は胎児への悪影響のおそれ",
      "ko": "생식능력이나 태아에 손상을 일으킬 수 있음",
      "pt-BR": "Pode prejudicar a fertilidade ou o feto"
    }
  },
  "H372": {
    "type": "hazard",
    "hazard_class": "STOT RE, Cat. 1",
    "signal_word": "Danger",
    "translations": {
      "zh-CN": "长期或反复接触会对器官造成损害",
      "en": "Causes damage to organs through prolonged or repeated exposure",
      "de": "Schädigt die Organe bei längerer oder wiederholter Exposition",
      "fr": "Risque avéré d’effets graves pour les organes à la suite d’expositions répétées ou d’une exposition prolongée",
      "ja": "長期にわたる、又は反復ばく露による臓器の障害",
      "ko": "장기간 또는 반복노출 되면 장기에 손상을 일으킴",
      "pt-BR": "Provoca danos aos órgãos por exposição repetida ou prolongada"
    }
  },
  "H400": {
    "type": "hazard",
    "hazard_class": "Aquatic Acute, Cat. 1",
    "signal_word": "Warning",
    "translations": {
      "zh-CN": "对水生生物毒性极大",
      "en": "Very toxic to aquatic life",
      "de": "Sehr giftig für Wasserorganismen",
      "fr": "Très toxique pour les organismes aquatiques",
      "ja": "水生生物に非常に強い毒性",
      "ko": "수생생물에게 매우 유독함",
      "pt-BR": "Muito tóxico para os organismos aquáticos"
    }
  },
  "H410": {
    "type": "hazard",
    "hazard_class": "Aquatic Chronic, Cat. 1",
    "signal_word": "Warning",
    "translations": {
      "zh-CN": "对水生生物毒性极大并具有长期持续影响",
      "en": "Very toxic to aquatic life with long lasting effects",
      "de": "Sehr giftig für Wasserorganismen, mit langfristiger Wirkung",
      "fr": "Très toxique pour les organismes aquatiques, entraîne des effets néfastes à long terme",
      "ja": "長期継続的影響によって水生生物に非常に強い毒性",
      "ko": "장기적인 영향에 의해 수생생물에게 매우 유독함",
      "pt-BR": "Muito tóxico para os organismos aquáticos, com efeitos prolongados"
    }
  },
  "H411": {
    "type": "hazard",
    "hazard_class": "Aquatic Chronic, Cat. 2",
    "signal_word": "None",
    "translations": {
      "zh-CN": "对水生生物有毒并具有长期持续影响",
      "en": "Toxic to aquatic life with long lasting effects",
      "de": "Giftig für Wasserorganismen, mit langfristiger Wirkung",
      "fr": "Toxique pour les organismes aquatiques, entraîne des effets néfastes à long terme",
      "ja": "長期継続的影響によって水生生物に毒性",
      "ko": "장기적인 영향에 의해 수생생물에게 유독함",
      "pt-BR": "Tóxico para os organismos aquáticos, com efeitos prolongados"
    }
  },
  "P210": {
    "type": "precautionary",
    "hazard_class": "Prevention - Ignition sources",
    "signal_word": "N/A",
    "translations": {
      "zh-CN": "远离热源、热表面、火花、明火和其他点火源。禁止吸烟。",
      "en": "Keep away from heat, hot surfaces, sparks, open flames and other ignition sources. No smoking.",
      "de": "Von Hitze, heißen Oberflächen, Funken, offenen Flammen sowie anderen Zündquellenarten fernhalten. Nicht rauchen.",
      "fr": "Tenir à l’écart de la chaleur, des surfaces chaudes, des étincelles, des flammes nues et de toute autre source d’inflammation. Ne pas fumer.",
      "ja": "熱、高温のもの、火花、裸火及び他の着火源から遠ざけること。禁煙。",
      "ko": "열, 고온의 표면, 스파크, 화염 및 그 밖의 점화원으로부터 멀리하시오. 금연.",
      "pt-BR": "Mantenha afastado do calor, superfícies quentes, faíscas, chamas abertas e outras fontes de ignição. Não fume."
    }
  },
  "P260": {
    "type": "precautionary",
    "hazard_class": "Prevention - Breathing",
    "signal_word": "N/A",
    "translations": {
      "zh-CN": "不要吸入粉尘/烟/气体/烟雾/蒸气/喷雾。",
      "en": "Do not breathe dust/fume/gas/mist/vapours/spray.",
      "de": "Staub/Rauch/Gas/Nebel/Dampf/Aerosol nicht einatmen.",
      "fr": "Ne pas respirer les poussières/fumées/gaz/brouillards/vapeurs/aérosols.",
      "ja": "粉じん／煙／ガス／ミスト／蒸気／スプレーを吸入しないこと。",
      "ko": "분진·흄·가스·미스트·증기·스프레이를 흡입하지 마시오.",
      "pt-BR": "Não inale as poeiras/fumos/gases/névoas/vapores/aerossóis."
    }
  },
  "P273": {
    "type": "precautionary",
    "hazard_class": "Prevention - Environment",
    "signal_word": "N/A",
    "translations": {
      "zh-CN": "避免释放到环境中。",
      "en": "Avoid release to the environment.",
      "de": "Freisetzung in die Umwelt vermeiden.",
      "fr": "Éviter le rejet dans l’environnement.",
      "ja": "環境への放出を避けること。",
      "ko": "환경으로 배출하지 마시오.",
      "pt-BR": "Evite a liberação para o meio ambiente."
    }
  },
  "P280": {
    "type": "precautionary",
    "hazard_class": "Prevention - PPE",
    "signal_word": "N/A",
    "translations": {
      "zh-CN": "戴防护手套、穿防护服、戴防护眼罩、戴防护面罩。",
      "en": "Wear protective gloves, protective clothing, eye protection and face protection.",
      "de": "Schutzhandschuhe, Schutzkleidung, Augenschutz und Gesichtsschutz tragen.",
      "fr": "Porter des gants de protection, des vêtements de protection, un équipement de protection des yeux et du visage.",
      "ja": "保護手袋、保護衣、保護眼鏡、保護面を着用すること。",
      "ko": "보호장갑·보호의·보안경·안면보호구를 착용하시오.",
      "pt-BR": "Use luvas de proteção, roupa de proteção, proteção ocular e proteção facial."
    }
  },
  "P305+P351+P338": {
    "type": "precautionary",
    "hazard_class": "Response - Eye contact",
    "signal_word": "N/A",
    "translations": {
      "zh-CN": "如进入眼睛：用水小心冲洗几分钟。如戴隐形眼镜并可方便地取出，取出隐形眼镜。继续冲洗。",
      "en": "IF IN EYES: Rinse cautiously with water for several minutes. Remove contact lenses, if present and easy to do. Continue rinsing.",
      "de": "BEI KONTAKT MIT DEN AUGEN: Einige Minuten lang behutsam mit Wasser ausspülen. Eventuell vorhandene Kontaktlinsen nach Möglichkeit entfernen. Weiter ausspülen.",
      "fr": "EN CAS DE CONTACT AVEC LES YEUX: Rincer avec précaution à l’eau pendant plusieurs minutes. Enlever les lentilles de contact si la victime en porte et si elles peuvent être facilement enlevées. Continuer à rincer.",
      "ja": "眼に入った場合：水で数分間注意深く洗うこと。次にコンタクトレンズを着用していて容易に外せる場合は外すこと。その後も洗浄を続けること。",
      "ko": "눈에 들어가면: 몇 분간 물로 조심해서 씻으시오. 가능하면 콘택트렌즈를 제거하시오. 계속 씻으시오.",
      "pt-BR": "EM CASO DE CONTATO COM OS OLHOS: Enxágue cuidadosamente com água durante vários minutos. No caso de uso de lentes de contato, remova-as, se for fácil. Continue enxaguando."
    }
  },
  "P501": {
    "type": "precautionary",
    "hazard_class": "Disposal",
    "signal_word": "N/A",
    "translations": {
      "zh-CN": "按照地方/区域/国家/国际规章处置内装物/容器。",
      "en": "Dispose of contents/container in accordance with local/regional/national/international regulations.",
      "de": "Inhalt/Behälter gemäß lokalen/regionalen/nationalen/internationalen Vorschriften der Entsorgung zuführen.",
      "fr": "Éliminer le contenu/récipient conformément à la réglementation locale/régionale/nationale/internationale.",
      "ja": "内容物／容器を地方／地域／国／国際規則に従って廃棄すること。",
      "ko": "폐기물 관련 법령에 따라 내용물/용기를 폐기하시오.",
      "pt-BR": "Descarte o conteúdo/recipiente em conformidade com as regulamentações locais/regionais/nacionais/internacionais."
    }
  }
}

_SINGLE_HP_RE = re.compile(r"^(?:(EUH)(\d{3})|(H)([234]\d{2})[A-Za-z]*|(P)([12345]\d{2})[A-Za-z]*)$")
_CAS_RE = re.compile(r"^(\d{2,7})-(\d{2})-(\d)$")
_UN_RE = re.compile(r"^(?:UN\s*)?(\d{4})$", re.IGNORECASE)


def validate_hp_code(code: str) -> dict:
    """Validate single or combined UN GHS / EU CLP H/P statement codes (e.g. 'H225', 'P305+P351+P338')."""
    if not isinstance(code, str) or not code.strip():
        return {"valid": False, "normalized": "", "error": "Empty code"}
    parts = [p.strip().upper() for p in code.strip().split("+") if p.strip()]
    if not parts:
        return {"valid": False, "normalized": "", "error": "Empty code"}

    families = set()
    groups = []
    for part in parts:
        m = _SINGLE_HP_RE.match(part)
        if not m:
            return {"valid": False, "normalized": "+".join(parts), "error": f"Invalid GHS code segment: {part}"}
        if m.group(1) == "EUH":
            families.add("eu_supplemental")
            groups.append("eu_supplemental")
        elif m.group(3) == "H":
            families.add("hazard")
            lead = m.group(4)[0]
            groups.append({"2": "physical", "3": "health", "4": "environmental"}[lead])
        else:
            families.add("precautionary")
            lead = m.group(6)[0]
            groups.append({"1": "general", "2": "prevention", "3": "response", "4": "storage", "5": "disposal"}[lead])

    if len(families) > 1:
        return {"valid": False, "normalized": "+".join(parts), "error": "Cannot combine H and P codes together"}

    normalized = "+".join(parts)
    return {
        "valid": True,
        "normalized": normalized,
        "family": next(iter(families)),
        "groups": groups,
        "is_combined": len(parts) > 1,
        "has_builtin_phrase": normalized in STATUTORY_PHRASES,
    }


def resolve_signal_word(candidates: Iterable[str], lang: str = "zh-CN") -> Optional[str]:
    """Apply UN GHS 1.4.10.5.3 precedence: 'Danger' suppresses 'Warning'."""
    if lang not in SIGNAL_WORDS["Danger"]:
        raise ValueError(f"Unsupported language: {lang}. Choose from {list(SIGNAL_WORDS['Danger'])}")
    danger_aliases = {v.lower() for v in SIGNAL_WORDS["Danger"].values()}
    warning_aliases = {v.lower() for v in SIGNAL_WORDS["Warning"].values()}

    has_danger = False
    has_warning = False
    for raw in candidates:
        if not raw:
            continue
        token = str(raw).strip().lower()
        if token in danger_aliases:
            has_danger = True
        elif token in warning_aliases:
            has_warning = True

    if has_danger:
        return SIGNAL_WORDS["Danger"][lang]
    if has_warning:
        return SIGNAL_WORDS["Warning"][lang]
    return None


def validate_un_number(value: str) -> dict:
    """Validate and normalize a 4-digit UN Dangerous Goods number for SDS Section 14."""
    if not isinstance(value, str):
        return {"valid": False, "normalized": "", "error": "UN number must be a string"}
    m = _UN_RE.match(value.strip())
    if not m:
        return {"valid": False, "normalized": "", "error": "Expected 4-digit UN code such as 'UN1170' or '1203'"}
    num = int(m.group(1))
    if num < 4 or num > 3600:
        return {"valid": False, "normalized": f"UN{m.group(1)}", "error": f"UN{m.group(1)} outside active UN DG range"}
    return {"valid": True, "normalized": f"UN{m.group(1)}", "number": num}


def validate_cas_checksum(cas: str) -> dict:
    """Verify CAS Registry Number format and modulo-10 check digit for SDS Section 3."""
    if not isinstance(cas, str):
        return {"valid": False, "normalized": "", "error": "CAS must be a string"}
    cleaned = cas.strip()
    m = _CAS_RE.match(cleaned)
    if not m:
        return {"valid": False, "normalized": cleaned, "error": "Invalid CAS format (expected NNNNNN-NN-N)"}
    digits = m.group(1) + m.group(2)
    expected = sum(int(ch) * idx for idx, ch in enumerate(reversed(digits), start=1)) % 10
    actual = int(m.group(3))
    if expected != actual:
        return {
            "valid": False,
            "normalized": cleaned,
            "error": f"CAS checksum mismatch: expected {expected}, got {actual}",
        }
    return {"valid": True, "normalized": cleaned, "check_digit": actual}


def lookup_multilingual_phrase(code: str, lang: Optional[str] = None) -> Optional[dict]:
    """Return statutory phrase translations for common UN GHS H/P codes."""
    check = validate_hp_code(code)
    if not check["valid"]:
        return None
    entry = STATUTORY_PHRASES.get(check["normalized"])
    if not entry:
        return None
    if lang:
        return {
            "code": check["normalized"],
            "lang": lang,
            "text": entry["translations"].get(lang),
            "reference": "https://51ghs.com/ghs-phrases-multilingual",
        }
    return {
        "code": check["normalized"],
        **entry,
        "reference": "https://51ghs.com/ghs-phrases-multilingual",
    }
