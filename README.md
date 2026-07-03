# Khet 3D – Command Line Strategy Game

A command-line implementation of the classic **Khet** board game, developed in Python as part of the RW144 Computer Science course at Stellenbosch University.

This project recreates the strategic laser-and-mirror gameplay of Khet while extending it into a **three-dimensional playing environment**, requiring complex movement logic, laser propagation, and game state management.

---

## Project Overview

Players take turns moving and rotating pieces to redirect a laser through a multi-layer board. The objective is to strategically manipulate mirrors and other game pieces so that your laser destroys your opponent's Pharaoh while protecting your own.

The game was designed as a software engineering project with an emphasis on clean program structure, object-oriented design, and algorithmic problem solving.

---

## Features

- 3D board representation
- Turn-based gameplay
- Laser propagation across multiple board layers
- Mirror reflection mechanics
- Piece movement and rotation
- Command-line user interface
- Win detection
- Draw detection
- Configuration-based game setup

---

## Technologies Used

- Python
- Object-Oriented Programming
- Git
- Command Line Interface (CLI)

---

## Project Structure

```
src/
│── khet.py          # Main entry point
│── ...              # Supporting classes

out/                 # Output files
tests/               # Test cases
```

---

## Running the Project

Clone the repository:

```bash
git clone https://github.com/AllenG06/Allen_Khet_Project.git
```

Navigate into the project:

```bash
cd Allen_Khet_Project
```

Run the game:

```bash
python src/khet.py <configuration_file>
```

Optional modes:

```bash
python src/khet.py <configuration_file> --draw-detection
```

```bash
python src/khet.py <configuration_file> --win-detection <depth>
```

---

## What I Learned

This project significantly strengthened my understanding of:

- Object-Oriented Programming
- Designing larger multi-file Python applications
- Breaking complex problems into manageable components
- Algorithm design and implementation
- Git version control
- Debugging large codebases
- Managing game state and object interactions

---

## Future Improvements

If I continue developing this project, I would like to add:

- Graphical user interface (GUI)
- Improved game visualisation
- Artificial intelligence opponent
- Save/load functionality
- Online multiplayer support

---

## Author

**Allen Grootboom**

First-Year BDatSci Student | Stellenbosch University
