#29155258
import argparse
from ast import arg
from pathlib import Path
import re

 
 
out_path = Path("output.out")       #create a path to the output file where all error messages will be printed to

def write_error(out_path: Path, message: str):               #helper function to write all errors into out_path file
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(message.rstrip("\n") + "\n", encoding="utf-8")        #utf-8 is used make sure your code can be interpreted by different systems


def parse_config(file_path: Path, out_path: Path):


    if not file_path.exists():
        write_error(out_path, f"config file {file_path} not found")
        return False
                                  
    lines = file_path.read_text(encoding="utf-8").splitlines()

    if not lines:
        write_error("Invalid dimensions format in the configuration file")
        return False
    
    dimensions = lines[0].strip().split(', ')
    if not len(dimensions) != 3 or not dimensions.isdigit():
        write_error("Invalid dimensions format in the configuration file")
        return False
    
    n, m, K = map(int, dimensions)  #this assignment the numbers to the letters for reference later

    expectedLineCount = 2 + K * (1+m) + (K-1)    
    trueLineCount = len(lines)

    if not (3 <= n <= 30) or not(3 <= m <= 30) or not (1 <= K <= 8):
            write_error("Invalid dimensions format in the configuration file")
            return
        
    elif lines[1].strip() != "":
            write_error("Expected an empty line after dimensions in the configuration file")
            return

    elif trueLineCount != expectedLineCount:
            write_error(f"Expected {expectedLineCount} lines according to given dimensions in the configuration file, got {trueLineCount}")
            return
    error = validate_layers(lines, n, m, K)
    if error: 
        write_error(error)
        return

    else:
        pass

def validate_pieces(block: str):
    pattern = r'^\([♚♔▲▼◀▶┐└┘┌△▽◁▷╃╄╅╆⬅➡⬆⬇⇦⇧⇨⇩\.],[ABN]\)$'
    return bool(re.match(pattern, block))


def validate_layers(lines, n, m, K):            
    index_line = 2
    layers = []
    sphinxes_total = 0
    pharaohs_total = 0

    for z in range(K):
        header = lines[index_line].strip()
        if header != f"Layer {z}:":
             return f"Invalid layer header format at line {index_line + 1}, expected 'layer {layer}"
        index_line += 1

        layer = []
        for y in range(m):

            if index_line >= len(lines):
                return f"invalid row format at layer {layer} , row{y}"
            
            row_line = lines[index_line].strip().split()
            cells = row_line.split(' ')         #space in 

            if len(cells) != n:             #This is to check that the row has exactly n columns
                raise ValueError(f"Invalid row format at layer {z}, row{y}")
            layer.append(row_line)
        
        for cell in cells:
            if not validate_pieces(cell):
                return f"Invalid row formate at layer {layer}, row {m}"
            
            if len(cell) >= 3:
                owner = cell[3] if len(cell) >= 4 else 'N'

                if "▶" in cell or "◀" in cell or "▲" in cell or "▼" in cell:
                    if z != 0:
                        raise ValueError(f"Invalid sphinxes: sphinx found on layer{z}, and only allowed on layer 0")
                    if owner == "A":
                        sphinxes_total += 1
                    if owner == "B":
                        sphinxes_total += 1

                elif "♚" in cell or "♔" in cell:
                    if z != K - 1:
                        raise ValueError (f"Invaild Pharaoh: Pharoah found on layer {z}, only allowed on layer {K - 1}")
                    if owner == "A":
                        pharaohs_total += 1
                    elif owner == "B":
                        pharaohs_total += 1
                index_line += 1
        layers.append(layer)
    
    if layer < K - 1:
        if lines[index_line].strip != " ":
            return f"Expected blank line after layer {layer}"
        index_line += 1

    if sphinxes_total != 2:
        return f"Expected 2 sphinxes, found {sphinxes_total}"
    if pharaohs_total != 2:
        return f"Expected 2 pharaohs on top layer, found{pharaohs_total}"
    
def validate_move():
     pass

def write_board_state(out_path: Path, file_path: Path):
    lines = file_path.read_text(encoding="utf-8").splitlines()
    n, m, K = parse_config(lines[0])

    line_index = 2

    with out_path.open(mode="w", encoding="utf-8") as out_file:
        for layer in range(K):
            out_file.write(f"Layer {layer}: \n")
            line_index += 1

        for row in range(m):
            out_file.write(lines[line_index]+ "\n")
            line_index += 1
        
        if layer < K - 1:
            line_index += 1
            out_file.write("\n")

def main():
    parser = argparse.ArgumentParser(description="Check configuration file.")
    parser.add_argument("config_file", help="Path to the configuration file")
    args = parser.parse_args()


    file_path = Path(args.config_file)
    root_of_repository =  Path(__file__).resolve().parents[1]
    out_directory = root_of_repository / "out"
    
    out_path = out_directory / (file_path.with_suffix(".out").name)
    error = parse_config(file_path)
    if error:
        write_error(out_path, error)
    else:
        out_directory.mkdir(parents=True, exist_ok=True)
        out_path.write_text(file_path.write_text(encoding="utf-8"), encoding="utf-8")

    parse_config(file_path)
    
    # config_valid = parse_config(file_path, out_path)

    # if config_valid and file_path.exists():
    #     write_board_state(out_path, file_path)

    #     with out_path.open(mode="a", encoding='utf-8') as out_file:
            
    # print("hello Allen")       

if __name__ == "__main__":
     main()

