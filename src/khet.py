# 29155258
import argparse
from pathlib import Path
import re
from move_validator import MoveValidator


# create a path to the out folder creating an output file where all error messages will be printed to
out_path = Path("out/output.out")


# Central functionn allowing me to write all errors into out_path file
def write_error(out_path: Path, message: str):
    """this is the primary error writer, into the output file

    Args:
        out_path (Path): creates the path to the out folder
        message (str): retrieves the error message to be printed
    """
    out_path.parent.mkdir(parents=True, exist_ok=True)
    # utf-8 is used make sure my code can be interpreted by different systems
    out_path.write_text(message.rstrip("\n") + "\n", encoding="utf-8")


# main functon for all configuration errors

def parse_config(file_path: Path, out_path: Path) -> bool:
    """This is the main error checker, performs checks and triggers 
    errors according to the order of precedence

    Args:
        file_path (Path): reads in the test file with board
        out_path (Path): path to output file

    Returns:flines[index_line].strip()
        bool: When false is returned it stops program with error, instead of 
        proceeding to moves
    """

    # before any tests are done splitline() function allows for the analysis of every character in file_path

    try:
        lines = file_path.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        write_error(out_path, f"config file '{file_path}' not found")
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

    if len(lines) < 2:
        # this error makes sure that there is a board and not just the dimensions
        write_error(
            out_path, "Invalid dimensions format in the configuration file")
        return False
    if lines[1].strip() != "":
        write_error(
            out_path, "Expected an empty line after dimensions in the configuration file")

    expectedLineCount = 2 + K * (1+m) + (K-1)
    trueLineCount = len(lines)

    if trueLineCount != expectedLineCount:
        write_error(
            out_path,
            f"Expected {expectedLineCount} lines according "
            "to given dimensions in the configuration file, got {trueLineCount}"
        )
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
    """this function makes sure the board is legal with proper dimensions

    Args:
        lines : the number of lines in the file
        n : n is the number of rows
        m : number of columns
        K (_type_): number of layers

    Returns:
        str: if everything is correct a string copy of the board is returned
    """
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
                return f"Invalid row format at layer {z}, row {y}"

            row_line = lines[index_line].strip()
            cells = row_line.split()

            if len(cells) != n:
                # This is to check that the row has exactly n columns
                return f"Invalid row format at layer {z}, row {y}"

            for cell in cells:
                if not validate_pieces(cell):
                    return f"Invalid row format at layer {z}, row {y}"

                owner = cell[3]
                piece = cell[1]
                if piece in ("▶", "◀", "▲", "▼"):
                    if z != 0:
                        return (f"Invalid sphinxes: sphinx found on layer {z}, only allowed on layer 0")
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
            # this is the check for the open line AFTER the just-read layer
            if index_line >= len(lines) or lines[index_line].strip() != "":
                return f"Expected blank line after layer {z}"
            index_line += 1

    if sphinxes_A != 1 or sphinxes_B != 1:
        return (f"Invalid sphinxes: expected exactly 1 sphinx per player")
    if pharaohs_A != 1 or pharaohs_B != 1:
        return ("Invalid pharaohs: expected exactly 1 pharaoh per player")

    return None


def write_board_state(out_path: Path, layers, K):  # file_path: Path
    """When no errors are detected this writes the actual board line for line as a .out file

    Args:
        out_path (Path): path to output file
        layers (_type_): prints the board state
        K (_type_):the number of layers
    """

    with out_path.open(mode="w", encoding="utf-8") as out_file:
        for z in range(K):
            out_file.write(f"Layer {z}:\n")
            for row in layers[z]:
                out_file.write(" ".join(row) + "\n")
            if z < K - 1:
                out_file.write("\n")


def append_board_state(out_path: Path, layers, K):
    """when a move is legal and performs it on the board

    Args:
        out_path (Path): path to outfile
        layers (_type_): returns board
        K (_type_): number of layers
    """
    with out_path.open(mode="a", encoding="utf-8") as out_file:
        for z in range(K):
            out_file.write(f"Layer {z}:\n")
            for row in layers[z]:
                out_file.write(" ".join(row) + "\n")
            if z < K - 1:
                out_file.write("\n")


