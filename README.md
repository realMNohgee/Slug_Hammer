# 🔨 Slug_Hammer
![CI](https://github.com/realMNohgee/Slug_Hammer/actions/workflows/ci.yml/badge.svg) ![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg) ![License](https://img.shields.io/badge/license-MIT-blue.svg)

**Slug_Hammer** — URL slug generator. Transliteration, stop word removal, uniqueness, batch mode. **Zero dependencies.**

> Built for the [Hermtica Marketplace](https://hermtica.com/marketplace) — find more tools like this one.

## Features

- **Transliteration** — accented characters (é→e, ñ→n, ü→u, etc.) converted to ASCII
- **Emoji removal** — strips emoji and non-Latin symbols
- **Stop word removal** — drops common noise words (the, a, an, is, are, ...)
- **Uniqueness** — generates unique slugs against an existing slug file (-2, -3, etc.)
- **Batch mode** — process entire files, supports CSV/TSV column extraction
- **JSON output** — every subcommand supports `--format json` for scripting

## Quick Start

```bash
python slug_hammer.py slug "Hello World! 🌍"
# → hello-world

python slug_hammer.py slug "¡Hola, Cómo Estás?"
# → hola-como-estas

python slug_hammer.py slug "The Quick Brown Fox"
# → quick-brown-fox  (stop words removed)

python slug_hammer.py slug "A Very Long Title That Needs Truncation" --max-length 20
# → very-long-title

python slug_hammer.py compare "Hello World" "hello-world"
# → Shows both slugs and whether they match
```

## Subcommands

### `slug` — Generate a slug

```bash
slug_hammer slug <text> [--separator SEP] [--max-length N] [--lowercase|--preserve-case] [--format text|json]
```

| Option | Description |
|--------|-------------|
| `--separator`, `-s` | Word separator (default: `-`) |
| `--max-length`, `-m` | Truncate slug at word boundary |
| `--lowercase` | Lowercase output (default) |
| `--preserve-case` | Keep original case |
| `--format`, `-f` | Output as `text` or `json` |

### `batch` — Process a file

```bash
slug_hammer batch <file> [--column N] [--separator SEP] [--quiet] [--format text|json]
```

| Option | Description |
|--------|-------------|
| `--column`, `-c` | 0-based column index for CSV/TSV input |
| `--quiet`, `-q` | Output only slugs, one per line |
| `--separator`, `-s` | Word separator (default: `-`) |

### `unique` — Generate unique slug

```bash
slug_hammer unique <file> <text> [--separator SEP] [--max-length N] [--format text|json]
```

Reads existing slugs from `<file>` and generates a unique slug for `<text>`, appending `-2`, `-3`, etc. as needed.

### `stopwords` — Manage stop words

```bash
slug_hammer stopwords --list                 # List all stop words
slug_hammer stopwords --add <WORD>           # Add a stop word
slug_hammer stopwords --remove <WORD>        # Remove a stop word
```

Stop words are persisted to `~/.slug_hammer_stopwords.json`.

**Default stop words:** the, a, an, and, or, but, in, on, at, to, for, of, with, by, from, is, are, was, were, be, been, being, have, has, had, do, does, did, will, would, shall, should, may, might, must, can, could, it, its

### `compare` — Compare two slugs

```bash
slug_hammer compare <text1> <text2> [--separator SEP] [--format text|json]
```

Shows the generated slugs for both texts and whether they match.

## Examples

```bash
# JSON output
$ slug_hammer slug "Hello World" --format json
{"slug": "hello-world"}

# Batch with column extraction from CSV
$ cat data.csv
apple,Hello World,red
banana,Goodbye Cruel World,yellow

$ slug_hammer batch data.csv --column 1 --quiet
hello-world
goodbye-cruel-world

# Unique slugs
$ cat existing.txt
hello-world
hello-world-2

$ slug_hammer unique existing.txt "Hello World"
slug: hello-world-3
base: hello-world
is_unique: false

# Compare
$ slug_hammer compare "Café con Leché" "cafe-con-leche"
Text 1:  Café con Leché
Slug 1:  cafe-con-leche
Text 2:  cafe-con-leche
Slug 2:  cafe-con-leche
Match:   YES — slugs are identical
```

## License

MIT © [realMNohgee](https://github.com/realMNohgee)

---

[View on Hermtica Marketplace](https://hermtica.com/marketplace) · [GitHub](https://github.com/realMNohgee/Slug_Hammer)
