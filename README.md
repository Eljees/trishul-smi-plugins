<div align="center">

# trishul-smi-plugins

**Generate Python MIB modules for existing PySNMP integrations with [trishul-smi](https://github.com/tosumitdhaka/trishul-smi).**

[![Install from source](https://img.shields.io/badge/install-source-E8792A?style=flat)](#install-from-source)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-2563EB?style=flat)](plugins/pysnmp/pyproject.toml)
[![trishul-smi 0.5+](https://img.shields.io/badge/trishul--smi-0.5%2B-2563EB?style=flat)](plugins/pysnmp/pyproject.toml)
[![License: MIT](https://img.shields.io/github/license/tosumitdhaka/trishul-smi-plugins?style=flat&color=16A34A)](LICENSE)

[![GitHub Stars](https://img.shields.io/github/stars/tosumitdhaka/trishul-smi-plugins?style=flat&logo=github&color=F59E0B)](https://github.com/tosumitdhaka/trishul-smi-plugins/stargazers)

**[1 PySNMP formatter](#plugin-index)** · **.py output** · legacy v0.4.10 generator behavior

[Install](#install-from-source) · [Compile](#compile-a-mib) · [Known limitations](plugins/pysnmp/README.md#known-limitations) · [For authors](#for-plugin-authors)

<sub>Part of the <a href="https://www.trishul-dev.com/">Trishul Ecosystem</a></sub>

</div>

The `pysnmp` formatter restores the `.py` output removed in trishul-smi v0.5.0.
Install it if your application loads MIBs through PySNMP’s `MibBuilder`.
If you only need JSON, the compiler already provides it.

> **Compatibility only.** The formatter preserves v0.4.10 behavior, including
> [known limitations](plugins/pysnmp/README.md#known-limitations) that can
> produce invalid Python. For new production workflows, prefer
> [PySMI](https://github.com/lextudio/pysmi).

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

## Compile a MIB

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

## Plugin index

| Plugin | Python package | CLI option | Maintenance |
|--------|----------------|------------|-------------|
| [PySNMP](plugins/pysnmp/README.md) | `trishul-smi-pysnmp` | `-f pysnmp` | Formatter protocol compatibility only |

## For plugin authors

Each plugin is packaged independently so its dependencies and version can
change without a compiler release. Installing Jinja2 for this formatter
does not make it a dependency of the compiler.

### Registry behavior

Register the formatter class under the `trishul_smi.formatters` entry-point
group in the plugin’s [pyproject.toml](plugins/pysnmp/pyproject.toml).
The entry-point name becomes the value for `trishul-smi compile -f`.

- Implement `FormatterProtocol`: a class that takes no required constructor
  arguments, exposes `FILE_SUFFIX`, and returns `str` or `bytes` from
  `format(module)`.
- Built-ins take precedence. A plugin cannot override `json`.
- `available_formats()` lists built-ins first, then plugins. Discovery skips
  formatters that fail to import or lack the required interface and logs a warning.

### Layout

```text
plugins/
  <plugin>/
    pyproject.toml      # dependencies and formatter entry point
    README.md           # installation, usage and limitations
    src/                # implementation
    tests/              # formatter and registry tests
```

### Development

From the repository root in a fresh virtual environment, test against the
released [trishul-smi compiler](https://pypi.org/project/trishul-smi/):

```sh
python -m pip install -e "./plugins/pysnmp[dev]"
python -m pytest -q plugins/pysnmp/tests
```

## License

[MIT](LICENSE).