def encode_board(layers) -> str:
    """encoding the board
    Args:
        layers :  the printed out board

    Returns:
        str: what is returned is a string of the board which is easily accessable
        later for the draw detection
    """
    lines = []
    for layer in layers:
        for row in layer:
            lines.append(" ".join(row))
    return "\n".join(lines)


class DrawDetector:
    """My draw detection class checks that an occurence of a game state is repeated, and if so
    it records it by incrementing an array. Once there are 3 exact occurences the game ends by draw.
    The class returns the exact state numbers that were repeated(the same)
    """

    def __init__(self, enabled: bool):
        self.enabled = enabled
        self.occurence: dict[str, list[int]] = {}

    def recording(self, state_key: str, index: int):

        if not self.enabled:
            return None
        S = self.occurence.setdefault(state_key, [])
        S.append(index)
        if len(S) == 3:
            i, j, k = S[0], S[1], S[2]
            return (i, j, k)
        return None


def apply_move(move_str: str, current_player: int, layers, n, m, K):
    """ This apply move function performs all the possible moves that each piece can perform

    Args:
        move_str (str): uses the regular expression to check if move valid
        current_player (int): selects current player A or B
        layers (_type_): the full board
        n (_type_): the number of rows
        m (_type_): number of columns
        K (_type_): number of layers

    Returns:
        _type_: I return the layer after the move has been played and if one player has one
    """

    layers = [[row[:] for row in layer] for layer in layers]
    mv = MoveValidator.Move_RE.fullmatch(move_str)
    if not mv:
        return layers
    sx = int(mv.group("sx"))
    sy = int(mv.group("sy"))
    sz = int(mv.group("sz"))

    current_cell = layers[sz][sy][sx]
    # Use a temporary validator for decoding

    temp_validator = MoveValidator(n, m, K, layers)
    symbol, owner = temp_validator.decode_cell(current_cell)

    if mv.group("rotation") in ("C", "A"):

        if mv.group("rotation") == "C":
            new_symbol = MoveValidator.ClockWise.get(symbol, symbol)
        else:
            new_symbol = MoveValidator.AntiCW.get(symbol, symbol)
        layers[sz][sy][sx] = f"({new_symbol},{owner})"

    if mv.group("M"):
        Fx = int(mv.group("Fx"))
        Fy = int(mv.group("Fy"))
        Fz = int(mv.group("Fz"))
        future_cell = layers[Fz][Fy][Fx]

        if symbol in MoveValidator.SCARABS and future_cell != "(.,N)":
            layers[sz][sy][sx] = future_cell
            layers[Fz][Fy][Fx] = current_cell
        else:
            layers[sz][sy][sx] = "(.,N)"
            layers[Fz][Fy][Fx] = current_cell

    winner = None
    if mv.group("fire") and move_str.endswith("F"):
        layers, winner = temp_validator.fire_laser(layers, current_player)

    return layers, winner


def total_layers(file_path: Path):
    lines = file_path.read_text(encoding="utf-8").splitlines()
    n, m, K = [int(token.strip()) for token in lines[0].split(',')]
    layers = []
    index_line = 2
    for z in range(K):
        index_line += 1
        layer = []
        for y in range(m):
            row = lines[index_line].strip().split()
            layer.append(row)
            index_line += 1
        layers.append(layer)
        if z < K - 1:
            index_line += 1
    return n, m, K, layers


def owned_positions(layers, current_player: int):
    positions = []
    expected_owner = "A" if current_player == 1 else "B"
    K = len(layers)
    m = len(layers[0]) if K > 0 else 0
    n = len(layers[0][0]) if m > 0 else 0
    mv = MoveValidator(n, m, K, layers)
    for z in range(K):
        for y in range(m):
            for x in range(n):
                sym, owner = mv.decode_cell(layers[z][y][x])
                if owner == expected_owner and sym != ".":
                    positions.append((x, y, z))
    return positions


