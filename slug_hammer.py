#!/usr/bin/env python3
"""
Slug_Hammer — URL slug generator.
Transliteration, stop word removal, uniqueness, batch mode. Zero deps.

MIT License — see LICENSE file for details.
"""

import argparse
import json
import os
import re
import sys
import unicodedata

VERSION = "1.0.0"

# ---------------------------------------------------------------------------
# Transliteration map: accented / special Latin chars → ASCII
# ---------------------------------------------------------------------------
TRANSLIT_MAP = {
    "\u00c0": "A",  # À
    "\u00c1": "A",  # Á
    "\u00c2": "A",  # Â
    "\u00c3": "A",  # Ã
    "\u00c4": "A",  # Ä
    "\u00c5": "A",  # Å
    "\u00c6": "AE",  # Æ
    "\u00c7": "C",  # Ç
    "\u00c8": "E",  # È
    "\u00c9": "E",  # É
    "\u00ca": "E",  # Ê
    "\u00cb": "E",  # Ë
    "\u00cc": "I",  # Ì
    "\u00cd": "I",  # Í
    "\u00ce": "I",  # Î
    "\u00cf": "I",  # Ï
    "\u00d0": "D",  # Ð
    "\u00d1": "N",  # Ñ
    "\u00d2": "O",  # Ò
    "\u00d3": "O",  # Ó
    "\u00d4": "O",  # Ô
    "\u00d5": "O",  # Õ
    "\u00d6": "O",  # Ö
    "\u00d8": "O",  # Ø
    "\u00d9": "U",  # Ù
    "\u00da": "U",  # Ú
    "\u00db": "U",  # Û
    "\u00dc": "U",  # Ü
    "\u00dd": "Y",  # Ý
    "\u00de": "TH",  # Þ
    "\u00df": "ss",  # ß
    "\u00e0": "a",  # à
    "\u00e1": "a",  # á
    "\u00e2": "a",  # â
    "\u00e3": "a",  # ã
    "\u00e4": "a",  # ä
    "\u00e5": "a",  # å
    "\u00e6": "ae",  # æ
    "\u00e7": "c",  # ç
    "\u00e8": "e",  # è
    "\u00e9": "e",  # é
    "\u00ea": "e",  # ê
    "\u00eb": "e",  # ë
    "\u00ec": "i",  # ì
    "\u00ed": "i",  # í
    "\u00ee": "i",  # î
    "\u00ef": "i",  # ï
    "\u00f0": "d",  # ð
    "\u00f1": "n",  # ñ
    "\u00f2": "o",  # ò
    "\u00f3": "o",  # ó
    "\u00f4": "o",  # ô
    "\u00f5": "o",  # õ
    "\u00f6": "o",  # ö
    "\u00f8": "o",  # ø
    "\u00f9": "u",  # ù
    "\u00fa": "u",  # ú
    "\u00fb": "u",  # û
    "\u00fc": "u",  # ü
    "\u00fd": "y",  # ý
    "\u00fe": "th",  # þ
    "\u00ff": "y",  # ÿ
    "\u0100": "A",  # Ā
    "\u0101": "a",  # ā
    "\u0102": "A",  # Ă
    "\u0103": "a",  # ă
    "\u0104": "A",  # Ą
    "\u0105": "a",  # ą
    "\u0106": "C",  # Ć
    "\u0107": "c",  # ć
    "\u0108": "C",  # Ĉ
    "\u0109": "c",  # ĉ
    "\u010a": "C",  # Ċ
    "\u010b": "c",  # ċ
    "\u010c": "C",  # Č
    "\u010d": "c",  # č
    "\u010e": "D",  # Ď
    "\u010f": "d",  # ď
    "\u0110": "D",  # Đ
    "\u0111": "d",  # đ
    "\u0112": "E",  # Ē
    "\u0113": "e",  # ē
    "\u0114": "E",  # Ĕ
    "\u0115": "e",  # ĕ
    "\u0116": "E",  # Ė
    "\u0117": "e",  # ė
    "\u0118": "E",  # Ę
    "\u0119": "e",  # ę
    "\u011a": "E",  # Ě
    "\u011b": "e",  # ě
    "\u011c": "G",  # Ĝ
    "\u011d": "g",  # ĝ
    "\u011e": "G",  # Ğ
    "\u011f": "g",  # ğ
    "\u0120": "G",  # Ġ
    "\u0121": "g",  # ġ
    "\u0122": "G",  # Ģ
    "\u0123": "g",  # ģ
    "\u0124": "H",  # Ĥ
    "\u0125": "h",  # ĥ
    "\u0126": "H",  # Ħ
    "\u0127": "h",  # ħ
    "\u0128": "I",  # Ĩ
    "\u0129": "i",  # ĩ
    "\u012a": "I",  # Ī
    "\u012b": "i",  # ī
    "\u012c": "I",  # Ĭ
    "\u012d": "i",  # ĭ
    "\u012e": "I",  # Į
    "\u012f": "i",  # į
    "\u0130": "I",  # İ
    "\u0131": "i",  # ı
    "\u0132": "IJ",  # Ĳ
    "\u0133": "ij",  # ĳ
    "\u0134": "J",  # Ĵ
    "\u0135": "j",  # ĵ
    "\u0136": "K",  # Ķ
    "\u0137": "k",  # ķ
    "\u0139": "L",  # Ĺ
    "\u013a": "l",  # ĺ
    "\u013b": "L",  # Ļ
    "\u013c": "l",  # ļ
    "\u013d": "L",  # Ľ
    "\u013e": "l",  # ľ
    "\u013f": "L",  # Ŀ
    "\u0140": "l",  # ŀ
    "\u0141": "L",  # Ł
    "\u0142": "l",  # ł
    "\u0143": "N",  # Ń
    "\u0144": "n",  # ń
    "\u0145": "N",  # Ņ
    "\u0146": "n",  # ņ
    "\u0147": "N",  # Ň
    "\u0148": "n",  # ň
    "\u0149": "n",  # ŉ
    "\u014c": "O",  # Ō
    "\u014d": "o",  # ō
    "\u014e": "O",  # Ŏ
    "\u014f": "o",  # ŏ
    "\u0150": "O",  # Ő
    "\u0151": "o",  # ő
    "\u0152": "OE",  # Œ
    "\u0153": "oe",  # œ
    "\u0154": "R",  # Ŕ
    "\u0155": "r",  # ŕ
    "\u0156": "R",  # Ŗ
    "\u0157": "r",  # ŗ
    "\u0158": "R",  # Ř
    "\u0159": "r",  # ř
    "\u015a": "S",  # Ś
    "\u015b": "s",  # ś
    "\u015c": "S",  # Ŝ
    "\u015d": "s",  # ŝ
    "\u015e": "S",  # Ş
    "\u015f": "s",  # ş
    "\u0160": "S",  # Š
    "\u0161": "s",  # š
    "\u0162": "T",  # Ţ
    "\u0163": "t",  # ţ
    "\u0164": "T",  # Ť
    "\u0165": "t",  # ť
    "\u0166": "T",  # Ŧ
    "\u0167": "t",  # ŧ
    "\u0168": "U",  # Ũ
    "\u0169": "u",  # ũ
    "\u016a": "U",  # Ū
    "\u016b": "u",  # ū
    "\u016c": "U",  # Ŭ
    "\u016d": "u",  # ŭ
    "\u016e": "U",  # Ů
    "\u016f": "u",  # ů
    "\u0170": "U",  # Ű
    "\u0171": "u",  # ű
    "\u0172": "U",  # Ų
    "\u0173": "u",  # ų
    "\u0174": "W",  # Ŵ
    "\u0175": "w",  # ŵ
    "\u0176": "Y",  # Ŷ
    "\u0177": "y",  # ŷ
    "\u0178": "Y",  # Ÿ
    "\u0179": "Z",  # Ź
    "\u017a": "z",  # ź
    "\u017b": "Z",  # Ż
    "\u017c": "z",  # ż
    "\u017d": "Z",  # Ž
    "\u017e": "z",  # ž
    "\u017f": "s",  # ſ
    "\u01a0": "O",  # Ơ
    "\u01a1": "o",  # ơ
    "\u01af": "U",  # Ư
    "\u01b0": "u",  # ư
    "\u01cd": "A",  # Ǎ
    "\u01ce": "a",  # ǎ
    "\u01cf": "I",  # Ǐ
    "\u01d0": "i",  # ǐ
    "\u01d1": "O",  # Ǒ
    "\u01d2": "o",  # ǒ
    "\u01d3": "U",  # Ǔ
    "\u01d4": "u",  # ǔ
    "\u01e2": "AE",  # Ǣ
    "\u01e3": "ae",  # ǣ
    "\u01e6": "G",  # Ǧ
    "\u01e7": "g",  # ǧ
    "\u01e8": "K",  # Ǩ
    "\u01e9": "k",  # ǩ
    "\u01ea": "O",  # Ǫ
    "\u01eb": "o",  # ǫ
    "\u01f0": "j",  # ǰ
    "\u01f4": "G",  # Ǵ
    "\u01f5": "g",  # ǵ
    "\u01f8": "N",  # Ǹ
    "\u01f9": "n",  # ǹ
    "\u0218": "S",  # Ș
    "\u0219": "s",  # ș
    "\u021a": "T",  # Ț
    "\u021b": "t",  # ț
    "\u1e00": "A",  # Ḁ
    "\u1e01": "a",  # ḁ
    "\u1e02": "B",  # Ḃ
    "\u1e03": "b",  # ḃ
    "\u1e04": "B",  # Ḅ
    "\u1e05": "b",  # ḅ
    "\u1e0a": "D",  # Ḋ
    "\u1e0b": "d",  # ḋ
    "\u1e1e": "F",  # Ḟ
    "\u1e1f": "f",  # ḟ
    "\u1e40": "M",  # Ṁ
    "\u1e41": "m",  # ṁ
    "\u1e56": "P",  # Ṗ
    "\u1e57": "p",  # ṗ
    "\u1e60": "S",  # Ṡ
    "\u1e61": "s",  # ṡ
    "\u1e6a": "T",  # Ṫ
    "\u1e6b": "t",  # ṫ
    "\u1e80": "W",  # Ẁ
    "\u1e81": "w",  # ẁ
    "\u1e82": "W",  # Ẃ
    "\u1e83": "w",  # ẃ
    "\u1e84": "W",  # Ẅ
    "\u1e85": "w",  # ẅ
    "\u1e9b": "s",  # ẛ
}

