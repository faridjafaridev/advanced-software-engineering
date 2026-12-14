#include <iostream>
#include <string>
#include <vector>
#include <mutex>

#include "Transaction.h"
#include "TransactionManager.h"
#include "BankClient.h"
#include "TransactionWorker.h"

using namespace std;

int main()
{
    TransactionManager manager; //create object az TransactionManager
    BankClient client; //create object az BankClient

    // Console synchronization
    mutex consoleMutex;

    // Load saved transactions
    cout << "Loading saved transactions..." << endl;

    manager.loadTransactions();

    cout << "Saved transactions: "
        << manager.count() << endl;

    // Connect to bank server
    cout << "\nConnecting to bank server..." << endl;

    string data = client.getTransactions();

    if (!data.empty())
    {
        cout << "Connection successful!" << endl;

        // Convert server data to Transaction objects
        vector<Transaction> newTransactions =
            manager.parseTransactions(data);

        // Save transactions
        manager.saveTransactions();

        cout << "New transactions received: "
            << newTransactions.size() << endl;

        manager.showTransactions(newTransactions);
    }
    else
    {
        cout << "Server connection failed!" << endl;

        if (manager.count() == 0)
        {
            cout << "No saved transactions available." << endl;
            return 1; // fail
        }

        cout << "Using saved transactions instead." << endl;
    }

    // Start background worker
    TransactionWorker worker(manager, client, consoleMutex);

    worker.start();

    cout << "\nBackground worker started." << endl;

    //menuuu
    int choice;
    while (true)
    {
        // Display menu
        {
            lock_guard<mutex> lock(consoleMutex);

            cout << "\n========== BANK MENU ==========" << endl;
            cout << "1. Show all transactions" << endl;
            cout << "2. Show last transaction" << endl;
            cout << "3. Calculate balance" << endl;
            cout << "4. Find customer" << endl;
            cout << "5. Exit" << endl;
            cout << "Enter your choice: ";
        }

        cin >> choice;

        if (choice == 1)
        {
            lock_guard<mutex> lock(consoleMutex);
            manager.showTransactions();
        }
        else if (choice == 2)
        {
            lock_guard<mutex> lock(consoleMutex);

            //last transaction
            manager.showLastTransaction();
        }
        else if (choice == 3)
        {
            lock_guard<mutex> lock(consoleMutex);

            manager.calculate();
        }
        else if (choice == 4)
        {
            string customerName;

            {
                lock_guard<mutex> lock(consoleMutex);

                cout << "Enter customer name: ";
            }

            cin >> customerName;

            {
                lock_guard<mutex> lock(consoleMutex);

                manager.findCustomer(customerName);
            }
        }
        else if (choice == 5)
        {
            break;
        }
        else
        {
            lock_guard<mutex> lock(consoleMutex);

            cout << "Invalid choice!" << endl;
        }
    }

    // Stop background worker
    worker.stop();

    cout << "\nBackground worker stopped." << endl;
    cout << "Program closed." << endl;

    return 0;
}
