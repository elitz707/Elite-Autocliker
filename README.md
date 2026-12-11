# ELITE Autoclicker

A Windows Tkinter autoclicker with configurable click intervals, repeat
counts, a global keyboard hotkey, and a manual GitHub release update check.

Current version: **1.1.0**

## Features

- Set the interval using hours, minutes, seconds, and milliseconds.
- Repeat a chosen number of clicks or continue until stopped.
- Choose a keyboard key to toggle clicking globally.
- Switch between Light and Dark themes; your choice is remembered per user.
- Select **Check for updates** to check the latest GitHub release and open its
  release page. Updates are not downloaded or installed automatically.
- Hotkey and theme settings are saved per Windows user under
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

## Publishing releases

The update checker uses the unauthenticated GitHub Releases API. The
`elitz707/Elite-Autocliker` repository must be public for users to check
updates without credentials. Review the repository and its history for
private information before making it public.

The GitHub Actions workflow in `.github\workflows\release.yml` builds and
publishes a Windows executable when a version tag is pushed. For each release:

1. Update `APP_VERSION` in `autoclicker.py` and commit the change.
2. Push a matching version tag, for example:

   ```powershell
   git tag v1.2.0
   git push origin v1.2.0
   ```

3. The workflow verifies the tag matches `APP_VERSION`, builds the EXE, and
   attaches it to a GitHub Release with generated release notes.

For the first `v1.1.0` publication, upload the current source, `.gitignore`,
README, build files, tests, and workflow to the repository, then create and
push the `v1.1.0` tag. The automated workflow requires the files to be
committed first.

## Tests

Run the update-check tests with:

```powershell
python -m unittest discover -s tests
```
