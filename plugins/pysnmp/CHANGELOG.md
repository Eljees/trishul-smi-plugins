# Changelog

All notable changes to `trishul-smi-pysnmp` are documented in this file.

## Unreleased

### Fixed

- **#5**: Removed nonexistent `ObjectType` import from the `SNMPv2-SMI` preamble.
- **#6**: Moved `OctetString` import to `ASN1` and mapped `TEXTUAL-CONVENTION` imports from `SNMPv2-TC` to `TextualConvention`.
- **#7**: Unconditionally imported `SNMPv2-CONF` classes (`ObjectGroup`, `NotificationGroup`, `ModuleCompliance`, `AgentCapabilities`).
- **#8**: Stopped emitting `SingleValueConstraint` for `BITS` types and emitted `NamedValues` from `ASN1-ENUMERATION` for `enum` and `bits` constraints.
- **#9**: Guarded against `None` values in `syntax` and `base_type` when resolving PySNMP syntax classes and constraints.
- **#10**: Filtered `mibBuilder.exportSymbols(...)` to emitted module objects to prevent `NameError` on `TRAP-TYPE`.
- **#11**: Applied `_pyid` to `TEXTUAL-CONVENTION` class names and escaped non-description string literals.
- **#12**: Accepted tuple-form `enum`/`bits` entries, added type-aware `MIN`/`MAX` range bounds, and mapped `Opaque` textual conventions to `Opaque`.
- Guarded empty `enum` constraints in `_tc_subtypespec` to return `""` instead of emitting `SingleValueConstraint()`.
- Excluded `MibTable` and `MibTableRow` objects from `constrained_objects` so unused `_{py_name}_Type` wrapper classes are not emitted.

### Changed

- **#13**: Cached the compiled Jinja2 template at module import time and removed unused `pysnmp_syntax_class` and `tc_subtypespec` Jinja2 filter registrations.
- **#14**: Collapsed redundant `module.objects` and `module.types` iterations into single passes, gated `import_reverse_map()` behind notifications with `members`, and replaced the generator expression in `_oid_tuple` with `map(str, ...)`.

### Deferred

- **#15**: Caching `_loadTexts` and deduplicating inline constraint wrapper classes remain deferred because they alter the emitted `.py` layout frozen at `trishul-smi` v0.4.10.