def in_bounds(n: int, m: int, K: int, x: int, y: int, z: int) -> bool:
    return 0 <= x < n and 0 <= y < m and 0 <= z < K


def neighbour_coordinates(n: int, m: int, K: int, x: int, y: int, z: int):

    # This is an extra check to see if the future move is only one unit away from current cell

    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue
            nx, ny, nz = x + dx, y + dy, z
            if in_bounds(n, m, K, nx, ny, nz):
                yield nx, ny, nz


def is_legal_moves(n: int, m: int, K: int, layers, current_player: int):
    """ 
    This is the validation that a given move is legal before forced win mode is activated.
    every possible move by every piece own by A is check and if legal is recorded in moves.
    thus once every legal move is record this function returns the moves array which is used in forced win.

    """

    validator = MoveValidator(n, m, K, layers)
    moves = []
    for (sx, sy, sz) in owned_positions(layers, current_player):
        source = f"({sx},{sy},{sz})"
        # only Rotations checker Clockwise and anticlockwise with and without Firing
        # I break it down into smaller chunks to make it easier to read and find my mistakes

        for rotation in ("C", "A"):
            for fire in ("", "F"):
                move = source + rotation + fire
                valid, _ = validator.validateMove(move, current_player)
                if valid:
                    moves.append(move)

        fire_move = source + "F"
        valid, _ = validator.validateMove(fire_move, current_player)
        if valid:
            moves.append(fire_move)

        # piece move checker
        for (nx, ny, nz) in neighbour_coordinates(n, m, K, sx, sy, sz):
            for fire in ("", "F"):
                move = source + f"M({nx},{ny},{nz})" + fire
                valid, _ = validator.validateMove(move, current_player)
                if valid:
                    moves.append(move)
    return moves


def forced_win(n: int, m: int, K: int, layers, current_player: int, remaining_moves: int):
    """I checks and try to perform every possible move  by player 1 from (is_legal_move) that could result in player 1 winning.

    Returns:
        The final return is a boolean value, if player 1 can win or not, if not we test every response that player 2 
        can make.
    """

    # Current player tries to force win within remaining_moves for player 1 moves
    if remaining_moves <= 0:
        return False

    if current_player == 1:
        moves = is_legal_moves(n, m, K, layers, current_player=1)
        for player_move in moves:
            next_layers, winner = apply_move(player_move, 1, layers, n, m, K)
            if winner == 1:
                return True  # player 1 wins immediately on first move
            if winner == 2:

                continue
            # Now it's player 2s turn, player 1 needs that all replies by player 2 keeps a forced win
            p2_no_reply = True
            opponent_moves = is_legal_moves(
                n, m, K, next_layers, current_player=2)
            if not opponent_moves:
                # If the opponent has no moves, player 1 can try again with remaining moves -1
                if forced_win(n, m, K, next_layers, 1, remaining_moves - 1):
                    return True
                else:
                    p2_no_reply = False
            else:
                for opp_move in opponent_moves:

                    opp_layers, opp_winner = apply_move(
                        opp_move, 2, next_layers, n, m, K)

                    if opp_winner == 2:
                        # player 2 can win, this line is not a forced win
                        p2_no_reply = False
                        break
                    # If player 1 can still force win after this reply, keep checking others
                    if not forced_win(n, m, K, opp_layers, 1, remaining_moves - 1):
                        p2_no_reply = False
                        break

            if p2_no_reply:
                return True

        return False
    else:

        moves = is_legal_moves(n, m, K, layers, current_player=2)

        p1_winning_response = False

        for player_move in moves:
            next_layers, winner = apply_move(player_move, 2, layers, n, m, K)
            if winner == 2:
                return False
            if forced_win(n, m, K, next_layers, 1, remaining_moves):
                p1_winning_response = True
            else:
                p1_winning_response = False
                break
        return p1_winning_response


