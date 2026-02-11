"""
Catalog module for managing available items in the shopping system.

The Catalog provides a read-only interface for accessing items that can
be added to shopping carts. This prevents adversaries from adding arbitrary items.
"""

from dataclasses import dataclass
from typing import Dict, Optional, FrozenSet
import re


MAX_ITEM_NAME_LENGTH = 100
VALID_NAME_PATTERN = re.compile(r"^[a-zA-Z0-9\s\-_.()]+$")


class InvalidItemError(Exception):
    """Raised when an item is invalid."""
    pass


@dataclass(frozen=True)
class CatalogItem:
    """
    Immutable representation of an item in the catalog.

    Attributes:
        item_id: Unique identifier for the item
        name: Human-readable name (max 100 chars, alphanumeric + specific symbols)
        price: Price in dollars (must be positive)
    """
    item_id: str
    name: str
    price: float

    def __post_init__(self):
        """Validate item data."""
        self._validate_item_id()
        self._validate_name()
        self._validate_price()

    def _validate_item_id(self) -> None:
        """Validate item ID format."""
        if not isinstance(self.item_id, str) or not self.item_id.strip():
            raise InvalidItemError("Item ID must be a non-empty string")
        if len(self.item_id) > 100:
            raise InvalidItemError("Item ID cannot exceed 100 characters")

    def _validate_name(self) -> None:
        """Validate item name."""
        if not isinstance(self.name, str):
            raise InvalidItemError("Item name must be a string")

        if not self.name.strip():
            raise InvalidItemError("Item name cannot be empty")

        if len(self.name) > MAX_ITEM_NAME_LENGTH:
            raise InvalidItemError(
                f"Item name cannot exceed {MAX_ITEM_NAME_LENGTH} characters"
            )

        if not VALID_NAME_PATTERN.match(self.name):
            raise InvalidItemError(
                "Item name contains invalid characters. "
                "Only alphanumeric, spaces, dashes, underscores, dots, and parentheses allowed."
            )

    def _validate_price(self) -> None:
        """Validate item price."""
        if not isinstance(self.price, (int, float)):
            raise InvalidItemError("Price must be a number")

        if self.price <= 0:
            raise InvalidItemError("Price must be positive")

        if self.price > 1000000:  
            raise InvalidItemError("Price exceeds maximum allowed value")


class Catalog:
    """
    Read-only catalog of items available for purchase.

    The Catalog maintains a collection of items and provides a read-only
    interface to query them. Items can only be added during initialization
    or through a private method, preventing runtime modification.
    """

    def __init__(self, items: Optional[Dict[str, CatalogItem]] = None):
        """
        Initialize the catalog.

        Args:
            items: Dictionary mapping item_id to CatalogItem (optional)

        Raises:
            ValueError: If items is invalid
        """
        self.__items: Dict[str, CatalogItem] = {}

        if items is not None:
            if not isinstance(items, dict):
                raise ValueError("Items must be a dictionary")

            for item_id, item in items.items():
                if not isinstance(item, CatalogItem):
                    raise ValueError("All items must be CatalogItem instances")
                self.__items[item_id] = item

    def get_item(self, item_id: str) -> Optional[CatalogItem]:
        """
        Retrieve an item from the catalog.

        Args:
            item_id: The ID of the item to retrieve

        Returns:
            The CatalogItem if found, None otherwise
        """
        return self.__items.get(item_id)

    def item_exists(self, item_id: str) -> bool:
        """
        Check if an item exists in the catalog.

        Args:
            item_id: The ID of the item to check

        Returns:
            True if item exists, False otherwise
        """
        return item_id in self.__items

    def get_all_item_ids(self) -> FrozenSet[str]:
        """
        Get all item IDs in the catalog (read-only).

        Returns:
            A frozenset of all item IDs (immutable)
        """
        return frozenset(self.__items.keys())

    def get_all_items(self) -> tuple:
        """
        Get all items in the catalog (read-only copy).

        Returns:
            A tuple of all CatalogItems (immutable)
        """
        return tuple(self.__items.values())

    def item_count(self) -> int:
        """Get the number of items in the catalog."""
        return len(self.__items)

    @property
    def _items(self) -> Dict[str, CatalogItem]:
        """Prevent direct access to internal items mapping."""
        raise AttributeError("Direct access to items is not allowed")
