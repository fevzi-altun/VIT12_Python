from __future__ import annotations

from copy import deepcopy
from typing import Any


class DictMethodLab:
  """Object-oriented dictionary wrapper supporting bracket access and 'in' checks."""

  def __init__(self, initial_data: dict[str, Any] | None = None) -> None:
    self._data: dict[str, Any] = dict(initial_data) if initial_data else {}

  @property
  def data(self) -> dict[str, Any]:
    """Return the underlying dictionary."""
    return self._data

  # --- Dunder / Operator Methods ---
  def __getitem__(self, key: str) -> Any:
    """Handle lab[key]; raises KeyError if the key does not exist."""
    return self._data[key]

  def __setitem__(self, key: str, value: Any) -> None:
    """Handle lab[key] = value; inserts a new key or updates an existing one."""
    self._data[key] = value

  def __delitem__(self, key: str) -> None:
    """Handle del lab[key]; removes the key or raises KeyError if missing."""
    del self._data[key]

  def __contains__(self, key: object) -> bool:
    """Handle 'key in lab'; returns True if present, False otherwise."""
    return key in self._data

  # --- Standard Dictionary Methods ---
  def demo_get(self, key: str, default: Any = None) -> Any:
    return self._data.get(key, default)

  def demo_keys(self) -> list[str]:
    return list(self._data.keys())

  def demo_values(self) -> list[Any]:
    return list(self._data.values())

  def demo_items(self) -> list[tuple[str, Any]]:
    return list(self._data.items())

  def demo_setdefault(self, key: str, default_value: Any) -> Any:
    return self._data.setdefault(key, default_value)

  def demo_update(self, incoming: dict[str, Any] | list[tuple[str, Any]]) -> None:
    self._data.update(incoming)

  def demo_pop(self, key: str, *fallback: Any) -> Any:
    if fallback:
      return self._data.pop(key, fallback[0])
    return self._data.pop(key)

  def demo_popitem(self) -> tuple[str, Any]:
    return self._data.popitem()

  def demo_clear(self) -> None:
    self._data.clear()

  def demo_shallow_copy(self) -> dict[str, Any]:
    return self._data.copy()

  def demo_deep_copy(self) -> dict[str, Any]:
    return deepcopy(self._data)

  @classmethod
  def build_from_keys(
      cls, keys: list[str], default_val: Any = None
  ) -> DictMethodLab:
    return cls(dict.fromkeys(keys, default_val))


# --- Helper Functions ---


def inspect_key(lab: DictMethodLab, key: str) -> None:
  """Demonstrate membership testing ('in') and bracket lookup ([])."""
  if key in lab:  # Invokes __contains__
    print(f"Found '{key}' -> {lab[key]}")  # Invokes __getitem__
  else:
    print(f"Key '{key}' is not in the dictionary.")


def safe_delete_key(lab: DictMethodLab, key: str) -> None:
  """Delete a key with 'del lab[key]' while handling KeyError safely."""
  try:
    del lab[key]  # Invokes __delitem__
    print(f"Deleted '{key}'.")
  except KeyError:
    print(f"Could not delete: '{key}' not found.")


def run_dunder_demo() -> None:
  """Run examples for [], 'in', assignment, and deletion."""
  lab = DictMethodLab({"BK-101": "Python Fundamentals"})

  # 1. Assignment (__setitem__)
  lab["BK-102"] = "Data Structures"
  lab["BK-101"] = "Python Fundamentals (2nd Edition)"

  # 2. Membership and lookup (__contains__, __getitem__)
  inspect_key(lab, "BK-101")
  inspect_key(lab, "BK-999")

  # 3. Deletion (__delitem__)
  safe_delete_key(lab, "BK-102")
  safe_delete_key(lab, "BK-102")  # Second attempt triggers KeyError

  print("Final state:", lab.data)



  run_dunder_demo()