def run_forced_win(file_path: Path, max_moves: int):

    # Prepare output file like normal mode however it only gets called when checking forced win

    out_path = Path(f"out/{file_path.name.replace('.txt', '.out')}")
    with open(out_path, 'w', encoding='utf-8') as f:
        pass

    # Validate config first
    config_valid = parse_config(file_path, out_path)
    if not config_valid:
        return

    n, m, K, layers = total_layers(file_path)

    depth = max_moves if max_moves in (1, 2) else 2

    result = forced_win(n, m, K, layers, current_player=1,
                        remaining_moves=depth)

    with out_path.open(mode="a", encoding='utf-8') as out_file:
        out_file.write("true\n" if result else "false\n")


def run_game(file_path: Path, draw_detection: bool):

    if not file_path.exists():
        write_error(Path("out/noConfig.out"),
                    f"Config file '{file_path}' not found")
        return

    out_path = Path(f"out/{file_path.name.replace('.txt', '.out')}")
    with open(out_path, 'w', encoding='utf-8') as f:
        pass  # passing clears the output file

    config_valid = parse_config(file_path, out_path)
    if not config_valid:
        return

    lines = file_path.read_text(encoding="utf-8").splitlines()
    n, m, K = [int(token.strip()) for token in lines[0].split(',')]

    layers = []
    index_line = 2

    for z in range(K):
        index_line += 1
        layer = []
        for y in range(m):
            row = lines[index_line].strip().split()
            layer.append(row)
            index_line += 1
        layers.append(layer)
        if z < K - 1:
            index_line += 1

    write_board_state(out_path, layers, K)
    game_state_index = 0
    draw_detector = DrawDetector(enabled=draw_detection)
    initial_key = encode_board(layers)
    _ = draw_detector.recording(initial_key, game_state_index)

    with out_path.open(mode="a", encoding='utf-8') as out_file:
        out_file.write("\n")

    current_player = 1
    while True:

        with out_path.open(mode="a", encoding='utf-8') as out_file:
            out_file.write(f"Player {current_player} move:\n")

        print(f"Player {current_player} move:")
        move = input().strip()

        if move == 'q':
            with out_path.open(mode="a", encoding='utf-8') as out_file:
                out_file.write(
                    f"Player {current_player} performed the move {move}\n")
                out_file.write("The game ended via quit\n")
            break

        validator = MoveValidator(n, m, K, layers)
        valid, error = validator.validateMove(move, current_player)

        if not valid:
            with out_path.open(mode="a", encoding='utf-8') as out_file:
                out_file.write(f"{error}\n")
            continue

        result = apply_move(move, current_player, layers, n, m, K)
        layers = result[0] if isinstance(result, tuple) else result
        if isinstance(result, tuple):
            layers, winner = result
        else:
            layers, winner = result, None

        with out_path.open(mode="a", encoding='utf-8') as out_file:
            out_file.write(
                f"Player {current_player} performed the move {move}\n")
        append_board_state(out_path, layers, K)
        with out_path.open(mode="a", encoding='utf-8') as out_file:
            out_file.write("\n")

        game_state_index += 1
        state_key = encode_board(layers)
        triple = draw_detector.recording(state_key, game_state_index)
        if triple is not None:
            i, j, k = triple
            with out_path.open(mode="a", encoding='utf-8') as out_file:
                out_file.write(
                    f"Game ended in draw due to repetition of game state {i}, {j}, {k}\n")
                break

        if winner is not None:
            with out_path.open(mode="a", encoding='utf-8') as out_file:
                out_file.write(f"Player {winner} won\n")
                break

        # switch player after a move way applied successfully
        current_player = 2 if current_player == 1 else 1


def main():
    parser = argparse.ArgumentParser(description="Check configuration file.")
    parser.add_argument("config_file", help="Path to the configuration file")
    parser.add_argument("--draw-detection",
                        action="store_true", help="Enable draw detection")
    parser.add_argument("--win-detection", type=int, default=None,
                        help="Enable forced win detection with max moves for player 1 (1 or 2)")

    args = parser.parse_args()

    file_path = Path(args.config_file)
    if args.win_detection is not None:
        run_forced_win(file_path, max_moves=args.win_detection)
        return
    run_game(file_path, draw_detection=args.draw_detection)


if __name__ == "__main__":
    main()
