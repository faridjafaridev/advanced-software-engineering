class TodoList:

    def __init__(self):
        self.tasks = []

    def add_task(self, title):
        if title.strip() == "":
            return False
        task = {"title": title.strip(), "done": False}
        self.tasks.append(task)
        return True

    def show_tasks(self):
        if len(self.tasks) == 0:
            print("The task list is empty.")
            return
        for i in range(len(self.tasks)):
            task = self.tasks[i]
            if task["done"]:
                status = "[x]"
            else:
                status = "[ ]"
            print(str(i + 1) + ". " + status + " " + task["title"])

    def mark_done(self, number):
        if number < 1 or number > len(self.tasks):
            return False
        self.tasks[number - 1]["done"] = True
        return True

    def delete_task(self, number):
        if number < 1 or number > len(self.tasks):
            return False
        self.tasks.pop(number - 1)
        return True


def read_number(message):
    text = input(message)
    if text.isdigit():
        return int(text)
    return None


def main():
    todo = TodoList()

    while True:
        print()
        print("===== To Do List Manager =====")
        print("1) Add task")
        print("2) Show task")
        print("3) Mark task as done")
        print("4) Delete task")
        print("0) Exit")

        choice = input("Enter your choice:")

        if choice == "1":
            title = input("Task title")
            if todo.add_task(title):
                print("Task added.")
            else:
                print("Title cannot be empty.")

        elif choice == "2":
            todo.show_tasks()

        elif choice == "3":
            todo.show_tasks()
            number = read_number("Task number:")
            if number is not None and todo.mark_done(number):
                print("Task marked as done.")
            else:
                print("Invalid number!")

        elif choice == "4":
            todo.show_tasks()
            number = read_number("Task number to delete:")
            if number is not None and todo.delete_task(number):
                print("Task deleted")
            else:
                print("Invalid number!")

        elif choice == "0":
            print("Goodbye.")
            break

        else:
            print("Invalid choice, please try again.")

if __name__ == "__main__":
    main()
