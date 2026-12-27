# GradeBridge

- **نام و نام خانوادگی:** پرهام نظری پورکیائی
- **شماره‌ی دانشجویی:** 405121053
- **درس:** مهندسی نرم‌افزار پیشرفته
- **استاد:** دکتر ابوطالبی
- **زبان برنامه‌نویسی و نسخه:** C# با .NET Framework 4.x (ویندوز)

A COM component written in C# (.NET Framework 4.x, Windows) that calculates a unit-weighted GPA on a 0-20 scale.

**خلاصه:** GradeBridge یک مؤلفه COM است که معدل وزنی دانشجو را حساب می‌کند و از PowerShell و VBScript قابل استفاده است.

## COM concepts

- **Component:** reusable compiled code that clients use without its source.
- **Interface:** `IGradeCalculator` is the contract clients depend on.
- **GUID:** fixed unique identifiers for the interface and class.
- **ProgID:** `GradeBridge.Calculator`, the readable name used to create the object.
- **Registration:** `regasm` records the component in the Windows registry.
- **COM Callable Wrapper:** the .NET runtime proxy that lets COM clients call managed code.

## Architecture

```mermaid
graph LR
    A[client.ps1] --> I[IGradeCalculator]
    B[client.vbs] --> I
    I --> C[GradeCalculator<br/>src/Com]
    C --> D[GradeBook and Course<br/>src/Core]
```

The component is an in-process server (DLL): it runs inside the client process.

## Contract

| Member | Behavior |
|---|---|
| `AddCourse(name, units, grade)` | Rejects an empty name, units <= 0, or a grade outside 0-20 |
| `GetAverage()` | Unit-weighted average; fails if there are no courses |
| `GetStatus()` | `Passed` if average >= 12, otherwise `Probation`; fails if there are no courses |
| `Clear()` | Removes all courses |

## Build, test, register, run

Run in PowerShell. Visual Studio is not required:

```powershell
cd GradeBridge
.\build.bat
.\test.bat
.\register.bat      # needs Administrator
powershell -ExecutionPolicy Bypass -File .\client.ps1
cscript //nologo client.vbs
.\unregister.bat    # needs Administrator
```

Expected client output:

```
Average: 16.57
Status: Passed
```

## Troubleshooting

| Problem | Fix |
|---|---|
| Administrator rights are required | Open the terminal with "Run as administrator" |
| Cannot create the object | Build and register first; use the 64-bit PowerShell and cscript |
| Build cannot overwrite a DLL | Close the windows that used the component |
| Folder was moved | Run `register.bat` again (`/codebase` stores the full path) |
| regasm warns about an unsigned assembly with `/codebase` | Expected here; the assembly has no strong name |
