class BankAccount:
    accounts = {}
    next_id = 1001

    def __init__(self, owner):
        self.account_id = BankAccount.next_id
        self.owner = owner
        self.__balance = 0

        BankAccount.accounts[self.account_id] = self
        BankAccount.next_id += 1

    def deposit(self, amount):
        if amount <= 0:
            return False
        self.__balance += amount
        return True

    def withdraw(self, amount):
        if amount <= 0 or amount > self.__balance:
            return False
        self.__balance -= amount
        return True

    def get_balance(self):
        return self.__balance

    def transfer(self, target, amount):
        if target is self:
            return False
        if self.withdraw(amount):
            target.deposit(amount)
            return True
        return False

    def show_info(self):
        print("Account ID:", self.account_id)
        print("Owner:", self.owner)
        print("Balance:", self.__balance)

    @classmethod
    def find_account(cls, account_id):
        return cls.accounts.get(account_id)

    @classmethod
    def show_all(cls):
        for account in cls.accounts.values():
            account.show_info()
            print("-" * 20)


def get_account():
    account_id = int(input("Enter account ID: "))
    account = BankAccount.find_account(account_id)

    if account is None:
        print("Account not found.")

    return account


while True:
    print("\n--- Bank Management System ---")
    print("1. Create account")
    print("2. Deposit")
    print("3. Withdraw")
    print("4. Transfer")
    print("5. Show account")
    print("6. Show all accounts")
    print("7. Exit")

    choice = input("Choose an option: ")

    if choice == "1":
        name = input("Enter owner name: ")
        account = BankAccount(name)
        print("Account created. ID:", account.account_id)

    elif choice == "2":
        account = get_account()
        if account:
            amount = float(input("Enter amount: "))
            if account.deposit(amount):
                print("Deposit successful.")
            else:
                print("Invalid amount.")

    elif choice == "3":
        account = get_account()
        if account:
            amount = float(input("Enter amount: "))
            if account.withdraw(amount):
                print("Withdrawal successful.")
            else:
                print("Withdrawal failed.")

    elif choice == "4":
        print("Source account:")
        source = get_account()
        print("Target account:")
        target = get_account()

        if source and target:
            amount = float(input("Enter amount: "))
            if source.transfer(target, amount):
                print("Transfer successful.")
            else:
                print("Transfer failed.")

    elif choice == "5":
        account = get_account()
        if account:
            account.show_info()

    elif choice == "6":
        BankAccount.show_all()

    elif choice == "7":
        print("Goodbye!")
        break

    else:
        print("Invalid option.")