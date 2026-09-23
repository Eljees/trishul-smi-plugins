# trishul-smi-plugins

Community plugin distributions for [trishul-smi](https://github.com/dhaka/trishul-smi),
the async SNMP MIB compiler. trishul-smi v0.5.0 introduced a plugin system:
third-party packages register output formatters under the
`trishul_smi.formatters` entry-point group, and any installed plugin's format
name becomes usable with `trishul-smi compile -f <name>`.

## Plugin index

| Plugin | Distribution | Format name | Description |
|--------|--------------|-------------|-------------|
| [pysnmp](plugins/pysnmp/README.md) | `trishul-smi-pysnmp` | `pysnmp` | pysnmp `.py` output (frozen v0.4.10 behavior; community artifact) |

## Why one distribution per plugin

Each plugin is its own PyPI distribution. That is deliberate:

- **Dependency isolation** — one plugin's dependencies (e.g. jinja2) never
  burden another. Installing `trishul-smi-pysnmp` pulls in `jinja2`; a plugin
  with no deps pulls in none.
- **Opt-in extras, zero warnings** — the registry's broken-plugin skip means an
  uninstalled plugin is simply never seen. Installing nothing extra produces no
  warnings; installing a plugin that fails to import or lacks the formatter
  surface is skipped with a logged warning instead of aborting a compile.
- **Independent versioning** — a plugin can release a fix without forcing a
  trishul-smi release, and trishul-smi never hard-codes plugin versions.

## Registry behavior (contract summary)

See `trishul_smi.output.registry` in trishul-smi for the authoritative rules:

- Resolution checks built-ins first — a plugin can never shadow `json`.
- Format names: `available_formats()` lists built-ins then plugins; unknown
  names raise `ValueError` listing every available format, marking each as
  built-in or plugin.
- Plugin formatter classes are instantiated with **no arguments** and must
  conform to `FormatterProtocol` (`FILE_SUFFIX` attribute + `format(module)`
  method returning `str` or `bytes`).

## Layout

```
plugins/
  <plugin>/
    pyproject.toml      # its own distribution; entry point under trishul_smi.formatters
    README.md           # install/usage + known gaps
    src/                # src layout
    tests/
```

## Development

Each plugin carries its own test suite and is verified against the *released*
trishul-smi from PyPI (a fresh venv, `pip install trishul-smi==<latest>`, then
`pip install -e plugins/<plugin>`) so plugin authors never depend on a local
trishul-smi checkout.

## License

MIT — see `LICENSE`.