def normalize_iban(value: str) -> str:
    return "".join((value or "").split()).upper()

def normalize_supplier_name(value: str) -> str:
    return " ".join((value or "").strip().casefold().split())
