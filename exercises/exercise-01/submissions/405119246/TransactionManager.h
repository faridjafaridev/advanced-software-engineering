#pragma once

#include <iostream> //cout cin endl
#include <vector>
#include <fstream> //file
#include <sstream>
#include <string>
#include <iomanip>
#include <mutex>

#include "Transaction.h"

class TransactionManager
{
private:

    std::vector<Transaction> transactions;
    mutable std::mutex transactionMutex;

    // Check duplicate transaction ID
    bool isDuplicate(int id)
    {
        for (const auto& transaction : transactions)
        {
            if (transaction.id == id)
                return true;
        }

        return false;
    }

    // Add transaction if ID is new
    bool addTransaction(const Transaction& transaction)
    {
        if (isDuplicate(transaction.id))
            return false;

        transactions.push_back(transaction);
        return true;
    }

    // Print one transaction
    void printTransaction(const Transaction& transaction) const
    {
        std::cout << "ID: " << transaction.id << std::endl;
        std::cout << "Customer: " << transaction.customer << std::endl;
        std::cout << "Amount: " << transaction.amount << std::endl;
        std::cout << "Type: " << transaction.type << std::endl;
        std::cout << "Time: " << transaction.receivedTime << std::endl;
        std::cout << "------------------------" << std::endl;
    }

public:

    // Convert server data to Transaction objects
    std::vector<Transaction> parseTransactions(const std::string& data)
    {
        std::vector<Transaction> newTransactions;

        std::stringstream dataStream(data);
        std::string line;

        while (std::getline(dataStream, line))
        {
            if (line.empty())
                continue;

            std::stringstream ss(line);

            std::string idText;
            std::string customer;
            std::string amountText;
            std::string type;
            std::string receivedTime;

            std::getline(ss, idText, '|');
            std::getline(ss, customer, '|');
            std::getline(ss, amountText, '|');
            std::getline(ss, type, '|');
            std::getline(ss, receivedTime, '|');

            try
            {
                Transaction transaction(
                    std::stoi(idText),
                    customer,
                    std::stod(amountText),
                    type,
                    receivedTime
                );

                std::lock_guard<std::mutex> lock(transactionMutex);

                if (addTransaction(transaction))
                    newTransactions.push_back(transaction);
            }
            catch (...)
            {
                std::cout << "Invalid transaction data skipped."
                    << std::endl;
            }
        }

        return newTransactions;
    }

    // Show all transactions
    void showTransactions() const
    {
        std::lock_guard<std::mutex> lock(transactionMutex);

        for (const auto& transaction : transactions)
            printTransaction(transaction);
    }

    // Show only new transactions
    void showTransactions(const std::vector<Transaction>& list) const
    {
        for (const auto& transaction : list)
            printTransaction(transaction);
    }

    // Show last transaction
    void showLastTransaction() const
    {
        std::lock_guard<std::mutex> lock(transactionMutex);

        if (transactions.empty())
        {
            std::cout << "No transactions available." << std::endl;
            return;
        }

        std::cout << "Last Transaction" << std::endl;

        printTransaction(transactions.back());
    }

    // Calculate balance
    void calculate() const
    {
        std::lock_guard<std::mutex> lock(transactionMutex);

        double deposits = 0;
        double withdrawals = 0;

        for (const auto& transaction : transactions)
        {
            if (transaction.type == "deposit")
                deposits += transaction.amount;

            else if (transaction.type == "withdraw" ||
                transaction.type == "withdrawal")
                withdrawals += transaction.amount;
        }

        std::cout << std::fixed << std::setprecision(2);

        std::cout << "Total Deposits: " << deposits << std::endl;
        std::cout << "Total Withdrawals: " << withdrawals << std::endl;
        std::cout << "Balance: " << deposits - withdrawals << std::endl;
    }

    // Find customer
    void findCustomer(const std::string& customerName) const
    {
        std::lock_guard<std::mutex> lock(transactionMutex);

        bool found = false;

        for (const auto& transaction : transactions)
        {
            if (transaction.customer == customerName)
            {
                printTransaction(transaction);
                found = true;
            }
        }

        if (!found)
            std::cout << "Customer not found." << std::endl;
    }

    // Get transaction count
    size_t count() const
    {
        std::lock_guard<std::mutex> lock(transactionMutex);

        return transactions.size();
    }

    // Save transactions
    void saveTransactions() const
    {
        std::lock_guard<std::mutex> lock(transactionMutex);

        std::ofstream file("transactions.txt");

        if (!file.is_open())
        {
            std::cout << "Could not open file for saving." << std::endl;
            return;
        }

        for (const auto& transaction : transactions)
        {
            file << transaction.id << "|"
                << transaction.customer << "|"
                << transaction.amount << "|"
                << transaction.type << "|"
                << transaction.receivedTime << "\n";
        }

        file.close();
    }

    // Load transactions
    void loadTransactions()
    {
        std::ifstream file("transactions.txt");

        if (!file.is_open())
        {
            std::cout << "No saved transactions found." << std::endl;
            return;
        }

        std::string line;

        while (std::getline(file, line))
        {
            std::stringstream ss(line);

            std::string idText;
            std::string customer;
            std::string amountText;
            std::string type;
            std::string receivedTime;

            std::getline(ss, idText, '|');
            std::getline(ss, customer, '|');
            std::getline(ss, amountText, '|');
            std::getline(ss, type, '|');
            std::getline(ss, receivedTime, '|');

            try
            {
                Transaction transaction(
                    std::stoi(idText),
                    customer,
                    std::stod(amountText),
                    type,
                    receivedTime
                );

                std::lock_guard<std::mutex> lock(transactionMutex);

                addTransaction(transaction);
            }
            catch (...)
            {
                continue;
            }
        }

        file.close();
    }
};
