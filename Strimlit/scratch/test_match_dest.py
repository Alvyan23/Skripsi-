import re

KANONIK_DEST = [
    "Makam Syaikhona Kholil",
    "Kolla Langgundi",
    "Makam Sunan Cendana",
    "Makam Air Mata Ibu",
    "Gunung Geger"
]

DEST_MATCH_RULES = {
    "Makam Syaikhona Kholil": [
        "syaikhona", "syeichona", "kholil", "cholil", "sayaicona"
    ],
    "Kolla Langgundi": [
        "langgundi", "langgundih", "labgudih", "kolla"
    ],
    "Makam Sunan Cendana": [
        "cendana"
    ],
    "Makam Air Mata Ibu": [
        "air mata", "airmata"
    ],
    "Gunung Geger": [
        "geger"
    ]
}

def cocokkan_nama_destinasi(teks):
    if not teks or not isinstance(teks, str):
        return None
    t = re.sub(r"[^a-z0-9]", " ", teks.lower()).strip()
    
    # Cek kecocokan langsung kanonik
    for k in KANONIK_DEST:
        k_clean = re.sub(r"[^a-z0-9]", " ", k.lower()).strip()
        if k_clean in t or t in k_clean:
            return k
            
    # Cek kata kunci spesifik
    for k, keywords in DEST_MATCH_RULES.items():
        for kw in keywords:
            if kw in t:
                return k
    return None

test_cases = [
    "Makam Syeichona Cholil",
    "sayaicona cholil dataset.xlsx",
    "gunung geger.xlsx",
    "Kolla Langgundi",
    "Kolla Langgundih",
    "kolla langudih.xlsx",
    "Makam Air Mata Ibu",
    "makam air mata ibu.xlsx",
    "Makam Sunan Cendana",
    "makam sunan cendana.xlsx",
    "Geger",
    "Cendana",
    "Syaikhona Kholil"
]

for tc in test_cases:
    print(f"'{tc}' -> '{cocokkan_nama_destinasi(tc)}'")