# Precompile transliteration regex
_TRANSLIT_RE = re.compile("|".join(re.escape(k) for k in TRANSLIT_MAP.keys()))

# Emoji / non-Latin script regex (keep ASCII letters, digits, spaces, and basic punctuation)
_EMOJI_RE = re.compile(
    "["
    "\U0001f000-\U0001f9ff"  # Emoticons, symbols, etc.
    "\U0001fa00-\U0001fa6f"  # Chess symbols etc.
    "\U0001fa70-\U0001faff"  # More symbols
    "\U00002702-\U000027b0"  # Dingbats
    "\U000024c2-\U0001f251"  # Enclosed chars
    "\U0001f300-\U0001f5ff"  # Misc symbols & pictographs
    "\U0001f600-\U0001f64f"  # Emoticons
    "\U0001f680-\U0001f6ff"  # Transport & map
    "\U0001f700-\U0001f77f"  # Alchemical
    "\U0001f780-\U0001f7ff"  # Geometric shapes ext
    "\U0001f800-\U0001f8ff"  # Supplemental arrows-C
    "\U0001f900-\U0001f9ff"  # Supplemental symbols & pictographs
    "\U0001fa00-\U0001fa6f"  # Chess symbols
    "\U0001fa70-\U0001faff"  # Symbols & pictographs ext-A
    "\U00002600-\U000026ff"  # Misc symbols
    "\U0000fe00-\U0000fe0f"  # Variation selectors
    "\U0000200d"              # Zero-width joiner
    "\U0000200c"              # Zero-width non-joiner
    "\U0000fe0f"              # Variation selector-16
    "]+",
    re.UNICODE,
)


