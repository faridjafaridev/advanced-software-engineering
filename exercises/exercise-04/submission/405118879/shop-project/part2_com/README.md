# Software Component Implementation Using COM

## Introduction

The purpose of this exercise is to understand the concept of Software Components and gain practical experience in implementing a software component using a standard component model.

In this project, **COM (Component Object Model)** is used to implement a component named `PriceCalculator`, which provides operations for calculating the subtotal, discount, and final purchase amount.

The main objective is not simply to implement a calculator, but to create an independent software component that can be accessed by different applications, even those written in different programming languages, through a well-defined interface.

## Technologies and Tools

- Python
- PyWin32
- COM (Component Object Model)
- PowerShell
- Windows

## Project Structure

| File | Description |
|---|---|
| `price_com.py` | Implements the COM component and defines its public methods. |
| `client.py` | A Python client that calls the COM component. |
| `client.ps1` | A PowerShell client that calls the same COM component. |

## PriceCalculator Component

The component provides three main methods:

### 1. Subtotal

Calculates the initial purchase amount based on the unit price and product quantity.

### 2. Discount

Calculates the discount amount based on the purchase amount and discount percentage.

### 3. Total

Calculates the final purchase amount after applying the discount and adding a 10% tax.

## COM Implementation

The following COM properties are used to identify and expose the component to other applications:

- **CLSID:** A unique identifier assigned to the COM component.
- **ProgID:** A human-readable identifier used to access the component. In this project, it is `Shop.PriceCalculator`.
- **Public Methods:** Methods exposed by the component and available to client applications.
- **Registration:** Registers the component information in the Windows Registry so that client applications can locate and activate it.
- **CLSCTX_LOCAL_SERVER:** Specifies that the component runs as a separate process on the same machine (Out-of-Process).

This project uses COM Automation through the IDispatch interface to expose and invoke the component's methods.

## Requirements

- Windows operating system
- Python installed
- PyWin32 library

Install PyWin32 using the following command:

```bash
python -m pip install pywin32
```

To verify the installation:

```bash
python -c "import pythoncom, win32com.client; print('pywin32 OK')"
```

## How to Run

First, navigate to the project directory:

```cmd
cd /d C:\shop-project\part2_com
```

### Step 1: Register the COM Component

Open the terminal with Administrator privileges and run:

```cmd
python price_com.py
```

This command registers the component in the system, allowing client applications to locate and use it.

### Step 2: Run the Python Client

```cmd
python client.py
```

### Step 3: Run the PowerShell Client

```cmd
powershell -NoProfile -ExecutionPolicy Bypass -File client.ps1
```

## Expected Output

Python client output:

```text
Subtotal: 1500000.0
Discount: 150000.0
Total   : 1485000.0
```

PowerShell client output:

```text
Total from PowerShell: 1485000
```

## Unregistering the Component

To remove the component registration from the system, run:

```cmd
python price_com.py --unregister
```

## Conclusion

In this exercise, an independent Software Component was implemented using the COM component model.

The component exposes its functionality through a well-defined interface without requiring client applications to access its internal implementation.

By running both Python and PowerShell clients, the project demonstrates how applications written in different programming languages can interact with and reuse the same software component.

This exercise demonstrates the following concepts:

- Software Components
- Component Models
- Component Reusability
- Interface-Based Communication
- Language Interoperability
- COM Registration and Activation

**Note:** This project uses a local COM server (Local Server). Therefore, it is an implementation of COM, not DCOM. DCOM extends COM by allowing components to communicate across different computers over a network.