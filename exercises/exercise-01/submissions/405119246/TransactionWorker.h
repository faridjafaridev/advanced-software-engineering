#pragma once

#include <iostream>
#include <string>
#include <thread>
#include <atomic>
#include <chrono> //time
#include <mutex>
#include <condition_variable>
#include <vector>

#include "TransactionManager.h"
#include "BankClient.h"

class TransactionWorker
{
private:

    TransactionManager& manager;
    BankClient& client;
    std::mutex& consoleMutex;

    std::atomic<bool> running{ false };
    std::thread workerThread;

    std::mutex waitMutex;
    std::condition_variable waitCondition;

    // Background worker function
    void run()
    {
        while (running)
        {
            // Wait 10 seconds or until stop is requested
            {
                std::unique_lock<std::mutex> lock(waitMutex);

                if (waitCondition.wait_for(
                    lock,
                    std::chrono::seconds(10),
                    [this] { return !running.load(); }))
                {
                    break;
                }
            }

            if (!running)
                break;

            // Get new transactions from server
            std::string data = client.getTransactions();

            if (data.empty())
                continue;

            // Parse new transactions
            std::vector<Transaction> newTransactions =
                manager.parseTransactions(data);

            if (!newTransactions.empty())
            {
                manager.saveTransactions();

                // Protect console output
                std::lock_guard<std::mutex> lock(consoleMutex);

                std::cout << "\nNew transactions received: "
                    << newTransactions.size() << std::endl;

                manager.showTransactions(newTransactions);
            }
        }
    }

public:

    // Constructor
    TransactionWorker(
        TransactionManager& manager,
        BankClient& client,
        std::mutex& consoleMutex
    )
        : manager(manager),
        client(client),
        consoleMutex(consoleMutex)
    {
    }

    // Start background worker
    void start()
    {
        if (workerThread.joinable())
            return;

        running = true;

        workerThread = std::thread(
            &TransactionWorker::run,
            this
        );
    }

    // Stop background worker
    void stop()
    {
        running = false;

        waitCondition.notify_all();

        if (workerThread.joinable())
            workerThread.join();
    }

    // Destructor
    ~TransactionWorker()
    {
        stop();
    }
};