# ---------------------------------------------------------------------------
# Default stop words
# ---------------------------------------------------------------------------
DEFAULT_STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "in", "on", "at", "to",
    "for", "of", "with", "by", "from", "is", "are", "was", "were",
    "be", "been", "being", "have", "has", "had", "do", "does", "did",
    "will", "would", "shall", "should", "may", "might", "must",
    "can", "could", "it", "its",
}


# ---------------------------------------------------------------------------
# Stop words persistence
# ---------------------------------------------------------------------------
def _stopwords_path():
    """Return the path to the stopwords file."""
    return os.path.join(os.path.expanduser("~"), ".slug_hammer_stopwords.json")


def _load_stopwords():
    """Load stop words from disk, falling back to defaults."""
    path = _stopwords_path()
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list):
                return set(data)
        except (json.JSONDecodeError, OSError):
            pass
    return set(DEFAULT_STOPWORDS)


def _save_stopwords(stopwords):
    """Persist stop words to disk."""
    path = _stopwords_path()
    with open(path, "w", encoding="utf-8") as f:
        json.dump(sorted(stopwords), f, indent=2)


# ---------------------------------------------------------------------------
# Core slug generation
# ---------------------------------------------------------------------------
def _transliterate(text: str) -> str:
    """Replace accented/special characters with ASCII equivalents. Remove emoji."""

    # Normalize unicode (NFKD decomposes accented chars)
    text = unicodedata.normalize("NFKD", text)

    # Apply the explicit transliteration map
    text = _TRANSLIT_RE.sub(lambda m: TRANSLIT_MAP[m.group(0)], text)

    # Remove emoji and other non-Latin symbols
    text = _EMOJI_RE.sub("", text)

    return text


