# trishul-smi-pysnmp

Generate PySNMP `.py` modules with [trishul-smi](https://github.com/tosumitdhaka/trishul-smi).
This [community plugin](../../README.md) restores the output format removed
from the compiler in v0.5.0.

> **Compatibility only.** Core output layout remains frozen at trishul-smi
> v0.4.10 conventions, with targeted PySNMP 7.1.32 compatibility fixes
> (`#5`–`#12`) and formatter optimizations (`#13`–`#14`). Review the
> [known limitations](#known-limitations) before using generated files. For
> production PySNMP output, prefer [PySMI](https://github.com/lextudio/pysmi).

## Install from source

Use an activated Python 3.10+ virtual environment. The plugin is not published
on PyPI. Install it from this repository to pull in `trishul-smi>=0.5.0`
and `Jinja2>=3.1` automatically.

```sh
git clone https://github.com/tosumitdhaka/trishul-smi-plugins.git
cd trishul-smi-plugins
python -m pip install ./plugins/pysnmp
trishul-smi compile --list-formats
```

Look for `pysnmp (plugin)` in the output. No configuration is required.

## Usage

Try a self-contained example in a fresh checkout (POSIX shell). This
creates a small local MIB and compiles it without contacting a device.

```sh
mkdir -p mibs
printf '%s\n' 'DOCS-MIB DEFINITIONS ::= BEGIN' 'docs OBJECT IDENTIFIER ::= { iso 3 }' 'END' > mibs/DOCS-MIB.mib
trishul-smi compile DOCS-MIB --mib-dir ./mibs -f pysnmp -o ./out
```

Look for `./out/DOCS-MIB.py`. Generated modules are intended for PySNMP’s
`MibBuilder`, not for use as standalone scripts. To compile a real MIB,
put it and its imports in `./mibs` and replace `DOCS-MIB` with its module name.

The [package metadata](pyproject.toml) registers `pysnmp` under
`trishul_smi.formatters`. This selects the plugin without changing
the compiler’s default JSON output.

### Python API

To omit descriptions, organization and revision text, pass `no_texts=True`
to the formatter in Python. This option is not available through the CLI.
Here, `module` is an existing `MibModule`:

```python
from trishul_smi_pysnmp import PysnmpFormatter

src = PysnmpFormatter(no_texts=True).format(module)
```

## Known limitations

These limitations are part of the frozen v0.4.10 behavior:

- **Description strings.** The generator inserts descriptions and notification
  text without escaping them. Triple quotes (`"""`) or backslashes can
  make the generated Python invalid.
- **Python keywords.** `_pyid` replaces hyphens with underscores but does not
  check for reserved words. A MIB object named `class`, for example, can
  generate invalid Python.

## Recent fixes and optimizations

- **PySNMP 7.1.32 loading (`#5`, `#6`, `#7`, `#10`):** Removed `ObjectType` from the
  `SNMPv2-SMI` preamble import, moved `OctetString` to `ASN1`, mapped
  `TEXTUAL-CONVENTION` imports from `SNMPv2-TC` to `TextualConvention`,
  unconditionally imported `SNMPv2-CONF` classes, and filtered `exportSymbols`
  to only emitted module objects (avoiding `NameError` on `TRAP-TYPE`).
- **Constraints, syntax, and escaping (`#8`, `#9`, `#11`, `#12`):** Stopped
  emitting `SingleValueConstraint` for `BITS` and emitted `NamedValues` from
  `ASN1-ENUMERATION` for `enum`/`bits`; guarded against `None` syntax and
  `base_type`; applied `pyid` to `TEXTUAL-CONVENTION` class names and escaped
  non-description string literals; accepted tuple-form enum/bits entries; added
  type-aware `MIN`/`MAX` bounds; and mapped `Opaque` textual conventions to
  `Opaque`.
- **Formatter performance (`#13`, `#14`):** Cached the compiled Jinja2 template
  at module import time, collapsed redundant `module.objects` and `module.types`
  passes into single passes with a `MibTableRow` OID set, precomputed object
  metadata before template rendering, gated `import_reverse_map()` behind
  notifications with `members`, and replaced the generator expression in
  `_oid_tuple` with `map(str, ...)`.
- **Deferred (`#15`):** Caching `_loadTexts` and deduplicating inline constraint
  wrapper classes remain deferred because they alter the emitted `.py` layout
  frozen at trishul-smi v0.4.10.

## Benchmarks

Measured on Python 3.11.2 comparing (A) pre-change `main` baseline and
(B) post-change PR branch. `pysmi` 1.4.3 standalone codegen was unavailable
without an `SNMPv2-SMI` symbol table (`PySmiSemanticError: no module "SNMPv2-SMI" in symbolTable`).

| Workload | Baseline (A) | Post-change (B) | Speedup |
| --- | ---: | ---: | ---: |
| 1,000x instantiate + format (small MIB) | 17,846.5 ms | **114.6 ms** | **155.73x** |
| format (1,000 objects, wall time) | 10.82 ms | **11.09 ms** | **0.98x** |
| format (5,000 objects, wall time) | 39.18 ms | **26.99 ms** | **1.45x** |
| _oid_tuple (100,000 x 12-arc OIDs) | 143.6 ms | **154.1 ms** | **0.93x** |

Peak traced memory (`tracemalloc`): 1108.9 KiB (A) vs **1278.3 KiB** (B) at 1,000 objects,
and 5985.3 KiB (A) vs **7191.6 KiB** (B) at 5,000 objects.

## Development

From the repository root in a fresh virtual environment:

```sh
python -m pip install -e "./plugins/pysnmp[dev]"
python -m pytest -q plugins/pysnmp/tests
```

## License

[MIT](../../LICENSE).
