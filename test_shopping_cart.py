"""
Comprehensive unit tests for the Shopping Cart library.

Tests cover:
- Catalog validation and immutability
- ShoppingCart validation and operations
- Customer ID validation with regex
- Item quantity bounds checking
- Defensive copying and immutability
- Total cost calculations
- Error handling and edge cases
"""

import os
import sys
import pytest
import uuid

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from catalog import Catalog, CatalogItem, InvalidItemError
from shopping_cart import ShoppingCart, InvalidCustomerIdError


class TestCatalogItem:
    """Tests for the CatalogItem class."""

    def test_create_valid_item(self):
        """Test creating a valid catalog item."""
        item = CatalogItem(item_id="item1", name="Apple", price=1.99)
        assert item.item_id == "item1"
        assert item.name == "Apple"
        assert item.price == 1.99

    def test_item_is_frozen(self):
        """Test that CatalogItem is immutable."""
        item = CatalogItem(item_id="item1", name="Apple", price=1.99)
        with pytest.raises(AttributeError):
            item.price = 2.99

    def test_invalid_item_id_empty(self):
        """Test that empty item ID is rejected."""
        with pytest.raises(InvalidItemError):
            CatalogItem(item_id="", name="Apple", price=1.99)

    def test_invalid_item_id_too_long(self):
        """Test that item ID exceeding 100 characters is rejected."""
        with pytest.raises(InvalidItemError):
            CatalogItem(item_id="a" * 101, name="Apple", price=1.99)

    def test_invalid_item_id_not_string(self):
        """Test that non-string item ID is rejected."""
        with pytest.raises(InvalidItemError):
            CatalogItem(item_id=123, name="Apple", price=1.99)

    def test_invalid_name_empty(self):
        """Test that empty name is rejected."""
        with pytest.raises(InvalidItemError):
            CatalogItem(item_id="item1", name="", price=1.99)

    def test_invalid_name_whitespace_only(self):
        """Test that whitespace-only name is rejected."""
        with pytest.raises(InvalidItemError):
            CatalogItem(item_id="item1", name="   ", price=1.99)

    def test_invalid_name_too_long(self):
        """Test that name exceeding 100 characters is rejected."""
        with pytest.raises(InvalidItemError):
            CatalogItem(item_id="item1", name="a" * 101, price=1.99)

    def test_invalid_name_special_characters(self):
        """Test that invalid special characters are rejected."""
        with pytest.raises(InvalidItemError):
            CatalogItem(item_id="item1", name="Apple@#$", price=1.99)

    def test_valid_name_special_characters(self):
        """Test that valid special characters are allowed."""
        item = CatalogItem(
            item_id="item1", name="Apple (Red) - Delicious", price=1.99
        )
        assert item.name == "Apple (Red) - Delicious"

    def test_invalid_price_negative(self):
        """Test that negative price is rejected."""
        with pytest.raises(InvalidItemError):
            CatalogItem(item_id="item1", name="Apple", price=-1.99)

    def test_invalid_price_zero(self):
        """Test that zero price is rejected."""
        with pytest.raises(InvalidItemError):
            CatalogItem(item_id="item1", name="Apple", price=0)

    def test_invalid_price_too_large(self):
        """Test that prices exceeding maximum are rejected."""
        with pytest.raises(InvalidItemError):
            CatalogItem(item_id="item1", name="Apple", price=1_000_001)

    def test_invalid_price_not_number(self):
        """Test that non-numeric price is rejected."""
        with pytest.raises(InvalidItemError):
            CatalogItem(item_id="item1", name="Apple", price="1.99")

    def test_valid_price_as_integer(self):
        """Test that integer prices are accepted."""
        item = CatalogItem(item_id="item1", name="Apple", price=2)
        assert item.price == 2

    def test_valid_price_maximum(self):
        """Test that maximum valid price is accepted."""
        item = CatalogItem(item_id="item1", name="Apple", price=1000000)
        assert item.price == 1000000


