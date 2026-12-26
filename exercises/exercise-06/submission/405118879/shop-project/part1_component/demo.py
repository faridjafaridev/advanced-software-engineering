
from inventory import InventoryComponent, Product

inv = InventoryComponent()

inv.add_product(Product(1, "Laptop", 45000000, 5))
inv.add_product(Product(2, "Mouse", 500000, 20))


def check(title, result):
    print("[PASS]" if result else "[FAIL]", title)


check(
    "Reserve 2 laptops",
    inv.reserve(1, 2, "ORD-0001")
)

check(
    "Stock is now 3",
    inv.find_by_id(1).stock == 3
)

check(
    "Reject over-order",
    not inv.reserve(1, 10, "ORD-0002")
)

check(
    "Reject negative quantity",
    not inv.reserve(2, -1, "ORD-0003")
)

check(
    "Unknown product is None",
    inv.find_by_id(99) is None
)

check(
    "Release reservation",
    inv.release("ORD-0001")
)

check(
    "Stock restored to 5",
    inv.find_by_id(1).stock == 5
)

check(
    "Reserve again",
    inv.reserve(1, 2, "ORD-0004")
)

check(
    "Commit reservation",
    inv.commit("ORD-0004")
)

check(
    "Stock remains 3 after commit",
    inv.find_by_id(1).stock == 3
)
