from inventory_component import InventoryComponent

inventory = InventoryComponent()

while True:
    print("\n1. Add stock")
    print("2. Remove stock")
    print("3. Show stock")
    print("4. Exit")

    choice = input("Choose an option: ")

    if choice == "1":
        amount = int(input("Enter amount: "))
        if amount > 0:
            inventory.add_stock(amount)
            print("Stock added.")
        else:
            print("Invalid amount.")

    elif choice == "2":
        amount = int(input("Enter amount: "))
        if amount <= 0:
            print("Invalid amount.")
        elif inventory.remove_stock(amount):
            print("Stock removed.")
        else:
            print("Not enough stock.")

    elif choice == "3":
        print("Current stock:", inventory.get_stock())

    elif choice == "4":
        break

    else:
        print("Invalid option.")