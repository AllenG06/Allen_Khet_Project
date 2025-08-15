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

    def in_bound(self, x, y, z)-> bool:     #make sure a piece is inside the board
        return 0 <= x < self.n and 0 <= y < self.m and 0 <= z < self.K
    
    def decode_cell(self, cell: str) -> Tuple[str, str]:
        inner = cell.strip()[1:-1]
        symbol, owner = inner.split(",")
        return symbol, owner
    
    def get_cell(self, position: coord) -> str:
        x, y, z = position
        return self.layers[z][y][x]      #conversions between number systems
    
    def is_empty(self, position: coord) -> bool:
        symbol, owner = self.decode_cell(self.get_cell(position))
        return symbol == "."

    def owner_of(self, position: coord):
        return self.decode_cell(self.get_cell(position))[1]
    
    def symbol_at(self, position: coord):
        return self.decode_cell(self.get_cell(position))[0]
    
    #to run the code marking_script.py --batch .src/ test...... (what tests to run)