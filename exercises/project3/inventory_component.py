class InventoryComponent:
    def __init__(self):
        self.quantity = 0

    def add_stock(self, amount):
        self.quantity += amount

    def remove_stock(self, amount):
        if amount <= self.quantity:
            self.quantity -= amount
            return True
        return False

    def get_stock(self):
        return self.quantity