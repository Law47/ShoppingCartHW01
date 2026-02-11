"""
Shopping Cart module for managing user shopping carts.

Provides the ShoppingCart class with full validation, immutability,
and defensive copying to ensure data integrity.
"""

import uuid
import re
from typing import Dict, Optional
from copy import deepcopy

from catalog import Catalog, CatalogItem


CUSTOMER_ID_PATTERN = re.compile(r"^[A-Z]{3}\d{5}[A-Z]{2}-[AQ]$")
MAX_ITEM_QUANTITY = 1000000
MIN_ITEM_QUANTITY = 0
MAX_ITEMS_IN_CART = 10000


class InvalidCustomerIdError(Exception):
    """Raised when a customer ID is invalid."""
    pass


class InvalidItemError(Exception):
    """Raised when an item operation is invalid."""
    pass


class ShoppingCart:
    """
    Immutable shopping cart for customers.

    A shopping cart holds items with quantities and provides methods to
    add, update, and remove items. The cart ID and customer ID are immutable.
    All item modifications maintain data integrity through validation.

    Attributes:
        cart_id: Unique UUID4 identifier (immutable)
        customer_id: Customer identifier in format XXX#####XX-[AQ] (immutable)
    """

    def __init__(
        self,
        customer_id: str,
        catalog: Catalog,
        cart_id: Optional[str] = None
    ):
        """
        Initialize a shopping cart.

        Args:
            customer_id: Customer ID in format XXX#####XX-[AQ] (3 letters, 5 digits,
                        2 letters, dash, A or Q)
            catalog: The Catalog instance for validating items
            cart_id: Optional UUID4 as string. If not provided, generates a new one

        Raises:
            InvalidCustomerIdError: If customer_id format is invalid
            ValueError: If catalog is invalid
        """
        self._cart_id = str(cart_id) if cart_id else str(uuid.uuid4())
        self._validate_cart_id()

        self._customer_id = customer_id
        self._validate_customer_id()

        if not isinstance(catalog, Catalog):
            raise ValueError("Catalog must be a Catalog instance")
        self._catalog = catalog

        self.__items: Dict[str, int] = {}

    def __setattr__(self, name: str, value: object) -> None:
        if name in {"_cart_id", "_customer_id"} and hasattr(self, name):
            raise AttributeError(f"{name} is immutable")
        super().__setattr__(name, value)

    @staticmethod
    def generate_cart_id() -> str:
        """
        Generate a new unique cart ID using UUID4.

        Returns:
            A new UUID4 string
        """
        return str(uuid.uuid4())

    def _validate_cart_id(self) -> None:
        """Validate cart ID is a valid UUID4."""
        try:
            uuid.UUID(self._cart_id, version=4)
        except (ValueError, AttributeError):
            raise ValueError("Invalid cart ID: must be a valid UUID4")

    def _validate_customer_id(self) -> None:
        """
        Validate customer ID format.

        Expected format: 3 uppercase letters, 5 digits, 2 uppercase letters,
        dash, and either 'A' or 'Q'.
        Example: ABC12345XY-A
        """
        if not isinstance(self._customer_id, str):
            raise InvalidCustomerIdError("Customer ID must be a string")

        if not CUSTOMER_ID_PATTERN.match(self._customer_id):
            raise InvalidCustomerIdError(
                f"Invalid customer ID format: '{self._customer_id}'. "
                "Expected: 3 letters, 5 numbers, 2 letters, dash, then A or Q. "
                "Example: ABC12345XY-A"
            )

    @property
    def cart_id(self) -> str:
        """Get the immutable cart ID."""
        return self._cart_id

    @property
    def customer_id(self) -> str:
        """Get the immutable customer ID."""
        return self._customer_id

    def get_items(self) -> Dict[str, int]:
        """
        Get a copy of items in the cart (defensive copy).

        Returns:
            A dictionary mapping item_id to quantity.
            Modifications to this dictionary do not affect the cart.
        """
        return deepcopy(self.__items)

    def get_item_quantity(self, item_id: str) -> int:
        """
        Get the quantity of a specific item.

        Args:
            item_id: The ID of the item

        Returns:
            The quantity, or 0 if not in cart
        """
        return self.__items.get(item_id, 0)

    def add_item(self, item_id: str, quantity: int = 1) -> None:
        """
        Add an item to the cart or increase its quantity.

        Args:
            item_id: The ID of the item to add
            quantity: The quantity to add (must be positive)

        Raises:
            InvalidItemError: If item_id is invalid, item not in catalog,
                            or quantity is invalid
            ValueError: If operation would exceed bounds
        """
        self._validate_item_id(item_id)
        self._validate_quantity(quantity)

        if not self._catalog.item_exists(item_id):
            raise InvalidItemError(
                f"Item '{item_id}' is not in the catalog and cannot be added"
            )

        new_quantity = self.__items.get(item_id, 0) + quantity

        if new_quantity > MAX_ITEM_QUANTITY:
            raise ValueError(
                f"Total quantity for item '{item_id}' would exceed "
                f"maximum of {MAX_ITEM_QUANTITY}"
            )

        if len(self.__items) >= MAX_ITEMS_IN_CART and item_id not in self.__items:
            raise ValueError(
                f"Cart cannot hold more than {MAX_ITEMS_IN_CART} different items"
            )

        self.__items[item_id] = new_quantity

    def update_item(self, item_id: str, quantity: int) -> None:
        """
        Update the quantity of an item in the cart.

        Args:
            item_id: The ID of the item to update
            quantity: The new quantity (must be non-negative)

        Raises:
            InvalidItemError: If item_id is invalid or item not in cart
            ValueError: If quantity is invalid or exceeds bounds
        """
        self._validate_item_id(item_id)
        self._validate_quantity(quantity, allow_zero=True)

        if item_id not in self.__items:
            raise InvalidItemError(
                f"Item '{item_id}' is not in the cart"
            )

        if quantity > MAX_ITEM_QUANTITY:
            raise ValueError(
                f"Quantity exceeds maximum of {MAX_ITEM_QUANTITY}"
            )

        if quantity == 0:
            del self.__items[item_id]
        else:
            self.__items[item_id] = quantity

    def remove_item(self, item_id: str) -> None:
        """
        Remove an item from the cart completely.

        Args:
            item_id: The ID of the item to remove

        Raises:
            InvalidItemError: If item is not in the cart
        """
        self._validate_item_id(item_id)

        if item_id not in self.__items:
            raise InvalidItemError(
                f"Item '{item_id}' is not in the cart"
            )

        del self.__items[item_id]

    def get_total_cost(self) -> float:
        """
        Calculate the total cost of all items in the cart.

        Returns:
            Total cost as a float (sum of item prices * quantities)
        """
        total = 0.0

        for item_id, quantity in self.__items.items():
            item = self._catalog.get_item(item_id)
            if item is None:
                raise RuntimeError(
                    f"Item '{item_id}' in cart but not in catalog"
                )
            total += item.price * quantity

        return round(total, 2)

    def is_empty(self) -> bool:
        """Check if the cart is empty."""
        return len(self.__items) == 0

    def item_count(self) -> int:
        """Get the number of different items in the cart."""
        return len(self.__items)

    def total_quantity(self) -> int:
        """Get the total quantity of all items in the cart."""
        return sum(self.__items.values())

    def clear(self) -> None:
        """Remove all items from the cart."""
        self.__items.clear()

    @property
    def _items(self) -> Dict[str, int]:
        """Prevent direct access to internal items mapping."""
        raise AttributeError("Direct access to items is not allowed")

    def _validate_item_id(self, item_id: str) -> None:
        """Validate item ID format."""
        if not isinstance(item_id, str) or not item_id.strip():
            raise InvalidItemError("Item ID must be a non-empty string")

        if len(item_id) > 100:
            raise InvalidItemError("Item ID cannot exceed 100 characters")

    def _validate_quantity(self, quantity: int, allow_zero: bool = False) -> None:
        """
        Validate item quantity.

        Args:
            quantity: The quantity to validate
            allow_zero: If True, zero is allowed

        Raises:
            ValueError: If quantity is invalid
        """
        if not isinstance(quantity, int):
            raise ValueError("Quantity must be an integer")

        min_val = 0 if allow_zero else 1
        if quantity < min_val:
            raise ValueError(
                f"Quantity must be at least {min_val}"
            )

        if quantity > MAX_ITEM_QUANTITY:
            raise ValueError(
                f"Quantity cannot exceed {MAX_ITEM_QUANTITY}"
            )

    def __repr__(self) -> str:
        """String representation of the cart."""
        return (
            f"ShoppingCart(cart_id={self._cart_id}, "
            f"customer_id={self._customer_id}, "
            f"items={len(self.__items)})"
        )


__all__ = ["Catalog", "CatalogItem", "ShoppingCart", "InvalidCustomerIdError"]
