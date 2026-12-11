# ELITE Autoclicker

A Windows Tkinter autoclicker with configurable click intervals, repeat
counts, and a global keyboard hotkey.

## Features

- Set the interval using hours, minutes, seconds, and milliseconds.
- Repeat a chosen number of clicks or continue until stopped.
- Choose a keyboard key to toggle clicking globally.
- Hotkey settings are saved per Windows user under
  `%LOCALAPPDATA%\Elite Autoclicker\settings.json`.
- Use the **Stop** button or configured hotkey to stop an infinite run.

The mouse-corner failsafe is disabled. Choose a hotkey and keep the app's
**Stop** button available before starting an infinite run.

## Run from source

Install Python 3 and then install the app dependencies:

```powershell
python -m pip install -r requirements.txt
python autoclicker.py
```

## Build the Windows executable

On Windows, install the build dependencies and run the build script:

```powershell
python -m pip install -r requirements-build.txt
.\build.bat
```

The standalone Windows executable is written to
`dist\Elite Autoclicker.exe`. The `dist` folder is excluded from Git; attach
the executable to a GitHub Release when sharing a build.
