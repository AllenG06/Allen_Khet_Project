# 29155258
import argparse
from pathlib import Path
import re
from move_validator import MoveValidator

# create a path to the out folder creating an output file where all error messages will be printed to
out_path = Path("out/output.out")


# helper function allowing me to write all errors into out_path file
def write_error(out_path: Path, message: str):
    """ 

    Args:
        out_path (Path): _description_
        message (str): _description_
    """
    out_path.parent.mkdir(parents=True, exist_ok=True)
    # utf-8 is used make sure your code can be interpreted by different systems
    out_path.write_text(message.rstrip("\n") + "\n", encoding="utf-8")


# main functon for all configuration errors
def parse_config(file_path: Path, out_path: Path) -> bool:
    """_summary_

    Args:
        file_path (Path): _description_
        out_path (Path): _description_

    Returns:
        bool: _description_
    """

    # before any tests are done splitline() function allows me to
    try:
        lines = file_path.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        write_error(out_path, f"config file {file_path} not found")
        return False

    if not lines or not re.fullmatch(r"\s*\d+\s*,\s*\d+\s*,\s*\d+\s*", lines[0]):
        write_error(
            out_path, "Invalid dimensions format in the configuration file")
        return False

    dimensions = [d.strip() for d in lines[0].split(',')]

    if len(dimensions) != 3:
        write_error(
            out_path, "Invalid dimensions format in the configuration file")
        return False
    try:
        # this assigns the dimension numbers to the letters
        n, m, K = map(int, dimensions)
    except ValueError:
        write_error(
            out_path, "Invalid dimensions format in the configuration file")
        return False

    if not (3 <= n <= 30) or not (3 <= m <= 30) or not (1 <= K <= 8):
        write_error(
            out_path, f"Invalid dimensions format in the configuration file")
        return False

    if lines[1].strip() != "":
        write_error(
            out_path, "Expected an empty line after dimensions in the configuration file")
        return False
    if len(lines) < 2:
        # this error makes sure that there is a board and not just the dimensions
        write_error(
            out_path, "Invalid dimensions format in the configuration file")

    expectedLineCount = 2 + K * (1+m) + (K-1)
    trueLineCount = len(lines)

    if trueLineCount != expectedLineCount:
        write_error(
            out_path, f"Expected {expectedLineCount} lines according to given dimensions in the configuration file, got {trueLineCount}")
        return False

    error = validate_layers(lines, n, m, K)
    if error:
        write_error(out_path, error)
        return False

    return True


def validate_pieces(block: str):
    pattern = r'^\([♚♔▲▼◀▶┐└┘┌△▽◁▷╃╄╅╆⬅➡⬆⬇⇦⇧⇨⇩\.],[.ABN]\)$'
    return bool(re.fullmatch(pattern, block))


def validate_layers(lines, n, m, K) -> str:
    index_line = 2    # start at 2 as the header is only in the third line
    sphinxes_A = 0
    sphinxes_B = 0
    pharaohs_A = 0
    pharaohs_B = 0

    for z in range(K):
        if index_line >= len(lines):
            return f"Invalid layer header format and/or layer index at line {index_line + 1}, expected 'Layer {z}:'"
        header = lines[index_line]
        if header != f"Layer {z}:":
            return (f"Invalid layer header format and/or layer index at line {index_line  + 1}, expected 'Layer {z}:'")
        index_line += 1

        for y in range(m):
            if index_line >= len(lines):
                return lines[index_line], f"Invalid row format at layer {z}, row {y}"

            row_line = lines[index_line].strip()
            cells = row_line.split(' ')

            if len(cells) != n:             # This is to check that the row has exactly n columns
                return f"Invalid row format at layer {z}, row {y}"

            for cell in cells:
                if not validate_pieces(cell):
                    return f"Invalid row format at layer {z}, row {y}"

                owner = cell[3]  # if len(cell) >= 4 else 'N'
                piece = cell[1]  # if len(cell) >= 2 else '.'
                if piece in ("▶", "◀", "▲", "▼"):
                    if z != 0:
                        return (f"Invalid sphinxes: sphinx found on layer {z}, and only allowed on layer 0")
                    if owner == "A":
                        sphinxes_A += 1
                    if owner == "B":
                        sphinxes_B += 1

                elif piece in ("♚", "♔"):
                    if z != K - 1:
                        return (f"Invalid pharaohs: pharaoh found on layer {z}, only allowed on layer {K - 1}")
                    if owner == "A":
                        pharaohs_A += 1
                    elif owner == "B":
                        pharaohs_B += 1

            index_line += 1

        if z < K - 1:
            # this is the check for the open line
            if lines[1].strip() != "" or index_line >= len(lines):
                return f"Expected blank line after layer {z}"
            index_line += 1

    if sphinxes_A != 1 or sphinxes_B != 1:
        return (f"Invalid sphinxes: expected exactly 1 sphinx per player")
    if pharaohs_A != 1 or pharaohs_B != 1:
        return ("Invalid pharaohs: expected exactly 1 pharaoh per player")

    return None

    # if z < K - 1:
    #     # this is the check for the open line
    #     if lines[1].strip() != "" or index_line >= len(lines):
    #         return f"Expected blank line after layer {z}"
    #     index_line += 1