def _remove_stopwords(words: list, stopwords: set) -> list:
    """Remove stop words from a list of word tokens."""
    return [w for w in words if w.lower() not in stopwords]


def _tokenize(text: str) -> list:
    """Split text into word tokens, preserving case."""
    # Replace all non-alphanumeric chars with spaces, then split
    return re.split(r"[^a-zA-Z0-9]+", text)


def generate_slug(
    text: str,
    separator: str = "-",
    max_length: int = None,
    lowercase: bool = True,
    stopwords: set = None,
) -> str:
    """
    Generate a URL slug from text.

    Args:
        text: Input text to sluggify.
        separator: Word separator (default '-').
        max_length: Maximum slug length; truncation occurs at a word boundary.
        lowercase: Whether to lowercase the output (default True).
        stopwords: Set of stop words to remove (default None = use saved).

    Returns:
        The generated slug string.
    """
    if stopwords is None:
        stopwords = _load_stopwords()

    # Transliterate accented chars, remove emoji
    text = _transliterate(text)

    # Tokenize
    words = _tokenize(text)

    # Remove stop words
    words = _remove_stopwords(words, stopwords)

    # Optionally lowercase
    if lowercase:
        words = [w.lower() for w in words]

    # Join with separator
    slug = separator.join(words)

    # Collapse multiple separators
    slug = re.sub(
        re.escape(separator) + r"{2,}", separator, slug
    )

    # Strip leading/trailing separators
    slug = slug.strip(separator)

    # Apply max length at a word boundary
    if max_length and len(slug) > max_length:
        # Find the last separator before max_length
        truncated = slug[:max_length]
        last_sep = truncated.rfind(separator)
        if last_sep > 0:
            slug = truncated[:last_sep]
        else:
            slug = truncated

    return slug


