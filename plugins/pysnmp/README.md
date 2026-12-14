# trishul-smi-pysnmp

Generate PySNMP `.py` modules with [trishul-smi](https://github.com/tosumitdhaka/trishul-smi).
This [community plugin](../../README.md) restores the output format removed
from the compiler in v0.5.0.

> **Compatibility only.** The generator is frozen at trishul-smi v0.4.10
> behavior. Maintenance is limited to `FormatterProtocol` compatibility.
> Review the [known limitations](#known-limitations) before using generated
> files. For production PySNMP output, prefer [PySMI](https://github.com/lextudio/pysmi).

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

## Development

From the repository root in a fresh virtual environment:

```sh
python -m pip install -e "./plugins/pysnmp[dev]"
python -m pytest -q plugins/pysnmp/tests
```

## License

[MIT](../../LICENSE).
