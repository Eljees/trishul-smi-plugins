"""Registry integration tests: the pysnmp plugin resolves as a plugin, not a built-in."""

from __future__ import annotations

import pytest

from trishul_smi.output.registry import (
    BUILTIN_FORMATTERS,
    available_formats,
    discover_plugins,
    resolve_formatter,
)

from trishul_smi_pysnmp.formatter import PysnmpFormatter


class TestRegistryResolution:
    def test_resolve_formatter_returns_this_class(self):
        cls = resolve_formatter("pysnmp")
        assert cls is PysnmpFormatter

    def test_pysnmp_is_not_a_builtin(self):
        assert "pysnmp" not in BUILTIN_FORMATTERS

    def test_plugin_discovery_finds_it(self):
        plugins = discover_plugins()
        assert plugins["pysnmp"] is PysnmpFormatter

    def test_available_formats_lists_pysnmp(self):
        assert "pysnmp" in available_formats()

    def test_unknown_format_error_marks_pysnmp_as_plugin(self):
        with pytest.raises(ValueError, match="pysnmp \\(plugin\\)"):
            resolve_formatter("definitely-not-a-format")