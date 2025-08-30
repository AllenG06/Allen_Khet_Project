import re
from typing import Optional, Tuple, Dict, Any, List
import argparse
from pathlib import Path

coord = Tuple[int, int, int]
'#This makes the coodinates un changable '


class MoveValidator:
    Move_RE = re.compile(
        r'^\((?P<sx>\d{1,2}),(?P<sy>\d{1,2}),(?P<sz>\d{1,2})\)(?P<rotation>C|A|M\((?P<Fx>\d{1,2}),(?P<Fy>\d{1,2}),(?P<Fz>\d{1,2})\))(?P<Fire>F)|q$')
    # (from project specs) this establishes the move checker using regular expression
    # formatting however i edited the expression with my own variables'
    m = Move_RE.fullmatch
    '#created the variable so that future use is easy to read'
    # if not m:
    #     return None #group frunction to is used to retrieve match in the string

    # I set the symbol names in caps so that they cannot be changed later by accident
    SCARABS = {"╃", "╄", "╅", "╆"}
    PYRAMIDS = {"┌", "┐", "└", "┘"}
    VERTICAL_UP = {"⬅", "➡", "⬆", "⬇"}
    VERTICAL_DOWN = {"⇦", "⇧", "⇨", "⇩"}
    ANNUBIS = {"△", "▽", "◁", "▷"}
    SPHINX = {"▲", "▼", "◀", "▶"}
    PHARAOHS = {"♚", "♔"}

    # create a list of possible pieces that can deflect lazer beams
    Mirror_based = PYRAMIDS | VERTICAL_DOWN | VERTICAL_UP | SCARABS

    ClockWise = {'▲': '▶', '▶': '▼', '▼': '◀', '◀': '▲',          # sphinx
                 '△': '▷', '▷': '▽', '▽': '◁', '◁': '△',          # anubis
                 '┌': '┐', '┐': '┘', '┘': '└', '└': '┌',          # pyramids
                 '╃': '╄', '╄': '╆', '╆': '╅', '╅': '╃',          # scarabs
                 '⬆': '➡', '➡': '⬇', '⬇': '⬅', '⬅': '⬆',        # vertical up mirrors
                 '⇧': '⇨', '⇨': '⇩', '⇩': '⇦', '⇦': '⇧',        # vertical down mirrors
                 '♚': '♚', '♔': '♔', '.': '.'

                 }

    AntiCW = {a: b for b, a in ClockWise.items()}

    # initalize the constructor which will be used is this entire class
    def __init__(self, n: int, m: int, K: int, layers):
        self.n = n
        self.m = m
        self.K = K
        self.layers = layers

    def decode_cell(self, cell: str):
        inner = cell.strip()[1:-1]
        symbol, owner = inner.split(",")
        # decripts cell properly separating symbol and owner with the ', '
        return symbol, owner

    def in_bound(self, x, y, z) -> bool:
        # make sure a piece is inside the board
        if 0 <= x < self.n and 0 <= y < self.m and 0 <= z < self.K:
            # The 0 <= makes sure that there is atleast one
            return x, y, z

    def get_cell(self, x, y, z) -> str:
        # print(self.layers[z][y][x])
        # we map this from z to x as it is the natural order from outer to inner layer
        return self.layers[z][y][x]
    # conversions between number systems making sure to get the accurate position

    def is_empty(self, x, y, z) -> bool:
        symbol, _ = self.decode_cell(self.get_cell(x, y, z))
        return symbol == "."
    # if a cell is empty it is represented by a "."

    def owner_of(self, x, y, z):
        _, owner = self.decode_cell(self.get_cell(x, y, z))[1]
        return owner
    # Validates if a cell is owned by player 1(A), player 2 (B) or neither (N)

    def symbol_at(self, x, y, z):
        # registers what the symbol is, for later use in seeing if the piece can move or not
        symbol, _ = self.decode_cell(self.get_cell(x, y, z))[0]
        return symbol

    def adjacent(self, currentPosition: coord, FuturePosition: coord) -> bool:
        (x1, y1, z1), (x2, y2, z2) = currentPosition, FuturePosition
        return max(abs(x1 - x2), abs(y1 - y2), abs(z1 - z2)) == 1
    # validating that a move is only 1 unit in any direction

    def validateMove(self, move_str: str, current_player: int):
        # regular expression with all possible moves thus if not there it is illegl
        m = self.Move_RE.match(move_str)
        if not m:
            return False,  "Move does not conform to expected pattern"

        if move_str == "q":
            # True represent that this move is legal (quits the game)
            return True, None

        sx, sy, sz = int(m.group("sx"), m.group("sy"), m.group("sz"))
        CurrentPosition = (sx, sy, sz)

        if not self.in_bound(*CurrentPosition):
            return False, f"The move {move_str} source is out of bounds", None

        if self.is_empty(CurrentPosition):
            return False, f"The cell ({sx},{sy},{sz} is empty)"

        owner = self.owner_of(CurrentPosition)
        '#Makes sure that the owner selects one of their own pieces'
        expected_owner = "A"
        if current_player == 1:
            owner = "A"
        elif current_player == 2:
            owner = "B"
        elif owner != expected_owner:
            return False, f"Player {current_player} does not control piece ({sx},{sy},{sz})"

        symbol = self.symbol_at(*CurrentPosition)

        if symbol in self.SPHINX and m.group('Fx') is not None:
            return False, f"Piece ({sx},{sy},{sz}) cannot be moved"

        rotation = m.group("rotation")
        if rotation in ("C", "A"):
            return True, None

        # Creating the destination position(d) and all errors that must be triggered if an incorrect move is made
        Fx, Fy, Fz = int(m.group("Fx"), m.group("Fy"), m.group("Fz"))
        FuturePosition = (Fx, Fy, Fz)

        if not self.in_bound(*FuturePosition):
            return False, f"The move {move_str} destination is out of bounds"

        if symbol in self.PHARAOHS and Fz < sz:  # inequality checks that the pharaoh cannot move to a lower layer
            return False, "Pharaoh cannot be moved to a lower layer"

        if self.adjacent(FuturePosition, FuturePosition):
            return False, f"Piece at ({sx},{sy},{sz}) cannot be moved to ({Fx},{Fy},{Fz}), not adjacent"
        if self.is_empty(FuturePosition) or CurrentPosition == FuturePosition:
            return True, None

        FuturePosition_symbol = self.symbol_at(FuturePosition)
        if symbol in self.SCARABS:
            if (FuturePosition_symbol in self.Mirror_based) or (FuturePosition in self.ANNUBIS):
                return True, None
            return False, f"Piece at ({sx},{sy},{sz}) cannot be moved to ({Fx},{Fy},{Fz}), invalid scarab swap"

        return False, f"Piece at ({sx},{sy},{sz}) cannot be moved to ({Fx},{Fy},{Fz}), destination is alreaFy occupied"
    # to run the code marking_script.py --batch x.src/ test...... (what tests to run)
