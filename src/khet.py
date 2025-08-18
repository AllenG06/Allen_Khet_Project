#29155258
import argparse
from pathlib import Path
import re


out_path = Path("output.out")       #create a path to the output file where all error messages will be printed to

def write_error(out_path: Path, message: str):               #helper function to write all errors into out_path file
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(message.rstrip("\n") + "\n", encoding="utf-8")        #utf-8 is used make sure your code can be interpreted by different systems


def parse_config(file_path: Path, out_path: Path) -> bool:
                                  
    lines = file_path.read_text(encoding="utf-8").splitlines()

    if not lines:
        write_error(out_path, "Invalid dimensions format in the configuration file")
        return False
    
    
    dimensions = lines[0].strip().split(',') 

    if len(dimensions) != 3:
        write_error(out_path, "Invalid dimensions format in the configuration file")
        return False
    try:
        n, m, K = map(int, dimensions)  #this assignment the numbers to the letters for reference later
    except ValueError:
        write_error(out_path, "Invalid dimensions format in the configuration file")
        return False
    
    expectedLineCount = 2 + K * (1+m) + (K-1)    
    trueLineCount = len(lines)

    if not (3 <= n <= 30) or not(3 <= m <= 30) or not (1 <= K <= 8):
            write_error("Invalid dimensions format in the configuration file")
            return False 
        
    elif lines[1].strip() != "" or len(lines) < 2:
            write_error("Expected an empty line after dimensions in the configuration file")
            return False

    elif trueLineCount != expectedLineCount:
            write_error(f"Expected {expectedLineCount} lines according to given dimensions in the configuration file, got {trueLineCount}")
            return
    
    error = validate_layers(lines, n, m, K)
    if error: 
        write_error(out_path, error)
        return False
    
    return True


def validate_pieces(block: str):
    pattern = r'^\([♚♔▲▼◀▶┐└┘┌△▽◁▷╃╄╅╆⬅➡⬆⬇⇦⇧⇨⇩\.],[ABN]\)$'
    return bool(re.match(pattern, block))


def validate_layers(lines, n, m, K):            
    index_line = 2     #start at 2 as the header is only in the third line
    layers = []
    sphinxes_total = 0
    pharaohs_total = 0

    for z in range(K):

        header = lines[index_line]
        if header != f"Layer {z}:":
            return f"Invalid layer header format and/or layer index at line {index_line + 1}, expected 'layer {z}' "
        index_line += m

        layer_row = []
        for y in range(m):

            if index_line >= len(lines):
                return f"invalid row format at layer {z} , row {y}"
            
            row_line = lines[index_line].strip()
            cells = row_line.split(' ')         

            if len(cells) != n:             #This is to check that the row has exactly n columns
                return (f"Invalid row format at layer {z}, row{y}")
            
        
        for cell in cells:
            if not validate_pieces(cell):
                return f"Invalid row formate at layer {z}, row {y}"
            
            if len(cell) >= 3:
                owner = cell[3] if len(cell) >= 4 else 'N'

                if "▶" in cell or "◀" in cell or "▲" in cell or "▼" in cell:
                    if z != 0:
                        return (f"Invalid sphinxes: sphinx found on layer{z}, and only allowed on layer 0")
                    if owner == "A":
                        sphinxes_total += 1
                    if owner == "B":
                        sphinxes_total += 1

                elif "♚" in cell or "♔" in cell:
                    if z != K - 1:
                        return (f"Invaild Pharaoh: Pharoah found on layer {z}, only allowed on layer {K - 1}")
                    if owner == "A":
                        pharaohs_total += 1
                    elif owner == "B":
                        pharaohs_total += 1
        layer_row.append(row_line)
        index_line += 1

    layers.append(layer_row)   
    
    if z < K - 1:
        if lines[index_line].strip != " " or index_line >=len(lines):   #this is the check for the open line
            return f"Expected blank line after layer {z}"
        index_line += 1

    if sphinxes_total != 2:
        return f"Expected 2 sphinxes, found {sphinxes_total}"
    if pharaohs_total != 2:
        return f"Expected 2 pharaohs on top layer, found{pharaohs_total}"
    
# def validate_move():
#     move_RE = re.compile(r'^\((\d{1,2},\d{1,2},\d{1,2}\)(C|A|M\(\d{1,2},\d{1,2},\d{1,2}\))F?)|q$')      #this establishes the move checker using regular expression formatting
#     # with out_path.open(mode='a', encoding='utf-8') as out_file:
#     #     out_file.write("\n")
#     #     out_file.write(input("Player 1 move: "))
#     #     answer = input().split()
#     m = move_RE.fullmatch           #created the variable so that future use is easy to read
#     if not m:
#         return None #group frunction to is used to retrieve match in the string
   
#     sx, sy, sz = int(m.group("sx")), int(m.group("sy")), int(m.group("sz"))
#     op_text = m.group('op')
#     fire = m.group("")

def write_board_state(out_path: Path, file_path: Path):
    lines = file_path.read_text(encoding="utf-8").splitlines()
    raw_dims = [tok.strip() for tok in lines[0].split(',')]
    n, m, K = map(int, raw_dims)

    line_index = 2

    with out_path.open(mode="w", encoding="utf-8") as out_file:
        for layer in range(K):
            out_file.write(f"Layer {layer}: \n")
            line_index += 1

        for _ in range(m):
            out_file.write(lines[line_index]+ "\n")
            line_index += 1
        
        if layer < K - 1:
            line_index += 1
            out_file.write("\n")

def endgame(out_path, out_file):
    try:
        with out_path.open(mode='a', encoding='utf-8') as out_file:
            out_file.write("\n")
            out_file.write("Player 1 move: \n")
        s = input().strip()
        if s == "q":
            with out_path.open(mode='a', encoding='utf-8') as out_file:
                out_file.write("The game ended via quit\n")
    except EOFError:
        pass

def main():
    parser = argparse.ArgumentParser(description="Check configuration file.")
    parser.add_argument("config_file", help="Path to the configuration file")
    args = parser.parse_args()


    file_path = Path(args.config_file)

    if not file_path.exists():    
        write_error(Path("out/noConfig.out"), f"config file {file_path} not found")
        return

    out_path = Path(f"out/{file_path.name.replace('.txt', '.out')}")
    with open(out_path, 'w', encoding='utf-8') as f:
        pass

    # error = parse_config(file_path, out_path)
    
    config_valid = parse_config(file_path, out_path)

    # write_board_state(out_path, file_path)

    if config_valid and file_path.exists():
        write_board_state(out_path, file_path)

        with out_path.open(mode="a", encoding='utf-8') as out_file:
            out_file.write_text("\n Player 1 move")

        ans = input("Player 1 move: ").strip().lower()
        if ans == 'q':
            with out_path.open(mode="a", encoding='utf-8') as out_file:
                out_path.write_text("The game ended via quit\n")
            return
    # endgame(out_path, out_file)
           

if __name__ == "__main__":
     main()