class TestCatalog:
    """Tests for the Catalog class."""

    def test_create_empty_catalog(self):
        """Test creating an empty catalog."""
        catalog = Catalog()
        assert catalog.item_count() == 0

    def test_create_catalog_with_items(self):
        """Test creating a catalog with initial items."""
        items = {
            "item1": CatalogItem(item_id="item1", name="Apple", price=1.99),
            "item2": CatalogItem(item_id="item2", name="Banana", price=0.99),
        }
        catalog = Catalog(items)
        assert catalog.item_count() == 2

    def test_get_item_exists(self):
        """Test retrieving an existing item."""
        items = {
            "item1": CatalogItem(item_id="item1", name="Apple", price=1.99),
        }
        catalog = Catalog(items)
        item = catalog.get_item("item1")
        assert item.name == "Apple"
        assert item.price == 1.99

    def test_get_item_not_exists(self):
        """Test retrieving a non-existent item returns None."""
        catalog = Catalog()
        item = catalog.get_item("nonexistent")
        assert item is None

    def test_item_exists_true(self):
        """Test checking if item exists."""
        items = {
            "item1": CatalogItem(item_id="item1", name="Apple", price=1.99),
        }
        catalog = Catalog(items)
        assert catalog.item_exists("item1")

    def test_item_exists_false(self):
        """Test checking if non-existent item returns False."""
        catalog = Catalog()
        assert not catalog.item_exists("nonexistent")

    def test_get_all_item_ids_returns_frozenset(self):
        """Test that get_all_item_ids returns a frozenset."""
        items = {
            "item1": CatalogItem(item_id="item1", name="Apple", price=1.99),
            "item2": CatalogItem(item_id="item2", name="Banana", price=0.99),
        }
        catalog = Catalog(items)
        ids = catalog.get_all_item_ids()
        assert isinstance(ids, frozenset)
        assert len(ids) == 2

    def test_get_all_item_ids_immutable(self):
        """Test that returned item IDs cannot be modified."""
        items = {
            "item1": CatalogItem(item_id="item1", name="Apple", price=1.99),
        }
        catalog = Catalog(items)
        ids = catalog.get_all_item_ids()
        with pytest.raises(AttributeError):
            ids.add("item2")

    def test_get_all_items_returns_tuple(self):
        """Test that get_all_items returns a tuple."""
        items = {
            "item1": CatalogItem(item_id="item1", name="Apple", price=1.99),
        }
        catalog = Catalog(items)
        all_items = catalog.get_all_items()
        assert isinstance(all_items, tuple)

    def test_get_all_items_immutable(self):
        """Test that returned items tuple cannot be modified."""
        items = {
            "item1": CatalogItem(item_id="item1", name="Apple", price=1.99),
        }
        catalog = Catalog(items)
        all_items = catalog.get_all_items()
        with pytest.raises(TypeError):
            all_items[0] = None

    def test_invalid_catalog_items_not_dict(self):
        """Test that non-dict items raise error."""
        with pytest.raises(ValueError):
            Catalog(items="not a dict")

    def test_invalid_catalog_items_wrong_type(self):
        """Test that dict with non-CatalogItem values raises error."""
        with pytest.raises(ValueError):
            Catalog(items={"item1": "not a CatalogItem"})


