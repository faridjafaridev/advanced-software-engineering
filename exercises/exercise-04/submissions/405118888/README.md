نام و نام خانوادگی: یلدا شعبانی

شماره‌ی دانشجویی: 405118888

زبان برنامه‌نویسی و نسخه: Python 3.13, pywin32, VBScript

روش اجرای برنامه: در بخش Run توضیح داده شده است.

# Trip cost as a COM component

The trip cost component from exercise 3, wrapped in Microsoft's Component Object Model (COM). After it is registered in Windows, any language that supports COM can use it by its name, `TripCost.Calculator`. Here it is used from Python and from VBScript.

Methods: `SetPrices`, `FuelCost`, `HotelCost`, `Total`, `PerPerson`

## Run

Windows only, with Python from python.org.

```bash
python -m pip install -r requirements.txt
python com_server.py --register
```

Windows asks for permission, because registering writes to the registry. Then run the clients:

```bash
python client.py
cscript //nologo client.vbs
```

To remove the component from Windows:

```bash
python com_server.py --unregister
```

## Files

- `trip_cost/`: the component from exercise 3, unchanged
- `com_server.py`: the COM wrapper, with its class ID and name
- `client.py`, `client.vbs`: two clients in different languages
