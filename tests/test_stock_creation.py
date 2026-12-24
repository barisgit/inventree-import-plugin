"""Stock in creation defaults must have the same timestamp semantics as updates."""

from unittest.mock import Mock, patch

import pytest

from inventree_import_plugin.base import supplier_part_creation_defaults
from inventree_import_plugin.models import PartData


class Offer:
    availability_updated = None


@pytest.mark.parametrize("count", [0, 250])
def test_dated_stock(count: int) -> None:
    part = PartData(sku="S", name="Demo", description="", extra_data={"stock": count})
    defaults = supplier_part_creation_defaults(part, Offer)
    assert defaults["available"] == count
    clock = Mock()
    with patch.dict("sys.modules", {"InvenTree.helpers": clock}):
        assert defaults["availability_updated"]() == clock.current_time.return_value
        clock.current_time.assert_called_once_with()
    assert "availability_updated" not in supplier_part_creation_defaults(part, object)


@pytest.mark.parametrize("count", [None, True, False, -1])
def test_unknown_stock(count: object) -> None:
    part = PartData(sku="S", name="Demo", description="", extra_data={"stock": count})
    defaults = supplier_part_creation_defaults(part, Offer)
    assert "available" not in defaults
    assert "availability_updated" not in defaults
