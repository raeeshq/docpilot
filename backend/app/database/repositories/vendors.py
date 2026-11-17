import re
import unicodedata

from sqlalchemy import exists, select
from sqlalchemy.orm import Session

from app.database.models import Vendor

LEGAL_SUFFIXES = {
    "inc",
    "incorporated",
    "corp",
    "corporation",
    "co",
    "company",
    "llc",
    "llp",
    "lp",
    "ltd",
    "limited",
    "plc",
    "pvt",
    "private",
    "pte",
    "pty",
    "gmbh",
    "ag",
    "sa",
    "sas",
    "sarl",
    "srl",
    "spa",
    "bv",
    "nv",
    "oy",
    "ab",
    "kk",
}


class VendorRepository:
    """Reads and writes approved vendors."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def exists(self, name: str) -> bool:
        normalized = normalize_vendor_name(name)
        query = select(exists().where(Vendor.normalized_name == normalized))
        return bool(self._session.scalar(query))

    def add(self, name: str) -> Vendor:
        vendor = Vendor(name=name.strip(), normalized_name=normalize_vendor_name(name))
        self._session.add(vendor)
        self._session.commit()
        return vendor


def normalize_vendor_name(name: str) -> str:
    """Reduce a vendor name to a standard form so variants of the same name match.

    e.g. "The ACME, Inc.", "Acme LLC" and "acme" all become "acme".

    Steps, in order:
    - Remove accents and odd character forms: "Café" -> "cafe", "ＡＣＭＥ" -> "acme"
    - Lowercase: "ACME" -> "acme", "Straße" -> "strasse"
    - Replace "&" with "and": "Smith & Sons" -> "smith and sons"
    - Delete periods and apostrophes: "L.L.C." -> "llc", "McDonald's" -> "mcdonalds"
    - Treat other punctuation as spaces: "Acme-Widgets" -> "acme widgets"
    - Drop a leading "the": "The Acme" -> "acme"
    - Drop trailing LEGAL_SUFFIXES: "Acme Holdings Co Ltd" -> "acme holdings"
      (and any "and" left behind: "Johnson & Co" -> "johnson")

    The last remaining word is never dropped, so "The" stays "the".
    """
    text = unicodedata.normalize("NFKD", name)
    text = "".join(c for c in text if not unicodedata.combining(c)).casefold()
    text = text.replace("&", " and ")
    text = re.sub(r"[.'’]", "", text)
    words = re.sub(r"[\W_]+", " ", text).split()
    if len(words) > 1 and words[0] == "the":
        words.pop(0)
    while len(words) > 1 and (words[-1] in LEGAL_SUFFIXES or words[-1] == "and"):
        words.pop()
    return " ".join(words)
