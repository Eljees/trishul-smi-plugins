"""Smoke tests for the pysnmp .py formatter plugin.

Transplanted subset of the v0.4.10 trishul-smi test suite
(tests/test_compiler.py — TestPysnmpFormatter, TestPysnmpObjClass,
TestPysnmpHelpers, TestPysnmpSyntaxEdgeCases, TestMibTableColumnDetection,
TestSetIndexNamesOutput, TestSetOrganizationOutput, TestSetRevisionsOutput,
TestNoTextsFlag, TestExportSymbolsFormat, TestTCClassGeneration).
"""

from __future__ import annotations

from trishul_smi.models.mib_module import MibModule
from trishul_smi.models.mib_object import MibObject
from trishul_smi.models.mib_type import MibType

from trishul_smi_pysnmp.formatter import (
    PysnmpFormatter,
    _bound_str,
    _map_pysnmp_assign,
    _oid_tuple,
    _pysnmp_obj_class,
    _pysnmp_syntax_class,
    _range_expr,
    _tc_subtypespec,
)


class TestPysnmpFormatter:
    def test_output_is_python_source(self):
        m = MibModule(name="IF-MIB", language="SMIv2")
        src = PysnmpFormatter().format(m)
        assert "mibBuilder" in src
        assert "IF-MIB" in src

    def test_preamble_always_imports_notification_type(self):
        """NotificationType and TextualConvention must appear even with no IMPORTS."""
        m = MibModule(name="IF-MIB", language="SMIv2")
        src = PysnmpFormatter().format(m)
        assert "NotificationType" in src
        assert "TextualConvention" in src

    def test_hyphens_replaced_in_identifiers(self):
        obj = MibObject(
            name="if-mib-obj",
            oid="1.3",
            oid_path=[1, 3],
            object_type="OBJECT-TYPE",
            syntax="Integer32",
        )
        m = MibModule(name="IF-MIB", language="SMIv2", objects={"if-mib-obj": obj})
        src = PysnmpFormatter().format(m)
        assert "if_mib_obj" in src
        assert "if-mib-obj =" not in src

    def test_imports_rendered(self):
        m = MibModule(
            name="IF-MIB", language="SMIv2", imports={"SNMPv2-SMI": ["ModuleIdentity", "Integer32"]}
        )
        src = PysnmpFormatter().format(m)
        assert "importSymbols" in src
        assert "SNMPv2-SMI" in src

    def test_notifications_exported(self):
        """Notifications must appear in mibBuilder.exportSymbols(), not just be defined."""
        notif = MibObject(
            name="linkDown",
            oid="1.3.6.1.6.3.1.1.5.3",
            oid_path=[1, 3, 6, 1, 6, 3, 1, 1, 5, 3],
            object_type="NOTIFICATION-TYPE",
            status="current",
        )
        m = MibModule(
            name="IF-MIB",
            language="SMIv2",
            notifications={"linkDown": notif},
        )
        src = PysnmpFormatter().format(m)
        export_block = src[src.index("exportSymbols") :]
        assert "linkDown" in export_block

    def test_spaced_syntax_emits_valid_python(self):
        """'OCTET STRING' and 'SEQUENCE OF X' must not emit broken Python."""
        obj_octet = MibObject(
            name="rawBytes",
            oid="1.3",
            oid_path=[1, 3],
            object_type="OBJECT-TYPE",
            syntax="OCTET STRING",
        )
        obj_seq = MibObject(
            name="ifTable",
            oid="1.4",
            oid_path=[1, 4],
            object_type="OBJECT-TYPE",
            syntax="SEQUENCE OF IfEntry",
        )
        m = MibModule(
            name="IF-MIB", language="SMIv2", objects={"rawBytes": obj_octet, "ifTable": obj_seq}
        )
        src = PysnmpFormatter().format(m)
        assert "OCTET STRING()" not in src
        assert "SEQUENCE OF IfEntry()" not in src
        assert "OctetString()" in src


