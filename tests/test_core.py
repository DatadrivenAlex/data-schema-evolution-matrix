from schema_matrix import Field, Schema, compare


def test_optional_field_addition_is_both_compatible():
    result = compare(Schema({"id": Field("string", True)}), Schema({"id": Field("string", True), "note": Field("string")}))
    assert result.backward and result.forward

def test_new_required_field_breaks_backward_compatibility():
    result = compare(Schema({"id": Field("string", True)}), Schema({"id": Field("string", True), "region": Field("string", True)}))
    assert not result.backward and "new required field" in result.backward_reasons[0]

def test_removed_required_field_breaks_forward_compatibility():
    result = compare(Schema({"id": Field("string", True), "region": Field("string", True)}), Schema({"id": Field("string", True)}))
    assert not result.forward

def test_enum_widening_is_backward_but_not_forward_compatible():
    old = Schema({"state": Field("string", True, enum=frozenset({"open"}))})
    new = Schema({"state": Field("string", True, enum=frozenset({"open", "closed"}))})
    result = compare(old, new)
    assert result.backward and not result.forward

def test_nullability_change_is_directional():
    old = Schema({"x": Field("string", nullable=True)})
    new = Schema({"x": Field("string")})
    assert not compare(old, new).backward
    assert compare(new, old).forward is False

def test_type_change_breaks_both_directions():
    result = compare(Schema({"n": Field("integer")}), Schema({"n": Field("string")}))
    assert not result.backward and not result.forward
