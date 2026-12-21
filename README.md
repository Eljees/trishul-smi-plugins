<div align="center">

# trishul-smi-plugins

**Community output-formatter plugins extending the `trishul-smi` async SNMP MIB compiler via Python entry points.**

[![Install from source](https://img.shields.io/badge/install-source-E8792A?style=flat)](#quickstart)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-2563EB?style=flat&logo=python&logoColor=white)](plugins/pysnmp/pyproject.toml)
[![trishul-smi 0.5+](https://img.shields.io/badge/trishul--smi-0.5%2B-0EA5E9?style=flat)](https://github.com/tosumitdhaka/trishul-smi)
[![License: MIT](https://img.shields.io/github/license/tosumitdhaka/trishul-smi-plugins?style=flat&color=16A34A)](LICENSE)

[![Entry Point](https://img.shields.io/badge/entry--point-trishul__smi.formatters-6366F1?style=flat)](#authoring-plugins)
[![trishul-smi on PyPI](https://img.shields.io/pypi/v/trishul-smi?style=flat&label=trishul-smi%20PyPI&color=E8792A)](https://pypi.org/project/trishul-smi/)
[![GitHub Stars](https://img.shields.io/github/stars/tosumitdhaka/trishul-smi-plugins?style=flat&logo=github&color=F59E0B)](https://github.com/tosumitdhaka/trishul-smi-plugins/stargazers)

**Zero-Config Entry-Point Discovery** · **77/77 Passing Tests** · **0.55 ms / 100 Objects** · **Isolated Per-Plugin Packaging**

[Architecture](#architecture) · [Plugin Catalog](#plugin-catalog) · [Quickstart](#quickstart) · [Benchmarks](#benchmarks) · [Authoring Plugins](#authoring-plugins) · [Support](#commercial-support--consulting)

<sub>Part of the <a href="https://www.trishul-dev.com">Trishul Ecosystem</a> · Host compiler: <a href="https://pypi.org/project/trishul-smi/">trishul-smi on PyPI</a></sub>

</div>

`trishul-smi-plugins` is the community formatter monorepo for [trishul-smi](https://github.com/tosumitdhaka/trishul-smi). Starting in `trishul-smi` v0.5.0, third-party packages register custom output formatters under the `trishul_smi.formatters` Python entry-point group so any installed plugin immediately integrates with `trishul-smi compile -f <format>`.

## Architecture

Each plugin ships as an isolated Python distribution with its own dependencies, version lifecycle, and test suite. The `trishul-smi` compiler resolves built-in formatters first (`json` can never be shadowed), then discovers installed plugins via `importlib.metadata` entry points—skipping broken or incompatible plugins with a logged warning rather than failing compilation.

```mermaid
flowchart LR
    A["SMIv1 / SMIv2 MIBs<br/>(.mib / .txt)"] --> B["trishul-smi Compiler<br/>MibModule IR"]
    B --> C{"Formatter Registry<br/>built-ins first"}
    C -- "built-in: -f json" --> D["JsonFormatter<br/>(.json)"]
    C -- "entry point:<br/>trishul_smi.formatters" --> E["trishul-smi-pysnmp<br/>PysnmpFormatter (.py)"]
    C -- "entry point:<br/>trishul_smi.formatters" --> F["Custom Plugin<br/>FormatterProtocol"]
```

## Plugin Catalog

| Plugin | Package | CLI Format | Output | Dependencies | Maintenance Policy |
|--------|---------|------------|--------|--------------|--------------------|
| [PySNMP Formatter](plugins/pysnmp/README.md) | `trishul-smi-pysnmp` (v0.1.0) | `-f pysnmp` | `.py` (`MibBuilder` module) | `trishul-smi>=0.5.0`, `jinja2>=3.1` | Compatibility-only (`FormatterProtocol` parity) |

### What `trishul-smi-pysnmp` Generates

- **Complete SMIv1 & SMIv2 classification:** Emits `MibTable`, `MibTableRow`, `MibTableColumn`, `MibScalar`, `ModuleIdentity`, `ObjectIdentity`, `MibIdentifier`, `ObjectGroup`, `NotificationGroup`, `ModuleCompliance`, and `AgentCapabilities` with automatic `SNMPv2-CONF` symbol remapping.
- **Tables, indexes, and notifications:** Generates `setIndexNames(...)`, `AUGMENTS` (`getIndexNames()`), and `NotificationType` `setObjects(...)` with cross-module import resolution.
- **Textual conventions & constraints:** Emits `TextualConvention` subclasses (`displayHint`, `status`, `description`, including `Opaque` TC mapping) and inline constrained `OBJECT-TYPE` wrappers using `ValueSizeConstraint`, `ValueRangeConstraint`, `SingleValueConstraint`, and `ConstraintsUnion` with type-aware `MIN`/`MAX` bounds, plus `NamedValues` from `ASN1-ENUMERATION` for `enum` and `bits` constraints.
- **Lean output & single export:** Supports `PysnmpFormatter(no_texts=True)` via Python API to omit descriptions, organization, and revisions (28–45% smaller `.py` output) and emits one consolidated `mibBuilder.exportSymbols(...)` block.

> **Compatibility notice:** `trishul-smi-pysnmp` keeps the core v0.4.10 output layout frozen for legacy PySNMP `MibBuilder` integrations, with targeted PySNMP 7.1.32 compatibility fixes (`#5`–`#12`) and formatter optimizations (`#13`–`#14`; see [PR benchmark comparison](plugins/pysnmp/README.md#benchmarks)). Review the [known limitations](plugins/pysnmp/README.md#known-limitations) (unescaped `"""`/backslashes in descriptions and Python keyword collisions in `_pyid`). For new production PySNMP pipelines, prefer [PySMI](https://github.com/lextudio/pysmi).

## Quickstart

### 1. Install from source

`trishul-smi-pysnmp` is not published on PyPI. Install directly from this repository in a Python 3.10+ virtual environment (`trishul-smi>=0.5.0` and `Jinja2>=3.1` are installed automatically):

```sh
git clone https://github.com/tosumitdhaka/trishul-smi-plugins.git
cd trishul-smi-plugins
python -m pip install ./plugins/pysnmp
trishul-smi compile --list-formats
```

Verify that `pysnmp (plugin)` appears alongside `json (built-in)`:

```text
Available output formats:
  json (built-in)
  pysnmp (plugin)
```

### 2. Compile a local MIB offline

Create a minimal local MIB and compile it into a PySNMP `.py` module (you can also pass `-f` multiple times to emit JSON and PySNMP in one pass):

```sh
mkdir -p mibs
printf '%s\n' 'DOCS-MIB DEFINITIONS ::= BEGIN' 'docs OBJECT IDENTIFIER ::= { iso 3 }' 'END' > mibs/DOCS-MIB.mib

# PySNMP .py output only
trishul-smi compile DOCS-MIB --mib-dir ./mibs -f pysnmp -o ./out

# Or emit both built-in JSON and PySNMP .py together
trishul-smi compile DOCS-MIB --mib-dir ./mibs -f json -f pysnmp -o ./out
```

Generated `.py` files (e.g. `./out/DOCS-MIB.py`) are designed for PySNMP's `MibBuilder`, not standalone execution.

### 3. Python API (lean `no_texts=True` output)

To strip descriptions, organization, and revision strings programmatically:

```python
from trishul_smi_pysnmp import PysnmpFormatter

source_code = PysnmpFormatter(no_texts=True).format(module)
```

## Benchmarks

Measured on **`trishul-smi-pysnmp` v0.1.0** with **`trishul-smi` v0.6.1** (Python 3.11.2, `x86_64` Linux). Every generated `.py` module was syntax-verified with `compile(src, ..., "exec")`.

- **Entry-point discovery (`discover_plugins()`):** **0.63 ms** median (50 runs).

| Synthetic SMIv2 Module | pysnmp (Default) | pysnmp (`no_texts`) | Built-in `json` | Throughput (Default) | Size Delta (`no_texts`) |
|---|---:|---:|---:|---:|---:|
| Small (10 objects, 1 table, 1 TC) | **0.08 ms** | 0.06 ms | 0.06 ms | 132k objs/s | **−28.6%** |
| Medium (100 objects, 5 tables, 10 TCs) | **0.55 ms** | 0.39 ms | 0.55 ms | 181k objs/s | **−42.4%** |
| Large (500 objects, 20 tables, 25 TCs) | **2.05 ms** | 1.56 ms | 2.28 ms | 243k objs/s | **−45.3%** |

<sub>Methodology: In-memory `MibModule` fixtures (scalars, indexed tables/rows/columns, constrained TCs, and 1 / 5 / 20 notifications) warmed up for 5 iterations, then timed with `time.perf_counter()` across 200 (Small), 100 (Medium), and 40 (Large) runs; medians reported. Output sizes (default → `no_texts=True`): 6.3 → 4.5 KiB (Small), 39.4 → 22.7 KiB (Medium), 178.0 → 97.4 KiB (Large); `no_texts=True` throughput: 164k / 258k / 320k objs/s.</sub>

## Authoring Plugins

### Registry Contract

Register your formatter class under `[project.entry-points."trishul_smi.formatters"]` in your plugin's `pyproject.toml`:

```toml
[project.entry-points."trishul_smi.formatters"]
myformat = "trishul_smi_myformat.formatter:MyFormatter"
```

Every plugin formatter must satisfy `trishul_smi.output.base.FormatterProtocol`:

```python
from trishul_smi.models.mib_module import MibModule

class MyFormatter:
    FILE_SUFFIX = ".txt"  # File extension written by the compiler

    def __init__(self) -> None:  # Must be callable with no required arguments
        ...

    def format(self, module: MibModule) -> str | bytes:
        return f"# {module.name} ({len(module.objects)} objects)\n"
```

Key guarantees enforced by `trishul_smi.output.registry`:

- **Built-in precedence:** Built-in formats (`json`) always win—plugins cannot shadow core formats.
- **Fault isolation:** Plugins that fail to import or lack `FILE_SUFFIX` / `format(module)` are skipped with a logged warning.
- **Dependency isolation:** Each plugin declares its own dependencies in `plugins/<name>/pyproject.toml` without bloating `trishul-smi`.

### Repository Layout

```text
plugins/
  <plugin>/
    pyproject.toml      # Independent distribution & trishul_smi.formatters entry point
    README.md           # Install, usage, API, and known limitations
    src/                # Plugin package source (src layout)
    tests/              # Formatter unit tests + registry integration tests
```

### Development & Testing

Tests are always verified against the released `trishul-smi` package from PyPI in a clean virtual environment:

```sh
python -m pip install -e "./plugins/pysnmp[dev]"
python -m pytest -q plugins/pysnmp/tests
```

## Commercial Support & Consulting

Need custom MIB formatters, high-throughput SNMP/telemetry pipelines, or enterprise support for the Trishul networking stack?

- **Consulting & Architecture:** [trishul-dev.com/hire](https://www.trishul-dev.com/hire)
- **Direct Contact:** [sumit.dhaka@trishul-dev.com](mailto:sumit.dhaka@trishul-dev.com)

## License

[MIT](LICENSE) — Built as part of the [Trishul Ecosystem](https://www.trishul-dev.com).