class TestPysnmpObjClass:
    """Unit tests for _pysnmp_obj_class object-type detection."""

    def _module(self, **types):
        return MibModule(
            name="TEST-MIB",
            language="SMIv2",
            types={k: MibType(name=k, base_type=v) for k, v in types.items()},
        )

    def test_sequence_of_is_mib_table(self):
        obj = MibObject(
            name="ifTable", oid="1", object_type="OBJECT-TYPE", syntax="SEQUENCE OF IfEntry"
        )
        assert _pysnmp_obj_class(obj, MibModule(name="X", language="SMIv2")) == "MibTable"

    def test_named_type_resolving_to_sequence_is_mib_table_row(self):
        obj = MibObject(name="ifEntry", oid="1", object_type="OBJECT-TYPE", syntax="IfEntry")
        m = self._module(IfEntry="SEQUENCE { ifIndex Integer32 }")
        assert _pysnmp_obj_class(obj, m) == "MibTableRow"

    def test_scalar_syntax_is_mib_scalar(self):
        obj = MibObject(name="ifIndex", oid="1", object_type="OBJECT-TYPE", syntax="Integer32")
        assert _pysnmp_obj_class(obj, MibModule(name="X", language="SMIv2")) == "MibScalar"

    def test_none_syntax_is_mib_scalar(self):
        obj = MibObject(name="foo", oid="1", object_type="OBJECT-TYPE", syntax=None)
        assert _pysnmp_obj_class(obj, MibModule(name="X", language="SMIv2")) == "MibScalar"


class TestPysnmpHelpers:
    def test_oid_tuple_empty(self):
        assert _oid_tuple([]) == "()"

    def test_oid_tuple_single(self):
        assert _oid_tuple([1]) == "(1,)"

    def test_map_pysnmp_assign_empty_symbols(self):
        assert _map_pysnmp_assign([], "SNMPv2-SMI") == ""


class TestPysnmpSyntaxEdgeCases:
    def _obj(self, name: str, syntax: str | None) -> MibObject:
        return MibObject(
            name=name, oid="1.3", oid_path=[1, 3], object_type="OBJECT-TYPE", syntax=syntax
        )

    def test_none_syntax_fallback(self):
        m = MibModule(name="X", language="SMIv2", objects={"o": self._obj("o", None)})
        src = PysnmpFormatter().format(m)
        assert "OctetString()  # unknown syntax" in src

    def test_sequence_of_becomes_mibtable(self):
        m = MibModule(
            name="X", language="SMIv2", objects={"o": self._obj("o", "SEQUENCE OF Entry")}
        )
        src = PysnmpFormatter().format(m)
        assert "MibTable(" in src
        assert "TODO: map syntax" not in src

    def test_known_counter64_syntax(self):
        m = MibModule(name="X", language="SMIv2", objects={"o": self._obj("o", "Counter64")})
        src = PysnmpFormatter().format(m)
        assert "Counter64()" in src

    def test_textual_convention_rendered(self):
        tc = MibType(name="TruthValue", base_type="INTEGER")
        m = MibModule(name="X", language="SMIv2", types={"TruthValue": tc})
        src = PysnmpFormatter().format(m)
        assert "TruthValue" in src
        assert "TextualConvention" in src


class TestMibTableColumnDetection:
    """MibTableColumn requires resolved absolute OID paths."""

    def _build_module(self) -> MibModule:
        row_type = MibType(name="IfEntry", base_type="SEQUENCE { ifIndex Integer32 }")
        table = MibObject(
            name="ifTable",
            oid="1.3.6.1.2.1.2.2",
            oid_path=[1, 3, 6, 1, 2, 1, 2, 2],
            object_type="OBJECT-TYPE",
            syntax="SEQUENCE OF IfEntry",
        )
        entry = MibObject(
            name="ifEntry",
            oid="1.3.6.1.2.1.2.2.1",
            oid_path=[1, 3, 6, 1, 2, 1, 2, 2, 1],
            object_type="OBJECT-TYPE",
            syntax="IfEntry",
        )
        col = MibObject(
            name="ifIndex",
            oid="1.3.6.1.2.1.2.2.1.1",
            oid_path=[1, 3, 6, 1, 2, 1, 2, 2, 1, 1],
            object_type="OBJECT-TYPE",
            syntax="Integer32",
        )
        return MibModule(
            name="IF-MIB",
            language="SMIv2",
            objects={"ifTable": table, "ifEntry": entry, "ifIndex": col},
            types={"IfEntry": row_type},
        )

    def test_column_class_detected(self):
        m = self._build_module()
        oid_to_class: dict[tuple[int, ...], str] = {}
        for obj in m.objects.values():
            if obj.object_type == "OBJECT-TYPE" and obj.oid_path:
                oid_to_class[tuple(obj.oid_path)] = _pysnmp_obj_class(obj, m)
        col = m.objects["ifIndex"]
        assert _pysnmp_obj_class(col, m, oid_to_class) == "MibTableColumn"

    def test_formatter_emits_mib_table_column(self):
        src = PysnmpFormatter().format(self._build_module())
        assert "MibTableColumn(" in src


