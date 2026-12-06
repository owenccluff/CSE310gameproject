# Tiny Seeking the Pearl Adventure

Tiny Seeking the Pearl Adventure is a 2D platformer built with Python and
Arcade. Move the character through the level, collect items, and track your
score. The game includes easy and hard modes, a scrolling camera, platform
physics, and character animation while collecting a pearl.

## Run the game

Run these commands from the repository root:

```powershell
.\venv\Scripts\Activate.ps1
python project/main.py
```

The menu offers two modes:

- Press `E` for easy mode, which includes invisible boundary walls.
- Press `H` for hard mode, which does not include those boundary walls.

### Controls

- `A`/`Left Arrow`: move left
- `D`/`Right Arrow`: move right
- `W`/`Up Arrow`: jump
- `R`: reset the current level
- `Esc`: return to the menu

Collecting an item removes it from the level and increases the score by one.

## Build a Windows executable

The repository includes a PyInstaller specification. From the repository root,
run:

```powershell
.\venv\Scripts\Activate.ps1
python -m PyInstaller --clean SeekingThePearl.spec
```

The executable is created at `dist/SeekingThePearl.exe`. The build spec also
packages the assets in `project/assets`.

## Development environment

- Python 3.12
- Arcade 3.3.3
- PyInstaller 6.22.3 (only needed to create the executable)

To create an equivalent environment without using the included virtual
environment:

```powershell
py -3.12 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install arcade==3.3.3 pyinstaller==6.22.3
```

## Project structure

- `project/main.py`: game entry point and gameplay code
- `project/assets/`: character, collectible, and background images
- `SeekingThePearl.spec`: PyInstaller build configuration
- `dist/SeekingThePearl.exe`: prebuilt Windows executable

## Reference

- [Arcade documentation](https://api.arcade.academy/)
