# trishul-smi-pysnmp

The `pysnmp` `.py` output formatter for [trishul-smi](https://github.com/dhaka/trishul-smi),
revived as an installable plugin.

trishul-smi v0.5.0 removed the pysnmp `.py` output format. This distribution
brings it back as a plugin registered under the `trishul_smi.formatters`
entry-point group — the escape hatch for users who still need `.py` output.

> **Unmaintained disclaimer:** this is a **community artifact**. The formatter
> is frozen at its v0.4.10 implementation and is maintained **only** for
> `FormatterProtocol` compatibility with current trishul-smi releases. It is
> not actively developed. For production pysnmp output, prefer
> [pysmi](https://github.com/lextudio/pysmi), which is maintained by the
> pysnmp ecosystem.

## Install

```bash
pip install trishul-smi>=0.5.0
pip install trishul-smi-pysnmp
```

The plugin is discovered automatically through its entry point — no
configuration needed.

## Usage

```bash
trishul-smi compile IF-MIB -f pysnmp
```

This writes `{output_dir}/{ModuleName}.py` files that can be loaded by
pysnmp's `MibBuilder`. The `-f pysnmp` format name resolves through the
registry exactly like a built-in, except it is reported as a *plugin* in the
available-formats listing.

`no_texts` (suppress `setDescription`/`setOrganization`/`setRevisions`/TC
descriptions) is available only via the Python API:

```python
from trishul_smi_pysnmp import PysnmpFormatter

src = PysnmpFormatter(no_texts=True).format(module)
```

## Known gaps (frozen v0.4.10 behavior)

The formatter is deliberately frozen. The known v0.4.10 gaps carry over
intentionally and will **not** be fixed:

- **Description string escaping** — description/notification text is inserted
  into the generated `.py` without an escaping pass, so MIB text containing
  `"""` or backslashes can produce syntactically broken Python.
- **`_pyid` Python-keyword collision** — `_pyid` replaces hyphens with
  underscores without checking Python keywords, so a MIB object whose name
  collides with a Python keyword (e.g. `class`) produces invalid Python.

## Development

```bash
pip install -e ".[dev]"   # installs pytest
pytest
```

## License

MIT — see the `LICENSE` file at the repository root.