class TestSetIndexNamesOutput:
    def _module_with_index(self, index: list[str]) -> MibModule:
        obj = MibObject(
            name="myEntry",
            oid="1.1",
            oid_path=[1, 1],
            object_type="OBJECT-TYPE",
            syntax="INTEGER",
            index=index,
        )
        return MibModule(name="IDX-MIB", language="SMIv2", objects={"myEntry": obj})

    def test_set_index_names_emitted(self):
        src = PysnmpFormatter().format(self._module_with_index(["myIndex"]))
        assert "setIndexNames(" in src
        assert "'myIndex'" in src

    def test_module_name_in_index_tuple(self):
        src = PysnmpFormatter().format(self._module_with_index(["k"]))
        assert "'IDX-MIB'" in src

    def test_multiple_indexes(self):
        src = PysnmpFormatter().format(self._module_with_index(["keyA", "keyB"]))
        assert "'keyA'" in src
        assert "'keyB'" in src

    def test_no_index_no_set_index_names(self):
        obj = MibObject(name="plain", oid="1.1", oid_path=[1, 1], object_type="OBJECT-TYPE")
        m = MibModule(name="X", language="SMIv2", objects={"plain": obj})
        assert "setIndexNames" not in PysnmpFormatter().format(m)

    def test_augments_emits_get_index_names(self):
        obj = MibObject(
            name="extEntry",
            oid="1.2",
            oid_path=[1, 2],
            object_type="OBJECT-TYPE",
            augments="baseEntry",
        )
        m = MibModule(name="X", language="SMIv2", objects={"extEntry": obj})
        src = PysnmpFormatter().format(m)
        assert "getIndexNames()" in src
        assert "baseEntry" in src


class TestSetOrganizationOutput:
    def test_set_organization_emitted(self):
        mi = MibObject(
            name="xMIB",
            oid="1.99",
            oid_path=[1, 99],
            object_type="MODULE-IDENTITY",
        )
        m = MibModule(name="X", language="SMIv2", objects={"xMIB": mi}, organization="My Org")
        src = PysnmpFormatter().format(m)
        assert "setOrganization(" in src
        assert "My Org" in src

    def test_no_organization_no_set_organization(self):
        m = MibModule(name="X", language="SMIv2")
        assert "setOrganization" not in PysnmpFormatter().format(m)

    def test_no_texts_suppresses_organization(self):
        mi = MibObject(
            name="xMIB",
            oid="1.99",
            oid_path=[1, 99],
            object_type="MODULE-IDENTITY",
        )
        m = MibModule(name="X", language="SMIv2", objects={"xMIB": mi}, organization="My Org")
        assert "setOrganization" not in PysnmpFormatter(no_texts=True).format(m)


class TestSetRevisionsOutput:
    def _module_with_revisions(self) -> MibModule:
        mi = MibObject(
            name="xMIB",
            oid="1.99",
            oid_path=[1, 99],
            object_type="MODULE-IDENTITY",
        )
        return MibModule(
            name="X",
            language="SMIv2",
            objects={"xMIB": mi},
            revisions=[
                {"date": "200301010000Z", "description": "Second."},
                {"date": "200101010000Z", "description": "Initial."},
            ],
        )

    def test_set_revisions_emitted(self):
        src = PysnmpFormatter().format(self._module_with_revisions())
        assert "setRevisions(" in src

    def test_revision_dates_in_output(self):
        src = PysnmpFormatter().format(self._module_with_revisions())
        assert "200301010000Z" in src
        assert "200101010000Z" in src

    def test_no_revisions_no_set_revisions(self):
        m = MibModule(name="X", language="SMIv2")
        assert "setRevisions" not in PysnmpFormatter().format(m)


class TestNoTextsFlag:
    def _module(self) -> MibModule:
        obj = MibObject(
            name="aScalar",
            oid="1.1",
            oid_path=[1, 1],
            object_type="OBJECT-TYPE",
            syntax="Integer32",
            status="current",
            description="Scalar description.",
        )
        return MibModule(name="X", language="SMIv2", objects={"aScalar": obj})

    def test_description_present_by_default(self):
        assert "setDescription(" in PysnmpFormatter().format(self._module())

    def test_description_absent_with_no_texts(self):
        assert "setDescription(" not in PysnmpFormatter(no_texts=True).format(self._module())

    def test_status_present_by_default(self):
        assert "setStatus(" in PysnmpFormatter().format(self._module())

    def test_status_absent_with_no_texts(self):
        assert "setStatus(" not in PysnmpFormatter(no_texts=True).format(self._module())