def write_board_state(out_path: Path, file_path: Path):
    # with out_path.open("a", encoding="utf-8") as f:
    #     for z, board in enumerate(layers):
    #         f.write(f"Layer {z}:\n")
    #         for row in board:
    #             f.write(" ".join(row) + "\n")
    # file_path = Path(file_path)
    lines = file_path.read_text(encoding="utf-8").splitlines()
    n, m, K = [int(tok.strip()) for tok in lines[0].split(', ')]
    # if len(raw_dims) != 3:
    #     return False
    # try:
    #     n, m, K, = map(int, raw_dims)
    # except ValueError:
    #     return False

    line_index = 2

    with out_path.open(mode="w", encoding="utf-8") as out_file:
        for layer in range(K):
            out_file.write(f"Layer {layer}:\n")
            line_index += 1  # this skips layer header

            for _ in range(m):
                out_file.write(lines[line_index] + "\n")
                line_index += 1

            if layer < K - 1:
                out_file.write("\n")
                line_index += 1  # this skips the blank line


def append_board_state(out_path: Path, layers, K):
    with out_path.open(mode="w", encoding="utf-8") as out_file:
        for layer in range(K):
            out_file.write(layers[layer] + "\n")
            for row in layers[layer]:
                out_file.write(' '.join(row) + "\n")
        if layer < K - 1:
            out_file("\n")


def apply_move(move_str: str, current_player: int):
    """_summary_

    Args:
        move_str (str): _description_
        current_Player (int): _description_
    """
    layers = [[[cell for cell in row]for row in layer] for layer in layers]
    mv = MoveValidator.Move_RE.match(move_str)
    if mv or mv.group("quit"):
        return layers

    sx, sy, sz = int(mv.group("sx"), mv.group("sy"), mv.group("sz"))

    if mv.group("rotation"):

        current_cell = layers[sz][sy][sx]
        symbol, owner = MoveValidator.decode_cell(current_cell)
        if mv.group("rotation") == "C":
            new_symbol = MoveValidator.ClockWise[symbol]
        else:
            new_symbol = MoveValidator.AntiCW[symbol]
        layers[sz][sy][sx] = f"({new_symbol},{owner})"
    else:
        # apply movement from one piece to another position
        Fx, Fy, Fz = int(mv.group("Fx"), mv.group("Fy"), mv.group("Fz"))

        source_cell = layers[sz][sy][sx]
        future_cell = layers[Fz][Fy][Fx]

        symbol, owner = MoveValidator.decode_cell(source_cell)

        if symbol in MoveValidator.SCARABS and future_cell != "(.,N)":
            layers[sz][sy][sx] = future_cell
            layers[Fz][Fy][Fx] = source_cell
        else:
            layers[sz][sy][sx] = "(.,N)"
            layers[Fz][Fy][Fx] = source_cell

#  def Validate_move(encoded_move: str, current_Player: str, n, m, K):
#      MV = MoveValidator(n, m, K)
#      return MV.validateMove(encoded_move.strip(), current_Player)


# def endgame(out_path):
#     ans = input("Player 1 move:").strip().lower()
#     if ans == 'q':
#         with out_path.open(mode="a", encoding='utf-8') as out_file:
#             out_file.write(
#                 f"Player 1 performed the move {ans}\nThe game ended via quit\n")

#             return


def run_game(file_path: Path):

    if not file_path.exists():
        write_error(Path("out/noConfig.out"),
                    f"config file {file_path} not found")
        return

    out_path = Path(f"out/{file_path.name.replace('.txt', '.out')}")
    with open(out_path, 'w', encoding='utf-8') as f:
        pass  # passing clears the output file

    config_valid = parse_config(file_path, out_path)
    if not config_valid:
        return

    lines = file_path.read_text(encoding="utf-8").splitlines()
    n, m, K = [int(tok.strip()) for tok in lines[0].split(', ')]
    layers = []
    index_line = 2

    for _ in range(K):
        index_line += 1
        layer = []
        for _ in range(m):
            row = lines[index_line].split()
            layer.append(row)
            index_line += 1
            if _ < K - 1:
                index_line += 1

    write_board_state(out_path, file_path)

    current_player = 1
    while True:

        with out_path.open(mode="a", encoding='utf-8') as out_file:
            out_file.write(f"\nPlayer {current_player} move:\n")

        print(f"Player {current_player} move:")
        move = input().strip()

        if move == 'q':
            with out_path.open(mode="a", encoding='utf-8') as out_file:
                out_file.write(
                    f"Player {current_player} performed the move {move}\n")
                out_file.write("The game ended via quit\n")
            break

        validator = MoveValidator(n, m, K, layer)
        valid, error = validator.validateMove(move, current_player)

        if not valid:
            with out_path.open(mode="a", encoding='utf-8') as out_file:
                out_file.write(f"{error}\n")
            continue

        layers = apply_move(move, current_player, layers)

        # apply_move(move, current_player)
        with out_path.open(mode="a", encoding='utf-8') as out_file:
            out_file.write(
                f"\nPlayer {current_player} performed the move {move}\n")
        append_board_state(out_path, layers, K)

    current_player = 2 if current_player == 1 else 1


def main():
    parser = argparse.ArgumentParser(description="Check configuration file.")
    parser.add_argument("config_file", help="Path to the configuration file")
    args = parser.parse_args()

    file_path = Path(args.config_file)
    run_game(file_path)
    # if not file_path.exists():
    #     write_error(Path("out/noConfig.out"),
    #                 f"config file {file_path} not found")
    #     return

    # out_path = Path(f"out/{file_path.name.replace('.txt', '.out')}")
    # with open(out_path, 'w', encoding='utf-8') as f:
    #     pass

    # config_valid = parse_config(file_path, out_path)
    # if not config_valid:
    #     return
    # if config_valid and file_path.exists():
    #     write_board_state(out_path, file_path)

    #     with out_path.open(mode="a", encoding='utf-8') as out_file:
    #         out_file.write(f"\nPlayer {current_player} move:\n")

    # endgame(out_path)


if __name__ == "__main__":
    main()
