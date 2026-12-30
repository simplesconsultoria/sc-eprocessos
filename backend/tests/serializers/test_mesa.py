"""Tests for MesaItem serialization."""

from pathlib import Path
from sc.eprocessos.cache import invalidate_all

import pytest


_CASSETTES = Path(__file__).parent.parent / "client" / "cassettes"


def _c(name: str) -> str:
    return str(_CASSETTES / "test_mesas" / f"{name}.yaml")


@pytest.fixture()
def facade(portal, content_factory):
    return content_factory(portal, "Mesas", id="mesas", title="Mesas Diretoras")


class TestMesaSerialization:
    """Test MesaItem serialization via ISerializeToJson."""

    @pytest.mark.vcr(_c("TestMesasGet.test_get_single_mesa"))
    def test_serialized_output(self, facade, traverse_to_item, serialize):
        """Serialize a single mesa and inspect the output."""
        item = traverse_to_item(facade, "7")
        data = serialize(item)
        assert data["@type"] == "Mesa"
        assert "parent" in data
        assert data["parent"]["title"] == "Mesas Diretoras"


class TestMesaListingSerialization:
    """Test the serialization of the items listed by the facade."""

    @pytest.mark.vcr(_c("TestMesasList.test_list"))
    def test_items_have_empty_image_field(self, facade, serialize):
        """Without an image, image_field is empty, not missing."""
        # The listing is cached in RAM; flush it so the test hits its cassette.
        invalidate_all()
        items = serialize(facade)["items"]
        assert len(items) > 0
        assert {item["@type"] for item in items} == {"Mesa"}
        assert [item.get("image_field") for item in items] == [""] * len(items)