# ---------------------------------------------------------------------------
# Output helpers
# ---------------------------------------------------------------------------
def output(data, fmt="text"):
    """Print output in text or JSON format."""
    if fmt == "json":
        print(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        if isinstance(data, dict):
            for key, value in data.items():
                print(f"{key}: {value}")
        elif isinstance(data, list):
            for item in data:
                print(item)
        else:
            print(data)


# ---------------------------------------------------------------------------
# Slug subcommand
# ---------------------------------------------------------------------------
def cmd_slug(args):
    """Generate a slug from text."""
    slug = generate_slug(
        args.text,
        separator=args.separator,
        max_length=args.max_length,
        lowercase=not args.preserve_case,
    )
    output({"slug": slug}, args.format)


# ---------------------------------------------------------------------------
# Batch subcommand
# ---------------------------------------------------------------------------
def cmd_batch(args):
    """Batch process: read lines from file, output slug for each."""
    try:
        with open(args.file, "r", encoding="utf-8") as f:
            lines = [line.rstrip("\n\r") for line in f]
    except FileNotFoundError:
        print(f"Error: file not found — {args.file}", file=sys.stderr)
        sys.exit(1)
    except OSError as e:
        print(f"Error reading file: {e}", file=sys.stderr)
        sys.exit(1)

    results = []
    for i, line in enumerate(lines, 1):
        text = line.strip()
        if not text:
            slug = ""
        elif args.column is not None:
            # Extract specific column (CSV/TSV — try tab then comma)
            parts = re.split(r"[\t,]", text)
            if args.column < len(parts):
                text = parts[args.column].strip()
            else:
                text = ""
            slug = generate_slug(text, separator=args.separator) if text else ""
        else:
            slug = generate_slug(text, separator=args.separator)

        entry = {"line": i, "original": text if not args.quiet else "", "slug": slug}
        results.append(entry)

    if args.format == "json":
        output(results, "json")
    else:
        for entry in results:
            if args.quiet:
                print(entry["slug"])
            else:
                print(f"[{entry['line']:>4d}] {entry['slug']}")


# ---------------------------------------------------------------------------
# Unique subcommand
# ---------------------------------------------------------------------------
def cmd_unique(args):
    """Read existing slugs, generate unique slug for new text."""
    try:
        with open(args.file, "r", encoding="utf-8") as f:
            existing = set()
            for line in f:
                line = line.strip()
                if line:
                    existing.add(line)
    except FileNotFoundError:
        print(f"Error: file not found — {args.file}", file=sys.stderr)
        sys.exit(1)
    except OSError as e:
        print(f"Error reading file: {e}", file=sys.stderr)
        sys.exit(1)

    base_slug = generate_slug(
        args.text,
        separator=args.separator,
        max_length=args.max_length,
        lowercase=not args.preserve_case,
    )

    # Find unique slug
    slug = base_slug
    counter = 2
    while slug in existing:
        slug = f"{base_slug}{args.separator}{counter}"
        counter += 1

    output({"slug": slug, "base": base_slug, "is_unique": slug == base_slug}, args.format)


# ---------------------------------------------------------------------------
# Stopwords subcommand
# ---------------------------------------------------------------------------
def cmd_stopwords(args):
    """Manage stop word list."""
    stopwords = _load_stopwords()

    if args.list_words:
        output(sorted(stopwords), args.format)
    elif args.add:
        stopwords.add(args.add.lower())
        _save_stopwords(stopwords)
        output({"status": "added", "word": args.add.lower()}, args.format)
    elif args.remove:
        word = args.remove.lower()
        if word in stopwords:
            stopwords.discard(word)
            _save_stopwords(stopwords)
            output({"status": "removed", "word": word}, args.format)
        else:
            output({"status": "not_found", "word": word}, args.format)


# ---------------------------------------------------------------------------
# Compare subcommand
# ---------------------------------------------------------------------------
def cmd_compare(args):
    """Compare two texts, show what the slugs would be and if they're identical."""
    slug1 = generate_slug(args.text1, separator=args.separator)
    slug2 = generate_slug(args.text2, separator=args.separator)

    result = {
        "text1": args.text1,
        "text2": args.text2,
        "slug1": slug1,
        "slug2": slug2,
        "identical": slug1 == slug2,
    }

    if args.format == "json":
        output(result, "json")
    else:
        print(f"Text 1:  {args.text1}")
        print(f"Slug 1:  {slug1}")
        print(f"Text 2:  {args.text2}")
        print(f"Slug 2:  {slug2}")
        print(f"Match:   {'YES — slugs are identical' if slug1 == slug2 else 'NO — slugs differ'}")


# ---------------------------------------------------------------------------
# CLI definition
# ---------------------------------------------------------------------------
def build_parser():
    """Build the argument parser."""
    parser = argparse.ArgumentParser(
        prog="slug_hammer",
        description="Slug_Hammer — URL slug generator. Transliteration, stop word removal, uniqueness, batch mode.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--version", action="version", version=f"Slug_Hammer {VERSION}"
    )

    subparsers = parser.add_subparsers(dest="command", help="Available subcommands")

    # ---- slug ----
    slug_p = subparsers.add_parser("slug", help="Generate a slug from text")
    slug_p.add_argument("text", help="Input text to sluggify")
    slug_p.add_argument(
        "--separator", "-s", default="-", help="Word separator (default: '-')"
    )
    slug_p.add_argument(
        "--max-length", "-m", type=int, default=None, help="Maximum slug length"
    )
    slug_p.add_argument(
        "--format", "-f", choices=["text", "json"], default="text",
        help="Output format (default: text)"
    )
    case_group = slug_p.add_mutually_exclusive_group()
    case_group.add_argument(
        "--lowercase", action="store_true", default=True,
        help="Lowercase the slug (default)"
    )
    case_group.add_argument(
        "--preserve-case", action="store_true",
        help="Preserve original case"
    )
    slug_p.set_defaults(func=cmd_slug)

    # ---- batch ----
    batch_p = subparsers.add_parser("batch", help="Batch process lines from a file")
    batch_p.add_argument("file", help="Input file with one text per line")
    batch_p.add_argument(
        "--column", "-c", type=int, default=None,
        help="CSV/TSV column index (0-based) to extract text from"
    )
    batch_p.add_argument(
        "--separator", "-s", default="-", help="Word separator (default: '-')"
    )
    batch_p.add_argument(
        "--format", "-f", choices=["text", "json"], default="text",
        help="Output format (default: text)"
    )
    batch_p.add_argument(
        "--quiet", "-q", action="store_true",
        help="Output only slugs, one per line"
    )
    batch_p.set_defaults(func=cmd_batch)

    # ---- unique ----
    unique_p = subparsers.add_parser("unique", help="Generate a unique slug against existing slugs file")
    unique_p.add_argument("file", help="File containing existing slugs (one per line)")
    unique_p.add_argument("text", help="Input text to create a unique slug for")
    unique_p.add_argument(
        "--separator", "-s", default="-", help="Word separator (default: '-')"
    )
    unique_p.add_argument(
        "--max-length", "-m", type=int, default=None, help="Maximum slug length"
    )
    unique_p.add_argument(
        "--format", "-f", choices=["text", "json"], default="text",
        help="Output format (default: text)"
    )
    case_group2 = unique_p.add_mutually_exclusive_group()
    case_group2.add_argument("--lowercase", action="store_true", default=True)
    case_group2.add_argument("--preserve-case", action="store_true")
    unique_p.set_defaults(func=cmd_unique)

    # ---- stopwords ----
    sw_p = subparsers.add_parser("stopwords", help="Manage stop word list")
    sw_p.add_argument(
        "--list", dest="list_words", action="store_true",
        help="List all stop words"
    )
    sw_p.add_argument("--add", metavar="WORD", help="Add a stop word")
    sw_p.add_argument("--remove", metavar="WORD", help="Remove a stop word")
    sw_p.add_argument(
        "--format", "-f", choices=["text", "json"], default="text",
        help="Output format (default: text)"
    )
    sw_p.set_defaults(func=cmd_stopwords)

    # ---- compare ----
    comp_p = subparsers.add_parser("compare", help="Compare two texts and their slugs")
    comp_p.add_argument("text1", help="First text")
    comp_p.add_argument("text2", help="Second text")
    comp_p.add_argument(
        "--separator", "-s", default="-", help="Word separator (default: '-')"
    )
    comp_p.add_argument(
        "--format", "-f", choices=["text", "json"], default="text",
        help="Output format (default: text)"
    )
    comp_p.set_defaults(func=cmd_compare)

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    args.func(args)


if __name__ == "__main__":
    main()
