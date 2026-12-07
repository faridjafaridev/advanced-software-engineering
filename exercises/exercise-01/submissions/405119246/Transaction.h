#pragma once

#include <string>
#include <ctime> //time and date
#include <sstream>
#include <iomanip> //ss << std::put_time(&localTime, "%Y-%m-%d %H:%M:%S");

inline std::string getCurrentTime()
{
    time_t now = time(nullptr);

    tm localTime;
    localtime_s(&localTime, &now);

    std::stringstream ss;
    ss << std::put_time(&localTime, "%Y-%m-%d %H:%M:%S");

    return ss.str();
}

class Transaction
{
public:

    int id;
    std::string customer;
    double amount;
    std::string type;
    std::string receivedTime;

    Transaction(
        int id,
        std::string customer,
        double amount,
        std::string type,
        std::string receivedTime = ""
    )
    {
        this->id = id;
        this->customer = customer;
        this->amount = amount;
        this->type = type;

        if (receivedTime == "")
            this->receivedTime = getCurrentTime();
        else
            this->receivedTime = receivedTime;
    }
};