class TestShoppingCartValidation:
    """Tests for ShoppingCart validation."""

    @pytest.fixture
    def catalog(self):
        """Create a test catalog."""
        return Catalog(
            items={
                "item1": CatalogItem(item_id="item1", name="Apple", price=1.99),
                "item2": CatalogItem(item_id="item2", name="Banana", price=0.99),
            }
        )

    def test_create_cart_valid_customer_id(self, catalog):
        """Test creating cart with valid customer ID."""
        cart = ShoppingCart(customer_id="ABC12345XY-A", catalog=catalog)
        assert cart.customer_id == "ABC12345XY-A"

    def test_create_cart_valid_customer_id_ending_q(self, catalog):
        """Test creating cart with valid customer ID ending in Q."""
        cart = ShoppingCart(customer_id="XYZ54321AB-Q", catalog=catalog)
        assert cart.customer_id == "XYZ54321AB-Q"

    def test_invalid_customer_id_wrong_format(self, catalog):
        """Test that incorrect customer ID format is rejected."""
        with pytest.raises(InvalidCustomerIdError):
            ShoppingCart(customer_id="invalid", catalog=catalog)

    def test_invalid_customer_id_lowercase(self, catalog):
        """Test that lowercase in customer ID is rejected."""
        with pytest.raises(InvalidCustomerIdError):
            ShoppingCart(customer_id="abc12345XY-A", catalog=catalog)

    def test_invalid_customer_id_missing_dash(self, catalog):
        """Test that missing dash is rejected."""
        with pytest.raises(InvalidCustomerIdError):
            ShoppingCart(customer_id="ABC12345XYA", catalog=catalog)

    def test_invalid_customer_id_wrong_ending(self, catalog):
        """Test that ending other than A or Q is rejected."""
        with pytest.raises(InvalidCustomerIdError):
            ShoppingCart(customer_id="ABC12345XY-B", catalog=catalog)

    def test_invalid_customer_id_not_string(self, catalog):
        """Test that non-string customer ID is rejected."""
        with pytest.raises(InvalidCustomerIdError):
            ShoppingCart(customer_id=123, catalog=catalog)

    def test_invalid_catalog(self, catalog):
        """Test that non-Catalog object is rejected."""
        with pytest.raises(ValueError):
            ShoppingCart(customer_id="ABC12345XY-A", catalog="not a catalog")

    def test_cart_id_auto_generated(self, catalog):
        """Test that cart ID is auto-generated if not provided."""
        cart = ShoppingCart(customer_id="ABC12345XY-A", catalog=catalog)
        assert isinstance(cart.cart_id, str)
        try:
            uuid.UUID(cart.cart_id, version=4)
        except ValueError:
            pytest.fail("Cart ID is not a valid UUID4")

    def test_cart_id_custom(self, catalog):
        """Test that custom cart ID is used if provided."""
        custom_id = str(uuid.uuid4())
        cart = ShoppingCart(
            customer_id="ABC12345XY-A", catalog=catalog, cart_id=custom_id
        )
        assert cart.cart_id == custom_id

    def test_cart_id_immutable(self, catalog):
        """Test that cart ID cannot be changed."""
        cart = ShoppingCart(customer_id="ABC12345XY-A", catalog=catalog)
        with pytest.raises(AttributeError):
            cart.cart_id = "new_id"

    def test_customer_id_immutable(self, catalog):
        """Test that customer ID cannot be changed."""
        cart = ShoppingCart(customer_id="ABC12345XY-A", catalog=catalog)
        with pytest.raises(AttributeError):
            cart.customer_id = "XYZ12345AB-Q"


