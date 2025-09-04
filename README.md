Allen Grootboom 29155258
khet midterm hand-in

# Khet 3D Project

Welcome to the Khet 3D project for RW144 2025!

## Project Overview
You'll be implementing a 3D strategic game where players use mirrors to direct lasers across multiple board layers to eliminate opponent pieces. This is a command-line based adaptation of the classic board game Khet with exciting vertical laser propagation mechanics.

## Getting Started

### 1. Clone Your Repository
```bash
git clone <your-repo-url>
cd <your-repo-name>
```

### 2. Project Structure
**DO NOT MODIFY THIS FOLDER STRUCTURE** - the marking system depends on it:

```
<your-repo-name>
├── .gitignore                  # Git ignore rules (explained below)
├── README.md                   # This file, replace the content with your own
├── src/
│   ├── khet.py                 # Your main program starts here
│   └── custom classes you write...
│
├── out/                        # Output files go here
├── tests/                      # Test files go here
└── stdlib-python/              # Textbook standard libraries
```

### 3. Download Test Files
- Download test folders (e.g., `soft2/`, `soft3/`, etc.) from STEMLearn
- Place them in the `./tests/public/` directory
- **DO NOT** commit these test files

### 4. Implementation Starting Point
- Start coding in `./src/khet.py` - this is your main program entry point
- Add your custom classes as separate files in the `src/` directory
- The marking script will execute: `python3 ./src/khet.py <config_file>`

## Running your project

### Your program must be able to be executed with the following commands:
```bash
# Standard mode
python3 ./src/khet.py <path_to_config_file>

# With draw detection
python3 ./src/khet.py <path_to_config_file> --draw-detection

# Forced win mode
python3 ./src/khet.py <path_to_config_file> --win-detection <depth>
```

### Run Test Suite (after downloading from STEMLearn)
```bash
# Download marking_script.py from STEMLearn first AND place it in the root directory of the project (do not commit it)
python3 marking_script.py --batch ./src ./tests/public/<handin>/<handin>.json
```

Example:
```bash
python3 marking_script.py --batch ./src ./tests/public/soft2/soft2.json
```

## About .gitignore
The `.gitignore` file tells Git which files to ignore when committing:
- `out/` - Your output files (don't commit these)
- `tests/` - Test files from STEMLearn (don't commit these)
- `__pycache__/` - Python cache files
- `*.pyc` - Compiled Python files
- etc...

This keeps your repository clean and prevents conflicts.

## Replace This README
Once you understand the setup, **replace this README.md contents** with your own project documentation.

## Additional Resources
- Full project specification can be found on STEMLearn
- Test examples and expected outputs available on STEMLearn

**Good luck!**\
\
\
*Author of README: Z von Ludwig*