class TestExportSymbolsFormat:
    def test_single_export_call(self):
        obj = MibObject(name="sysDescr", oid="1.1", oid_path=[1, 1], object_type="OBJECT-TYPE")
        m = MibModule(name="SYS-MIB", language="SMIv2", objects={"sysDescr": obj})
        src = PysnmpFormatter().format(m)
        assert src.count("exportSymbols") == 1
        assert "**{" in src

    def test_objects_and_notifications_in_one_dict(self):
        obj = MibObject(name="aObj", oid="1.1", oid_path=[1, 1], object_type="OBJECT-TYPE")
        notif = MibObject(
            name="aNotif", oid="1.2", oid_path=[1, 2], object_type="NOTIFICATION-TYPE"
        )
        m = MibModule(
            name="X",
            language="SMIv2",
            objects={"aObj": obj},
            notifications={"aNotif": notif},
        )
        src = PysnmpFormatter().format(m)
        export_block = src[src.index("exportSymbols") :]
        assert "'aObj'" in export_block
        assert "'aNotif'" in export_block


class TestTCClassGeneration:
    def test_tc_class_with_display_hint(self):
        tc = MibType(
            name="OwnerString",
            base_type="OCTET STRING",
            display_hint="255a",
            status="current",
            description="A string.",
            constraints={"kind": "size", "data": [[0, 255]]},
        )
        m = MibModule(name="X", language="SMIv2", types={"OwnerString": tc})
        src = PysnmpFormatter().format(m)
        assert "class OwnerString(TextualConvention, OctetString):" in src
        assert 'displayHint = "255a"' in src
        assert "subtypeSpec" in src
        assert "ValueSizeConstraint" in src

    def test_tc_class_no_texts_suppresses_description(self):
        tc = MibType(name="MyStr", base_type="OCTET STRING", description="Should disappear.")
        m = MibModule(name="X", language="SMIv2", types={"MyStr": tc})
        assert "Should disappear" not in PysnmpFormatter(no_texts=True).format(m)

    def test_tc_subtypespec_size(self):
        assert (
            _tc_subtypespec({"kind": "size", "data": [[0, 255]]}) == "ValueSizeConstraint(0, 255)"
        )

    def test_tc_subtypespec_range(self):
        assert (
            _tc_subtypespec({"kind": "range", "data": [[1, 100]]}) == "ValueRangeConstraint(1, 100)"
        )

    def test_tc_subtypespec_enum(self):
        result = _tc_subtypespec({"kind": "enum", "data": [["up", 1], ["down", 2]]})
        assert result == "SingleValueConstraint(1, 2)"

    def test_tc_subtypespec_multi_range_union(self):
        result = _tc_subtypespec({"kind": "size", "data": [[0, 10], [20, 30]]})
        assert "ConstraintsUnion" in result

    def test_pysnmp_syntax_class_octet_string(self):
        assert _pysnmp_syntax_class("OCTET STRING") == "OctetString"

    def test_pysnmp_syntax_class_integer(self):
        assert _pysnmp_syntax_class("INTEGER") == "Integer32"

    def test_pysnmp_syntax_class_unknown_spaced(self):
        assert _pysnmp_syntax_class("SOME THING") == "OctetString"

    def test_tc_subtypespec_union_kind(self):
        result = _tc_subtypespec(
            {
                "kind": "union",
                "data": [
                    {"kind": "range", "data": [[0, 10]]},
                    {"kind": "range", "data": [[20, 30]]},
                ],
            }
        )
        assert result.startswith("ConstraintsUnion(")
        assert "ValueRangeConstraint(0, 10)" in result
        assert "ValueRangeConstraint(20, 30)" in result

    def test_tc_subtypespec_unknown_kind_fallback(self):
        result = _tc_subtypespec({"kind": "bogus", "data": []})
        assert result == "ValueRangeConstraint(0, 2147483647)"

    def test_range_expr_empty_ranges(self):
        assert _range_expr([], "ValueSizeConstraint") == "ValueSizeConstraint(0, 2147483647)"

    def test_bound_str_min(self):
        assert _bound_str("MIN") == "0"

    def test_bound_str_max(self):
        assert _bound_str("MAX") == "2147483647"

    def test_range_expr_min_max_in_range(self):
        result = _tc_subtypespec({"kind": "range", "data": [["MIN", "MAX"]]})
        assert result == "ValueRangeConstraint(0, 2147483647)"