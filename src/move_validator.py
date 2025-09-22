import re
from typing import Optional, Tuple, Dict, Any, List
import argparse
from pathlib import Path
import piecelib

coord = Tuple[int, int, int]
'#This makes the coodinates un changable '


class MoveValidator:
    Move_RE = re.compile(r'^\('
                         r'(?P<sx>\d{1,2}),(?P<sy>\d{1,2}),(?P<sz>\d{1,2})\)'
                         r'(?:(?P<rotation>C|A)|(?P<M>M\('
                         r'(?P<Fx>\d{1,2}),(?P<Fy>\d{1,2}),(?P<Fz>\d{1,2})\)))?'
                         r'(?P<fire>F)?$|^q$'
                         )
# spaced the regular expression in this way to make sure pep8 line checker >80
    # (from project specs) this establishes the move checker using regular expression
    # formatting however i edited the expression with my own variables'
    m = Move_RE.match
    # if not m:
    #     raise ValueError(f"invalid format2223")
    # I set the symbol names in caps so that they cannot be changed later by accident
    SCARABS = {"╃", "╄", "╅", "╆"}
    PHARAOHS = {"♚", "♔"}
    PYRAMIDS = {"┌", "┐", "└", "┘"}
    SPHINX = {"▲", "▼", "◀", "▶"}
    VERTICAL_UP = {"⬅", "➡", "⬆", "⬇"}
    VERTICAL_DOWN = {"⇦", "⇧", "⇨", "⇩"}
    ANNUBIS = {"△", "▽", "◁", "▷"}

    # create a list of possible pieces that can deflect lazer beams
    Mirror_based = PYRAMIDS | VERTICAL_DOWN | VERTICAL_UP | SCARABS

    ClockWise = {'▲': '▶', '▶': '▼', '▼': '◀', '◀': '▲',          # sphinx
                 '△': '▷', '▷': '▽', '▽': '◁', '◁': '△',          # anubis
                 '┌': '┐', '┐': '┘', '┘': '└', '└': '┌',          # pyramids
                 '╃': '╄', '╄': '╆', '╆': '╅', '╅': '╃',          # scarabs
                 '⬆': '➡', '➡': '⬇', '⬇': '⬅', '⬅': '⬆',        # vertical up mirrors
                 '⇧': '⇨', '⇨': '⇩', '⇩': '⇦', '⇦': '⇧',        # vertical down mirrors
                 '♚': '♚', '♔': '♔', '.': '.'  # pharoah and none

                 }

    AntiCW = {a: b for b, a in ClockWise.items()}

    # initalize the constructor which will be used is this entire class
    def __init__(self, n: int, m: int, K: int, layers):
        self.n = n
        self.m = m
        self.K = K
        self.layers = layers
        # print(f"MoveValidator initialized with dimensions n={n}, m={m}, K={K}")

    def decode_cell(self, cell: str):
        # print(cell)
        inner = cell[1:-1]
        # decripts cell properly separating symbol and owner with the ', '
        parts = inner.split(",")
        symbol, owner = parts[0], parts[1]
        return symbol, owner

    def in_bound(self, x, y, z) -> bool:
        # print(f"in bound called with {(x, y, z)}")
        # make sure a piece is inside the board
        return 0 <= x < self.n and 0 <= y < self.m and 0 <= z < self.K

    def owner_of(self, x, y, z):
        _, owner = self.decode_cell(self.get_cell(x, y, z))
        return owner
    # Validates if a cell is owned by player 1(A), player 2 (B) or neither (N)

    def get_cell(self, x, y, z) -> str:
        # print(layers[z][y][x])
        # we map this from z to x as it is the natural order from outer to inner layer
        return self.layers[z][y][x]

    def is_empty(self, x, y, z) -> bool:
        symbol, _ = self.decode_cell(self.get_cell(x, y, z))
        return symbol == "."
    # if a cell is empty it is represented by a "."

    def symbol_at(self, x, y, z):
        # registers what the symbol is, for later use in seeing if the piece can move or not
        symbol, _ = self.decode_cell(self.get_cell(x, y, z))
        return symbol

    def adjacent(self, currentPosition: coord, FuturePosition: coord) -> bool:
        (x1, y1, z1), (x2, y2, z2) = currentPosition, FuturePosition
        # Allow diagonal moves (Manhattan distance = 1 or 2 for certain pieces)
        distance = abs(x1 - x2) + abs(y1 - y2) + abs(z1 - z2)
        return distance == 0 or distance == 1 or distance == 2
    # checking that a move is only 1 unit in any direction

    def validateMove(self, move_str: str, current_player: int):
        # regular expression with all possible moves thus if not there, it is illegl
        m = self.Move_RE.fullmatch(move_str.strip())
        if not m:
            return False,  "Move does not conform to expected pattern"

        # if m.group("M"):
        #     Fx_group = m.group("Fx")
        #     if Fx.group is None:
        #         return False, "Move does not conform to expecterd pattern"
        #     Fx = int(Fx_group)

        # sx = int(m.group("sx")) if m.group("sx") else 0

        if move_str == "q":
            # True represent that this move is legal (quits the game)
            return True, None

        sx = int(m.group("sx"))
        sy = int(m.group("sy"))
        sz = int(m.group("sz"))
        CurrentPosition = (sx, sy, sz)

        if not self.in_bound(*CurrentPosition):
            return False, f"The move {move_str} source is out of bounds"

        if self.is_empty(*CurrentPosition):
            return False, f"The cell ({sx},{sy},{sz}) is empty"

        owner = self.owner_of(*CurrentPosition)
        # Makes sure that the owner selects one of their own pieces
        expected_owner = "A" if current_player == 1 else "B"

        if owner != expected_owner:
            return False, f"Player {current_player} does not control piece ({sx},{sy},{sz})"

        symbol = self.symbol_at(*CurrentPosition)

        if symbol in self.SPHINX and m.group('Fx') is not None:
            return False, f"Piece ({sx},{sy},{sz}) cannot be moved"

        rotation = m.group("rotation")
        if rotation in ("C", "A"):
            return True, None

        if m.group("M") is None:
            return True, None

        # Creating the destination position(d) and all errors that must be triggered if an incorrect move is made
        Fx = int(m.group("Fx"))
        Fy = int(m.group("Fy"))
        Fz = int(m.group("Fz"))
        FuturePosition = (Fx, Fy, Fz)

        if not self.in_bound(*FuturePosition):
            return False, f"The move {move_str} destination is out of bounds"

        if symbol in self.PHARAOHS and Fz < sz:  # inequality checks that the pharaoh cannot move to a lower layer
            return False, "Pharaoh cannot be moved to a lower layer"

        if not self.adjacent(CurrentPosition, FuturePosition):
            return False, f"Piece at ({sx},{sy},{sz}) cannot be moved to ({Fx},{Fy},{Fz}), not adjacent"
        if self.is_empty(*FuturePosition) or CurrentPosition == FuturePosition:
            return True, None

        FuturePosition_symbol = self.symbol_at(*FuturePosition)
        if symbol in self.SCARABS:
            if (FuturePosition_symbol in self.Mirror_based) or (FuturePosition in self.ANNUBIS):
                return True, None
            return False, f"Piece at ({sx},{sy},{sz}) cannot be moved to ({Fx},{Fy},{Fz}), invalid scarab swap"

        return False, f"Piece at ({sx},{sy},{sz}) cannot be moved to ({Fx},{Fy},{Fz}), destination is already occupied"
    # to run the code marking_script.py --batch x.src/ test...... (what tests to run)

    # function increments beam to move in the direction based on NEWS
    def movingbeam(self, x, y, z, direction):
        if direction == "N":
            return x, y - 1, z
        elif direction == "S":
            return x, y + 1, z
        elif direction == "E":
            return x + 1, y, z
        elif direction == "W":
            return x - 1, y, z
        elif direction == "UP":
            return x, y, z + 1
        elif direction == "DOWN":
            return x, y, z - 1
        else:
            raise ValueError(f"Invalid Direction {direction}")

    # i index over each layer and row to find the spinx to know where the laser is emitted from
    def spinxPosition(self, layers, current_player):
        expected_owner = "A" if current_player == 1 else "B"
        for z, layer in enumerate(layers):
            for y, row in enumerate(layer):
                for x, cell in enumerate(row):
                    symbol, owner = self.decode_cell(cell)
                    if symbol in self.SPHINX and owner == expected_owner:
                        return x, y, z, symbol

    def fire_laser(self, layers, current_player):
        x, y, z, sphinx_symbol = self.spinxPosition(layers, current_player)

        sphinx_direction = {  # based on the orientation of the sphinx it signals which way lazer should fire
            "▲": "N",
            "▶": "E",
            "▼": "S",
            "◀": "W",
        }
        direction = sphinx_direction[sphinx_symbol]
        shift = 0
        x, y, z = self.movingbeam(x, y, z, direction)

        destroyed_positions = []
        winner = None
        # print(
        #     f"starting lser loop at postion {(x,y,z)} with in_bound={self.in_bound(x,y,z)}")

        # first check, stopping lazer fire once it travels out of bound of board
        while self.in_bound(x, y, z):
            # print("not running this inside bound")
            cell = layers[z][y][x]
            symbol, owner = self.decode_cell(cell)

            incoming_direction = piecelib.OPPOSITE[direction]
            rule = piecelib.LAZER_CHECKS.get((symbol, incoming_direction))
            if rule is None:
                # print(f"no rule or {(symbol, incoming_direction)}")
                break

            # print(
            #     f"laser at {(x,y,z)} hits {symbol} from {incoming_direction} with rule {rule}")

            if rule["result"] == "pass":
                x, y, z = self.movingbeam(x, y, z, direction)
                shift += 1  # this increments the board by one hence moving to the next cell
                continue

            # piece nullifies lazer eg anubis from front, doesnt get destroyed
            elif rule["result"] == "block":
                # print(f"lazer blocked")
                break

            # mirror pieces reflect lazer in direction based on orientation
            elif rule["result"] == "reflect":
                direction = rule["directionOut"]
                # print(f'lazer reflects to {direction}')
                x, y, z = self.movingbeam(x, y, z, direction)
                shift += 1
                continue

            # when a piece is destroyed turn ends and board appends empty
            elif rule["result"] == "destroy":
                if rule["destroyPiece"]:
                    # print(f"lazer destroys piece at {(x,y,z)}")
                    # Immediately destroy the piece on the board
                    layers[z][y][x] = "(.,N)"
                    destroyed_positions.append((x, y, z))
                    break
                if symbol in piecelib.PHOROAH and rule["end_game"]:
                    if owner == "A":
                        winner = 2
                    else:
                        winner = 1
                    break
                # Continue laser after destroying non-pharaoh pieces
                x, y, z = self.movingbeam(x, y, z, direction)
                continue
            else:
                # print("unknown laser result, stopping")
                break

        # Pieces are already destroyed immediately when hit
        # Just return the modified layers and winner
        return layers, winner
