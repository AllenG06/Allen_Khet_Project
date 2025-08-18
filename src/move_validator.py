import re
from typing import Optional, Tuple, Dict, Any, List
import argparse

coord = Tuple[int, int, int] #This makes the coodinates un changable 

class MoveValidator:
    Move_RE = re.compile(r'^\((\d{1,2},\d{1,2},\d{1,2}\)(C|A|M\(\d{1,2},\d{1,2},\d{1,2}\))F?)|q$')      #this establishes the move checker using regular expression formatting
    m = Move_RE.fullmatch           #created the variable so that future use is easy to read
    # if not m:
    #     return None #group frunction to is used to retrieve match in the string
    
    SCARABS = {"╃", "╄", "╅", "╆"}      #I set the symbol names in caps so that they cannot be changed later by accident
    PYRAMIDS = {"┌", "┐", "└", "┘"}
    VERTICAL_UP = {"⬅", "➡", "⬆", "⬇"}
    VERTICAL_DOWN = {"⇦", "⇧", "⇨", "⇩"}
    ANNUBIS = {"△", "▽", "◁", "▷"}
    SPHINX = {"▲", "▼", "◀", "▶"}
    PHARAOHS = {"♚", "♔"}

    def __init__(self, n: int, m: int, K: int, layers):
        self.n = n
        self.m = m
        self.K = K
        self.layers = layers

    def in_bound(self, x, y, z)-> bool:    #make sure a piece is inside the board
        if 0 <= x < self.n and 0 <= y < self.m and 0 <= z < self.K:
            return x, y, z
    
    def decode_cell(self, cell: str) -> Tuple[str, str]: #I create this function to make the decodin process easier
        inner = cell.strip()[1:-1]
        symbol, owner = inner.split(",")
        return symbol, owner
    
    def get_cell(self, position: coord) -> str:
        x, y, z = position
        return self.layers[z][y][x]      #conversions between number systems
    
    def is_empty(self, position: coord) -> bool:
        symbol, owner = self.decode_cell(self.get_cell(position))
        return symbol == "."                #if a cell is empty it is represented by a "."

    def owner_of(self, position: coord):
        return self.decode_cell(self.get_cell(position))[1]
    
    def symbol_at(self, position: coord):
        return self.decode_cell(self.get_cell(position))[0]
    
    def adjacent(self, currentPosition: coord, movedPosition: coord) -> bool:
        (x1, y1, z1), (x2, y2, z2) = currentPosition, movedPosition
        return max(abs(x1 - x2), abs(y1 - y2), abs(z1 - z2)) <= 1 # validating that a move is only 1 unit in any direction
    
    def validateMove(self, move_str: str, current_Player: int):
        m = self.Move_RE(move_str)
        if not m:
            return False, "Move does not conform to expected patter", None
        
        if move_str == "q":
            return True
    #to run the code marking_script.py --batch x.src/ test...... (what tests to run)