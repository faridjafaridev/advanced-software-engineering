"""Register or unregister the temperature converter in Windows COM."""

import sys

from component.temperature_converter import TemperatureConverter


if __name__ == "__main__":
    if sys.platform != "win32":
        sys.exit("COM registration requires Windows.")

    import pythoncom
    from win32com.server.register import UseCommandLine

    # Register a local, in-process COM component (no network required).
    TemperatureConverter._reg_clsctx_ = pythoncom.CLSCTX_INPROC_SERVER

    # The same command with --unregister removes the registration.
    UseCommandLine(TemperatureConverter)
