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

    Mirror_based = PYRAMIDS | VERTICAL_DOWN | VERTICAL_UP | SCARABS #create a list of possible pieces that can deflect lazer beams

    ClockWise = {'▲':'▶','▶':'▼','▼':'◀','◀':'▲',          # sphinx
    '△':'▷','▷':'▽','▽':'◁','◁':'△',          # anubis
    '┌':'┐','┐':'┘','┘':'└','└':'┌',          # pyramids
    '╃':'╄','╄':'╆','╆':'╅','╅':'╃',          # scarabs
    '⬆':'➡','➡':'⬇','⬇':'⬅','⬅':'⬆',        # vertical up mirrors
    '⇧':'⇨','⇨':'⇩','⇩':'⇦','⇦':'⇧',        # vertical down mirrors
    '♚':'♚','♔':'♔','.' :'.'
        
    }
    
    AntiCW = {a:b for b,a in ClockWise.items()}

    def __init__(self, n: int, m: int, K: int, layers):         #initalize the constructor which will be used is this entire class
        self.n = n
        self.m = m
        self.K = K
        self.layers = layers

    def in_bound(self, x, y, z)-> bool:    #make sure a piece is inside the board
        if 0 <= x < self.n and 0 <= y < self.m and 0 <= z < self.K:  #The 0 <= makes sure that there is atleast one
            return x, y, z
    
    def decode_cell(self, cell: str) -> Tuple[str, str]: 
        inner = cell.strip()[1:-1]
        symbol, owner = inner.split(",")  #decripts cell properly separating symbol and owner with the ','
        return symbol, owner
    
    def get_cell(self, position: coord) -> str:
        x, y, z = position
        #print(self.layers[z][y][x])
        return self.layers[z][y][x]      #conversions between number systems making sure to get the accurate position
    
    def is_empty(self, position: coord) -> bool:
        symbol = self.decode_cell(self.get_cell(position))
        return symbol == "."                #if a cell is empty it is represented by a "."

    def owner_of(self, position: coord):
        return self.decode_cell(self.get_cell(position))[1]  #Validates if a cell is owned by player 1(A), player 2 (B) or neither (N)
    
    def symbol_at(self, position: coord):
        return self.decode_cell(self.get_cell(position))[0]  #registers what the symbol is, for later use in seeing if the piece can move or not
    
    def adjacent(self, currentPosition: coord, FuturePosition: coord) -> bool:
        (x1, y1, z1), (x2, y2, z2) = currentPosition, FuturePosition
        return max(abs(x1 - x2), abs(y1 - y2), abs(z1 - z2)) <= 1 # validating that a move is only 1 unit in any direction
    
    def validateMove(self, move_str: str, current_Player: int):
        m = self.Move_RE(move_str)#regular expression with all possible moves thus if not there it is illegl
        if not m:
            return  "Move does not conform to expected patter"
        
        if move_str == "q":
            return True #True represent that this move is legal (quits the game)
        
        sx, sy, sz = int(m.group("sx"), m.group("sy"), m.group("sz"))  #s is used as to denote the Starting position
        F = m.group("F")  #letter F represents the move of firing the lazer
        C = m
        CurrentPosition = (sx,sy, sz)

        if not self.in_bound(*CurrentPosition):
            return False, f"The move {move_str} source is out of bounds", None
        
        if self.is_empty(CurrentPosition):
            return False, f"The cell ({sx},{sy},{sz} is empty)"
        
        owner = self.owner_of(CurrentPosition) #Makes sure that the owner selects one of their own pieces
        expected_owner = "A"
        if current_Player == 1:
            owner = "A"
        elif current_Player ==2:
            owner = "B"
        elif owner != expected_owner:
            return False, f"Player {current_Player} does not control piece ({sx},{sy},{sz})"
        
        symbol = self.symbol_at(CurrentPosition)

        rotation = m.group("Rotation")
        if rotation in ("C", "A"):
            return True, None
        
        dx, dy, dz = int(m.group("dx"), m.group("dy"), m.group("dz")) #Creating the destination position(d) and all errors that must be triggered if an incorrect move is made
        FuturePosition = (dx, dy, dz)

        if not self.in_bound(*FuturePosition):
            return False, f"The move {move_str} destination is out of bounds"

        if symbol in self.PHARAOHS and dz<sz: #inequality checks that the pharaoh cannot move to a lower layer
            return False, "Pharaoh cannot be moved to a lower layer"
        

        if self.adjacent(FuturePosition, FuturePosition):
            return False, f"Piece ({sx},{sy},{sz}) cannot be moved to ({dx},{dy},{dz}), not adjacent", None
        if self.is_empty(FuturePosition) or CurrentPosition == FuturePosition:
            return True
        
        FuturePosition_symbol = self.symbol_at(FuturePosition)
        if symbol in self.SCARABS:
            if (FuturePosition in self.Mirror_based) or (FuturePosition in self.ANNUBIS):
                return True
            return False, f"Piece at ({sx},{sy},{sz}) cannot be moved to ({dx},{dy},{dz}), invalid scarab swap"

        return False, f"Piece at ({sx},{sy},{sz}) cannot be moved to ({dx},{dy},{dz}), destination is already occupied"


    #to run the code marking_script.py --batch x.src/ test...... (what tests to run)