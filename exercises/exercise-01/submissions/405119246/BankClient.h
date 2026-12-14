#pragma once

#include <iostream>
#include <string>
#include "httplib.h"

class BankClient
{
public:

    std::string getTransactions()
    {
        httplib::Client client("127.0.0.1", 8080); //build client
        auto response = client.Get("/transactions");

        if (!response)
        {
            std::cout << "Connection failed!" << std::endl;
            return "";
        }

        if (response->status != 200)
        {
            std::cout << "Server returned an error. Status: "
                << response->status << std::endl;

            return "";
        }

        return response->body;
    }
};