class TestShoppingCartOperations:
    """Tests for ShoppingCart item operations."""

    @pytest.fixture
    def catalog(self):
        """Create a test catalog."""
        return Catalog(
            items={
                "item1": CatalogItem(item_id="item1", name="Apple", price=1.99),
                "item2": CatalogItem(item_id="item2", name="Banana", price=0.99),
                "item3": CatalogItem(item_id="item3", name="Orange", price=1.49),
            }
        )

    @pytest.fixture
    def cart(self, catalog):
        """Create a test cart."""
        return ShoppingCart(customer_id="ABC12345XY-A", catalog=catalog)

    def test_empty_cart(self, cart):
        """Test that new cart is empty."""
        assert cart.is_empty()
        assert cart.item_count() == 0
        assert cart.total_quantity() == 0

    def test_add_item_single(self, cart):
        """Test adding a single item."""
        cart.add_item("item1", 1)
        assert not cart.is_empty()
        assert cart.get_item_quantity("item1") == 1

    def test_add_item_multiple_quantity(self, cart):
        """Test adding multiple quantities of an item."""
        cart.add_item("item1", 5)
        assert cart.get_item_quantity("item1") == 5

    def test_add_item_default_quantity(self, cart):
        """Test that default quantity is 1."""
        cart.add_item("item1")
        assert cart.get_item_quantity("item1") == 1

    def test_add_item_increments_quantity(self, cart):
        """Test that adding item twice increments quantity."""
        cart.add_item("item1", 3)
        cart.add_item("item1", 2)
        assert cart.get_item_quantity("item1") == 5

    def test_add_item_not_in_catalog(self, cart):
        """Test that adding item not in catalog fails."""
        with pytest.raises(Exception):
            cart.add_item("nonexistent", 1)

    def test_add_item_invalid_quantity_negative(self, cart):
        """Test that negative quantity is rejected."""
        with pytest.raises(ValueError):
            cart.add_item("item1", -1)

    def test_add_item_invalid_quantity_zero(self, cart):
        """Test that zero quantity is rejected."""
        with pytest.raises(ValueError):
            cart.add_item("item1", 0)

    def test_add_item_invalid_quantity_too_large(self, cart):
        """Test that quantity exceeding maximum is rejected."""
        with pytest.raises(ValueError):
            cart.add_item("item1", 1_000_001)

    def test_add_item_cumulative_exceeds_maximum(self, cart):
        """Test that cumulative quantity cannot exceed maximum."""
        cart.add_item("item1", 500_000)
        with pytest.raises(ValueError):
            cart.add_item("item1", 500_001)

    def test_update_item_valid(self, cart):
        """Test updating item quantity."""
        cart.add_item("item1", 5)
        cart.update_item("item1", 10)
        assert cart.get_item_quantity("item1") == 10

    def test_update_item_to_zero_removes_item(self, cart):
        """Test that updating to zero removes item."""
        cart.add_item("item1", 5)
        cart.update_item("item1", 0)
        assert cart.item_count() == 0

    def test_update_item_not_in_cart(self, cart):
        """Test that updating non-existent item fails."""
        with pytest.raises(Exception):
            cart.update_item("item1", 5)

    def test_update_item_invalid_negative(self, cart):
        """Test that negative quantity in update is rejected."""
        cart.add_item("item1", 5)
        with pytest.raises(ValueError):
            cart.update_item("item1", -1)

    def test_update_item_too_large(self, cart):
        """Test that quantity exceeding maximum is rejected in update."""
        cart.add_item("item1", 5)
        with pytest.raises(ValueError):
            cart.update_item("item1", 1_000_001)

    def test_remove_item(self, cart):
        """Test removing an item."""
        cart.add_item("item1", 5)
        cart.remove_item("item1")
        assert cart.item_count() == 0
        assert cart.get_item_quantity("item1") == 0

    def test_remove_item_not_in_cart(self, cart):
        """Test that removing non-existent item fails."""
        with pytest.raises(Exception):
            cart.remove_item("item1")

    def test_clear_cart(self, cart):
        """Test clearing all items from cart."""
        cart.add_item("item1", 3)
        cart.add_item("item2", 2)
        cart.clear()
        assert cart.is_empty()
        assert cart.item_count() == 0

    def test_get_items_returns_copy(self, cart):
        """Test that get_items returns a copy (defensive copying)."""
        cart.add_item("item1", 5)
        items = cart.get_items()
        items["item1"] = 999
        assert cart.get_item_quantity("item1") == 5

    def test_total_quantity(self, cart):
        """Test calculating total quantity."""
        cart.add_item("item1", 3)
        cart.add_item("item2", 2)
        assert cart.total_quantity() == 5


class TestShoppingCartCost:
    """Tests for ShoppingCart cost calculations."""

    @pytest.fixture
    def catalog(self):
        """Create a test catalog."""
        return Catalog(
            items={
                "item1": CatalogItem(item_id="item1", name="Apple", price=1.99),
                "item2": CatalogItem(item_id="item2", name="Banana", price=0.99),
                "item3": CatalogItem(item_id="item3", name="Orange", price=1.49),
            }
        )

    @pytest.fixture
    def cart(self, catalog):
        """Create a test cart."""
        return ShoppingCart(customer_id="ABC12345XY-A", catalog=catalog)

    def test_total_cost_empty_cart(self, cart):
        """Test that empty cart has zero cost."""
        assert cart.get_total_cost() == 0.0

    def test_total_cost_single_item(self, cart):
        """Test cost calculation with single item."""
        cart.add_item("item1", 1)
        assert cart.get_total_cost() == 1.99

    def test_total_cost_multiple_quantity(self, cart):
        """Test cost calculation with multiple quantities."""
        cart.add_item("item1", 3)
        assert cart.get_total_cost() == 5.97

    def test_total_cost_multiple_items(self, cart):
        """Test cost calculation with multiple items."""
        cart.add_item("item1", 2)
        cart.add_item("item2", 3)
        expected = 3.98 + 2.97
        assert cart.get_total_cost() == round(expected, 2)

    def test_total_cost_after_update(self, cart):
        """Test cost recalculation after update."""
        cart.add_item("item1", 2)
        cost1 = cart.get_total_cost()
        cart.update_item("item1", 5)
        cost2 = cart.get_total_cost()
        assert cost2 > cost1

    def test_total_cost_after_remove(self, cart):
        """Test cost recalculation after remove."""
        cart.add_item("item1", 2)
        cart.add_item("item2", 1)
        cart.remove_item("item1")
        assert cart.get_total_cost() == 0.99

    def test_total_cost_precision(self, cart):
        """Test that cost is rounded to 2 decimal places."""
        result = cart.get_total_cost()
        assert len(str(result).split(".")[-1]) <= 2 if "." in str(result) else True


