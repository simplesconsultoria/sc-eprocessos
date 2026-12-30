"""Tests for ComissaoItem serialization."""

from pathlib import Path
from sc.eprocessos.cache import invalidate_all

import pytest


_CASSETTES = Path(__file__).parent.parent / "client" / "cassettes"


def _c(name: str) -> str:
    return str(_CASSETTES / "test_comissoes" / f"{name}.yaml")


@pytest.fixture()
def facade(portal, content_factory):
    return content_factory(portal, "Comissoes", id="comissoes", title="Comissões")


class TestComissaoSerialization:
    """Test ComissaoItem serialization via ISerializeToJson."""

    @pytest.mark.vcr(_c("TestComissoesGet.test_get_single_comissao"))
    def test_serialized_output(self, facade, traverse_to_item, serialize):
        """Serialize a single comissao and inspect the output."""
        item = traverse_to_item(facade, "22")
        data = serialize(item)
        assert data["@type"] == "Comissao"
        assert "title" in data
        assert "parent" in data
        assert data["parent"]["title"] == "Comissões"


class TestComissaoListingSerialization:
    """Test the serialization of the items listed by the facade."""

    @pytest.mark.vcr(_c("TestComissoesList.test_list"))
    def test_items_have_empty_image_field(self, facade, serialize):
        """Without an image, image_field is empty, not missing."""
        # The listing is cached in RAM; flush it so the test hits its cassette.
        invalidate_all()
        items = serialize(facade)["items"]
        assert len(items) > 0
        assert {item["@type"] for item in items} == {"Comissao"}
        assert [item.get("image_field") for item in items] == [""] * len(items)
