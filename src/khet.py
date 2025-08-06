#29155258
import argparse
from ast import arg
import sys
import stdio
from pathlib import Path
import csv
 
 
output_path = Path("output.out")       #create a path to the output file where all error messages will be printed to

file_path = Path(arg.config_file)

def write_error(message):               #helper function 
    with output_path.open(mode='w') as file:
        file.write(message + "\n")

def parse_config(file_path: Path):
    if not file_path.exists():
        with output_path.open(mode='w', newline=''):
            write_error((f"{file_path} not found"))
            return
                                  
    lines = file_path.read_text().splitlines()
    dimensions = lines[0].strip().split(', ')
    n, m, K = map(int, dimensions)
    expectedLineCount = 2 + K * (1+m) + (K-1)    
    trueLineCount = len(lines)

    if not (3 <= n <= 30) or not(3 <= m <= 30) or not (1 <= K <= 8):
            write_error("Invalid dimensions format in the configuration file")
            return
        
    elif lines[1].strip() != "":
            write_error("Expected an emplty line after dimensions in the configuration file")
            return

    elif trueLineCount != expectedLineCount:
            write_error(f"expected {expectedLineCount} lines according to given dimensions in the configuration file, got {trueLineCount}")
            return
    error = validate_layers(lines, n, m, K)
    if error: 
        write_error(error)
        return

    else:
        pass

def validate_layers(lines, n, m, K):            
    index_line = 2
    sphinxes_total = 0
    pharaohs_total = 0

    for layer in range(K):
        header = lines[index_line].strip()
        if header != f"Layer {layer}:":
             return f"Invalid layer header format at line {index_line + 1}, expected 'layer {layer}"
        index_line += 1

        for row in range(m):
             row_line = lines[index_line].strip()
             cells = row_line.split()

        if len(cells) != n:
             return f"Invalid row formate at layer {layer}, row{row}"
        
        for cell in cells:
            if cell.upper() == "S":
                sphinxes_total += 1
            if cell.upper() == "P" and layer != K-1:
                 pharaohs_total += 1
            if cell.upper() == "P" and layer != K-1:
                 return "Pharaoh must be on top layer"
        index_line += 1

    if layer < K - 1:
        if lines[index_line].strip !="":
            return f"Expected blank line after layer {layer}"
        index_line += 1
    if sphinxes_total != 2:
         return f"Expected 2 sphinxes, found {sphinxes_total}"
    if pharaohs_total != 2:
         return f"Expected 2 pharaohs on top layer, found{pharaohs_total}"
    return None




def main():
    parser = argparse.ArgumentParser(description="Check configuration file.")
    parser.add_argument("config_file", help="Path to the configuration file")
    args = parser.parse_args()

    file_path = Path(args.config_file)

    parse_config(file_path)
    
    error = validate_layers(lines, n, m, K, output_path):
    if error:
        with open(output_path, 'w') as f:
              f.write(error)
        return
         

if __name__ == "__main__":
     main()