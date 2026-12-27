"""COM server that exposes the PassGuard component (Windows, pywin32)."""

import pythoncom

from passguard import validate


class PassGuardCOM:
    """COM wrapper around passguard.validate."""

    _reg_progid_ = "PassGuard.Validator"
    _reg_clsid_ = "{28BF2C5B-99D5-43EF-A00B-8F3E0BEC6EE4}"
    _reg_desc_ = "PassGuard password strength component"
    _reg_clsctx_ = pythoncom.CLSCTX_LOCAL_SERVER
    _public_methods_ = ["Score", "Level", "Problems"]

    def Score(self, password):
        return validate(str(password)).score

    def Level(self, password):
        return validate(str(password)).level.value

    def Problems(self, password):
        return "; ".join(validate(str(password)).problems)


if __name__ == "__main__":
    from win32com.server.register import UseCommandLine

    UseCommandLine(PassGuardCOM)
