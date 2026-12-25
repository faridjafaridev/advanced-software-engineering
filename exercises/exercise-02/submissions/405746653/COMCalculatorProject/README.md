# COM Calculator Component

## Project Description
This project implements a simple Calculator Component using Python and the COM (Component Object Model) standard.

The component provides four mathematical operations:
- Addition
- Subtraction
- Multiplication
- Division

## Project Structure

- `calculator_server.py`: Defines and registers the COM component.
- `calculator_client.py`: Connects to the component and uses its methods.

## Technologies
- Python
- pywin32
- COM (Component Object Model)

## How to Run

1. Install pywin32:

   `python -m pip install pywin32`

2. Register the COM component:

   `python calculator_server.py`

3. Run the client:

   `python calculator_client.py`

## Error Handling

The component checks for division by zero and raises an error.

The client catches this error and displays an appropriate message.

## Conclusion

This project demonstrates how a Python application can provide a software component through COM and how another application can access its methods.