from chess import ChessBoard, ChessPiece, Game, Pawn#, King

rank = ["", "1", "2", "3", "4", "5", "6", "7", "8"]
line = ["", "a", "b", "c", "d", "e", "f", "g", "h"]

def pos_to_writing(pos: tuple[int, int]) -> str:
    return f"{line[pos[0]]}{rank[pos[1]]}"

def writing_to_pos(writing: str) -> tuple[int, int]:
    """Convert a string representation of a position (e.g., 'e4') back to a board position.

    Args:
        writing (str): The string representation of the position.

    Returns:
        tuple[int, int]: The board position as a tuple (x, y).
    """
    if len(writing) != 2:
        raise ValueError("Invalid position format. Expected format like 'e4'.")
    if writing[0] not in line or writing[1] not in rank:
        raise ValueError("Invalid position format. File must be a-h and rank must be 1-8.")
    file = line.index(writing[0])
    rank_num = int(writing[1])
    return (file, rank_num)

def in_range(pos: tuple[int, int], board: ChessBoard) -> bool:
    """Check if a position is within the chess board range.

    Args:
        pos (tuple[int, int]): The position to check.
    Returns:
        bool: True if the position is within range, False otherwise.
    """
    x, y = pos
    max_y = len(board.board) - 1
    if not 1 <= y <= max_y:
        return False
    max_x = len(board.board[y]) - 1
    return 1 <= x <= max_x

def move_to_writing(
    board: ChessBoard, piece: ChessPiece, to_pos: tuple[int, int]
) -> str:
    """Generate a string representation of a move for a chess piece.
    `piece` is for its piece type, and `board` is for checking that if it's a capture, check, or checkmate(calling ``).

    Args:
        board (ChessBoard): The chess board the piece is on.
        piece (ChessPiece): The chess piece to move.
        to_pos (tuple[int, int]): The target position to move the piece to.

    Returns:
        str: A string representation of the move.
    """
    game = Game(board)
    if not in_range(to_pos, board):
        raise ValueError("Target position out of board bounds.")
    piece_str = piece.simple_name()
    if isinstance(piece, Pawn):
        piece_str = ""
    from_pos = piece.pos
    is_capture = False
    # is_check = False
    is_checkmate = False
    for attack_pos in piece.attacks_to(board):
        if board.get_piece(attack_pos) and attack_pos == to_pos:
            is_capture = True
            break
    # TODO: check and checkmate detection (when implemented king)

    # here detect things like Rexd5/R3xd5/Nd3e5
    if isinstance(piece, Pawn) and is_capture:
        piece_str += line[from_pos[0]]
    else:
        for same_piece in [
            j
            for i in board.board
            for j in i
            if j and j != piece and isinstance(j, type(piece))
        ]:
            if to_pos in same_piece.moves_to(board) or to_pos in same_piece.attacks_to(
                board
            ):
                if same_piece.pos == to_pos:
                    piece_str += line[from_pos[0]] + rank[from_pos[1]]
                elif same_piece.pos[0] == from_pos[0]:
                    piece_str += rank[from_pos[1]]
                elif same_piece.pos[1] == from_pos[1]:
                    piece_str += line[from_pos[0]]
                break
    if game.checkmate_status():
        is_checkmate = True
    move_str = (
        f"{piece_str}{'x' if is_capture else ''}{line[to_pos[0]]}{rank[to_pos[1]]}{"#" * is_checkmate}"
    )
    return move_str

def writing_to_move(
    board: ChessBoard, move_str: str
) -> tuple[ChessPiece, tuple[int, int]]:
    """Convert a move string back to a chess piece and its target position.

    Args:
        board (ChessBoard): The chess board the piece is on.
        move_str (str): The string representation of the move.

    Returns:
        tuple[ChessPiece, tuple[int, int]]: The chess piece and its target position.
    """
    # This function would require a full implementation to parse the move string
    # and find the corresponding piece and target position on the board.
    # but first, check if there is a piece.
    
    piece = board.get_piece((line.index(move_str[0]), int(move_str[1])))
    if not piece:
        raise ValueError("No piece found at the specified position.")
    if move_str[0].lower() == move_str[0]:
        # This is pawn move
        assert isinstance(board.get_piece((line.index(move_str[0]), int(move_str[1]))), Pawn)
        if 'x' in move_str:
            # capture
            x_index = move_str.index('x')
            move_to = (line.index(move_str[x_index + 1]), int(move_str[x_index + 2]))
        else:
            move_to = (line.index(move_str[1]), int(move_str[2]))
    else:
        # others move
        move_str = move_str[1:]
        if len(move_str) >= 4:
            move_str = move_str[:-2]    # Nd3e5
        if 'x' in move_str:
            # capture
            x_index = move_str.index('x')
            move_to = (line.index(move_str[x_index + 1]), int(move_str[x_index + 2]))
        else:
            move_to = (line.index(move_str[1]), int(move_str[2]))
    return piece, move_to


if __name__ == "__main__":
    board = ChessBoard()
    pawn = board.get_piece((2, 2))
    if pawn:
        move_str = move_to_writing(board, pawn, (2, 4))
        print(f"Move string: {move_str}")
        if pawn:
            valid_moves = pawn.valid_moves(board)
            if (2, 4) in valid_moves:
                board[(2, 4)] = pawn
                board[pawn.pos] = None
                pawn.pos = (2, 4)
                print("Move executed.")
        
    pawn2 = board.get_piece((1, 7))
    if pawn and pawn2:
        move_str2 = move_to_writing(board, pawn2, (1, 5))
        print(f"Move string: {move_str2}")
        if pawn2:
            valid_moves = pawn2.valid_moves(board)
            if (1, 5) in valid_moves:
                board[(1, 5)] = pawn2
                board[pawn2.pos] = None
                pawn2.pos = (1, 5)
                print("Move executed.")
        
        move_str3 = move_to_writing(board, pawn, (1, 5))
        if pawn:
            valid_moves = pawn.valid_moves(board)
            if pawn2.pos in valid_moves:
                board[pawn2.pos] = pawn
                board[pawn.pos] = None
                pawn.pos = pawn2.pos
                print("Move executed.")
        print(f"Move string: {move_str3}")
    
    move_str4 = "e4"
    move = writing_to_move(board, move_str4)
    print(f"Move: {move}")
    piece, to_pos = move
    if piece:
        valid_moves = piece.valid_moves(board)
        if to_pos in valid_moves:
            board[to_pos] = piece
            board[piece.pos] = None
            piece.pos = to_pos
            print("Move executed.")
    move_str5 = "d5"
    move2 = writing_to_move(board, move_str5)
    print(f"Move: {move2}")
    piece2, to_pos2 = move2
    if piece2:
        valid_moves = piece2.valid_moves(board)
        if to_pos2 in valid_moves:
            board[to_pos2] = piece2
            board[piece2.pos] = None
            piece2.pos = to_pos2
            print("Move executed.")
    move_str6 = "exd5"
    move3 = writing_to_move(board, move_str6)
    print(f"Move: {move3}")
    piece3, to_pos3 = move3
    if piece3:
        valid_moves = piece3.valid_moves(board)
        if to_pos3 in valid_moves:
            board[to_pos3] = piece3
            board[piece3.pos] = None
            piece3.pos = to_pos3
            print("Move executed.")