class TestShoppingCartImmutability:
    """Tests for immutability and defensive copying."""

    @pytest.fixture
    def catalog(self):
        """Create a test catalog."""
        return Catalog(
            items={
                "item1": CatalogItem(item_id="item1", name="Apple", price=1.99),
            }
        )

    @pytest.fixture
    def cart(self, catalog):
        """Create a test cart."""
        return ShoppingCart(customer_id="ABC12345XY-A", catalog=catalog)

    def test_cannot_modify_items_directly(self, cart):
        """Test that items dict cannot be modified directly."""
        with pytest.raises(AttributeError):
            cart._items["new_item"] = 5

    def test_defensive_copy_get_items(self, cart):
        """Test that get_items returns a defensive copy."""
        cart.add_item("item1", 5)
        items1 = cart.get_items()
        items2 = cart.get_items()
        assert items1 == items2
        assert items1 is not items2

    def test_modifications_to_returned_items_dont_affect_cart(self, cart):
        """Test that modifying returned items dict doesn't affect cart."""
        cart.add_item("item1", 5)
        items = cart.get_items()
        items["item1"] = 999
        items["fake_item"] = 10
        assert cart.get_item_quantity("item1") == 5
        assert "fake_item" not in cart.get_items()


class TestShoppingCartEdgeCases:
    """Tests for edge cases and boundary conditions."""

    @pytest.fixture
    def catalog(self):
        """Create a test catalog with many items."""
        items = {}
        for i in range(100):
            items[f"item{i}"] = CatalogItem(
                item_id=f"item{i}", name=f"Item {i}", price=float(i + 1)
            )
        return Catalog(items=items)

    @pytest.fixture
    def cart(self, catalog):
        """Create a test cart."""
        return ShoppingCart(customer_id="ABC12345XY-A", catalog=catalog)

    def test_add_many_different_items(self, cart):
        """Test adding many different items."""
        for i in range(50):
            cart.add_item(f"item{i}", 1)
        assert cart.item_count() == 50

    def test_cart_near_maximum_items(self, catalog):
        """Test cart behavior near maximum number of items."""
        cart = ShoppingCart(customer_id="ABC12345XY-A", catalog=catalog)
        for i in range(100):
            if i < 100:
                cart.add_item(f"item{i}", 1)
        assert cart.item_count() == 100

    def test_quantity_at_maximum(self, cart):
        """Test adding quantity at the maximum."""
        cart.add_item("item0", 1_000_000)
        assert cart.get_item_quantity("item0") == 1_000_000

    def test_complex_scenario(self, catalog):
        """Test a complex realistic scenario."""
        cart = ShoppingCart(customer_id="XYZ54321AB-Q", catalog=catalog)
        
        cart.add_item("item0", 2)
        cart.add_item("item1", 1)
        cart.add_item("item2", 3)
        
        assert cart.item_count() == 3
        assert cart.total_quantity() == 6
        
        cart.update_item("item1", 5)
        assert cart.total_quantity() == 10
        
        cart.remove_item("item2")
        assert cart.item_count() == 2
        
        cost = cart.get_total_cost()
        assert cost > 0


class TestGenerateCartId:
    """Tests for cart ID generation."""

    def test_generate_cart_id(self):
        """Test that generated cart ID is a valid UUID4."""
        cart_id = ShoppingCart.generate_cart_id()
        try:
            parsed_uuid = uuid.UUID(cart_id, version=4)
            assert str(parsed_uuid) == cart_id
        except ValueError:
            pytest.fail("Generated cart ID is not a valid UUID4")

    def test_generate_cart_id_uniqueness(self):
        """Test that generated cart IDs are unique."""
        ids = [ShoppingCart.generate_cart_id() for _ in range(100)]
        assert len(ids) == len(set(ids))


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
