from inventory import InventoryComponent, Product

inv = InventoryComponent()
inv.add_product(Product(1, "Laptop", 45000000, 5))
inv.add_product(Product(2, "Mouse", 500000, 20))


def check(title, ok):
    print("[PASS]" if ok else "[FAIL]", title)


check("Reserve 2 laptops", inv.reserve(1, 2))
check("Stock is now 3", inv.find_by_id(1).stock == 3)
check("Reject over-order", not inv.reserve(1, 10))
check("Reject negative quantity", not inv.reserve(2, -1))
check("Unknown product is None", inv.find_by_id(99) is None)
