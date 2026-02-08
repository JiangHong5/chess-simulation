from abc import ABC, abstractmethod
from typing import Optional, Iterator
from itertools import cycle
from copy import deepcopy


class Players(ABC):
    @abstractmethod
    def get_name(self) -> str:
        pass


class WhitePlayers(Players):
    def get_name(self) -> str:
        return "white"


class BlackPlayers(Players):
    def get_name(self) -> str:
        return "black"


class ChessPiece(ABC):
    def __init__(self, pos: tuple[int, int], side: Players):
        self.name = self.get_name()
        self.side: Players = side
        self.pos: tuple[int, int] = pos  # Default position

    @abstractmethod
    def get_name(self) -> str:
        pass

    @abstractmethod
    def simple_name(self) -> str:
        """Return a simple name for the piece (e.g., 'p' for black pawn, 'P' for white pawn).
        Only need to return the name for white(uppercase); black pieces will be converted to lowercase.
        """

    def __str__(self) -> str:
        return (
            self.simple_name().lower()
            if isinstance(self.side, BlackPlayers)
            else self.simple_name().upper()
        )

    def valid_moves(self, board: "ChessBoard"):
        assert isinstance(board, ChessBoard)
        assert isinstance(self.side, Players)
        print(self.moves_to(board), self.attacks_to(board), self.special_moves(board))
        return (
            self.moves_to(board)
            + [i for i in self.attacks_to(board) if board[i]]
            + self.special_moves(board)
        )

    @abstractmethod
    def moves_to(self, board: "ChessBoard") -> list[tuple[int, int]]:
        pass

    @abstractmethod
    def attacks_to(self, board: "ChessBoard") -> list[tuple[int, int]]:
        pass

    @abstractmethod
    def special_moves(self, board: "ChessBoard") -> list[tuple[int, int]]:
        return []

    @abstractmethod
    def after_process(self, board: "ChessBoard", *args, **kwargs):
        pass

    def __repr__(self) -> str:
        return f"{self.name}({self.side.get_name()},{self.pos})"


class Pawn(ChessPiece):
    def get_name(self):
        return "Pawn"

    def simple_name(self):
        return "P"

    def moves_to(self, board: "ChessBoard"):
        x, y = self.pos
        direction = -1 if isinstance(self.side, BlackPlayers) else 1
        moves = []
        if 0 < y + direction <= 8:
            # print("Pawn moves:", (x, y + direction), ":", board[(x, y + direction)])
            if board[(x, y + direction)] is None:
                moves.append((x, y + direction))
        return moves

    def attacks_to(self, board: "ChessBoard"):
        x, y = self.pos
        direction = -1 if isinstance(self.side, BlackPlayers) else 1
        attacks = []
        for dx in [-1, 1]:
            if 0 < x + dx <= 8:
                target = board[(x + dx, y + direction)]
                if target is not None and type(target.side) != type(self.side):
                    attacks.append((x + dx, y + direction))
        return attacks

    def special_moves(self, board: "ChessBoard"):
        spec_moves = []
        x, y = self.pos
        direction = -1 if isinstance(self.side, BlackPlayers) else 1

        if y == (7 if isinstance(self.side, BlackPlayers) else 2):
            if (
                board[(x, y + 2 * direction)] is None
                and board[(x, y + direction)] is None
            ):
                spec_moves.append((x, y + 2 * direction))
        return spec_moves

    def after_process(self, board: "ChessBoard", would_like_to_promote: Optional[type] = None):
        print(f"Checking for pawn promotion...(pos: {self.pos})")
        if self.pos[1] == (8 if isinstance(self.side, WhitePlayers) else 1):
            if would_like_to_promote:
                board[(self.pos[0], self.pos[1])] = would_like_to_promote(self.pos, self.side)
            else:
                board[(self.pos[0], self.pos[1])] = Queen(self.pos, self.side)

class King(ChessPiece):
    def get_name(self) -> str:
        return "King"

    def simple_name(self) -> str:
        return "K"

    def moves_to(self, board: "ChessBoard") -> list[tuple[int, int]]:
        x, y = self.pos
        moves = []
        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                if dx == 0 and dy == 0:
                    continue
                nx, ny = x + dx, y + dy
                if 1 <= nx <= 8 and 1 <= ny <= 8:
                    target = board[(nx, ny)]
                    if target is None or type(target.side) != type(self.side):
                        moves.append((nx, ny))
        return moves

    def attacks_to(self, board: "ChessBoard") -> list[tuple[int, int]]:
        return self.moves_to(board)

    def special_moves(self, board: "ChessBoard") -> list[tuple[int, int]]:
        return []
    
    def after_process(self, board: "ChessBoard"):
        pass

class Knight(ChessPiece):
    def get_name(self) -> str:
        return "Knight"

    def simple_name(self) -> str:
        return "N"

    def moves_to(self, board: "ChessBoard") -> list[tuple[int, int]]:
        x, y = self.pos
        moves = []
        for dx in [-2, -1, 1, 2]:
            for dy in [-2, -1, 1, 2]:
                if abs(dx) != abs(dy):
                    nx, ny = x + dx, y + dy
                    if 1 <= nx <= 8 and 1 <= ny <= 8:
                        target = board[(nx, ny)]
                        if target is None or type(target.side) != type(self.side):
                            moves.append((nx, ny))
        return moves

    def attacks_to(self, board: "ChessBoard") -> list[tuple[int, int]]:
        return self.moves_to(board)

    def special_moves(self, board: "ChessBoard") -> list[tuple[int, int]]:
        return []
    
    def after_process(self, board: "ChessBoard"):
        pass

class Bishop(ChessPiece):
    def get_name(self) -> str:
        return "Bishop"

    def simple_name(self) -> str:
        return "B"

    def moves_to(self, board: "ChessBoard") -> list[tuple[int, int]]:
        x, y = self.pos
        moves = []
        for dx in [-1, 1]:
            for dy in [-1, 1]:
                nx, ny = x + dx, y + dy
                while 1 <= nx <= 8 and 1 <= ny <= 8:
                    target = board[(nx, ny)]
                    if target is None:
                        moves.append((nx, ny))
                    elif type(target.side) != type(self.side):
                        moves.append((nx, ny))
                        break
                    else:
                        break
                    nx += dx
                    ny += dy
        return moves

    def attacks_to(self, board: "ChessBoard") -> list[tuple[int, int]]:
        return self.moves_to(board)

    def special_moves(self, board: "ChessBoard") -> list[tuple[int, int]]:
        return []
    
    def after_process(self, board: "ChessBoard"):
        pass

class Rook(ChessPiece):
    def get_name(self) -> str:
        return "Rook"
    
    def simple_name(self) -> str:
        return "R"

    def moves_to(self, board: "ChessBoard") -> list[tuple[int, int]]:
        x, y = self.pos
        moves = []
        # 四个方向：上下左右
        directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            while 1 <= nx <= 8 and 1 <= ny <= 8:
                target = board[(nx, ny)]
                if target is None:
                    moves.append((nx, ny))
                elif type(target.side) != type(self.side):
                    moves.append((nx, ny))
                    break
                else:
                    break
                nx += dx
                ny += dy
        return moves

    def attacks_to(self, board: "ChessBoard") -> list[tuple[int, int]]:
        return self.moves_to(board)

    def special_moves(self, board: "ChessBoard") -> list[tuple[int, int]]:
        return []
    
    def after_process(self, board: "ChessBoard"):
        pass

class Queen(ChessPiece):
    def get_name(self) -> str:
        return "Queen"

    def simple_name(self) -> str:
        return "Q"

    def moves_to(self, board: "ChessBoard") -> list[tuple[int, int]]:
        x, y = self.pos
        moves = []
        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                if dx == 0 and dy == 0:
                    continue
                nx, ny = x + dx, y + dy
                while 1 <= nx <= 8 and 1 <= ny <= 8:
                    target = board[(nx, ny)]
                    if target is None:
                        moves.append((nx, ny))
                    elif type(target.side) != type(self.side):
                        moves.append((nx, ny))
                        break
                    else:
                        break
                    nx += dx
                    ny += dy
        return moves

    def attacks_to(self, board: "ChessBoard") -> list[tuple[int, int]]:
        return self.moves_to(board)

    def special_moves(self, board: "ChessBoard") -> list[tuple[int, int]]:
        return []
    
    def after_process(self, board: "ChessBoard"):
        pass

class ChessBoard:
    def __init__(
        self,
        width=8,
        height=8,
        board: Optional[list[list[Optional[ChessPiece]]]] = None,
        piece_pos=None,
    ):
        """Initialize the chess board.

        Args:
            width (int, optional): The width of the board. Defaults to 8.
            height (int, optional): The height of the board. Defaults to 8.
            board (list, optional): A 2D list representing the board. Use it in special variations. Defaults to None.
            piece_pos (dict, optional): A dictionary mapping pieces to their positions. The form should be {positon(tuple[int, int]): piece(ChessPiece)}. Defaults to None.
        """
        self.board: list[list[Optional[ChessPiece]]] = (
            board
            if board is not None
            else [[None for _ in range(width + 1)] for _ in range(height + 1)]
        )
        self.piece_pos = piece_pos if piece_pos is not None else {}
        self.init()

    def init(self):
        if self.piece_pos:
            for pos, piece in self.piece_pos.items():
                x, y = pos
                self.board[y][x] = piece
        else:
            # Standard chess initial setup (use coordinates as (x, y))
            for x in range(1, 9):
                # pawns: white on rank 2, black on rank 7
                self.board[2][x] = Pawn((x, 2), WhitePlayers())
                self.board[7][x] = Pawn((x, 7), BlackPlayers())

            self.board[7][1] = Pawn((1, 7), WhitePlayers())

            # Add other pieces similarly
            self.board[1][5] = King((5, 1), WhitePlayers())
            self.board[8][5] = King((5, 8), BlackPlayers())
            
            self.board[1][4] = Queen((4, 1), WhitePlayers())
            self.board[8][4] = Queen((4, 8), BlackPlayers())
            
            self.board[1][2] = Knight((2, 1), WhitePlayers())
            self.board[8][2] = Knight((2, 8), BlackPlayers())
            self.board[1][7] = Knight((7, 1), WhitePlayers())
            self.board[8][7] = Knight((7, 8), BlackPlayers())

            self.board[1][3] = Bishop((3, 1), WhitePlayers())
            self.board[8][3] = Bishop((3, 8), BlackPlayers())
            self.board[1][6] = Bishop((6, 1), WhitePlayers())
            self.board[8][6] = Bishop((6, 8), BlackPlayers())
            
            self.board[1][1] = Rook((1, 1), WhitePlayers())
            self.board[8][1] = Rook((1, 8), BlackPlayers())
            self.board[1][8] = Rook((8, 1), WhitePlayers())
            self.board[8][8] = Rook((8, 8), BlackPlayers())

    def get_piece(self, position: tuple[int, int]) -> Optional[ChessPiece]:
        x, y = position
        if y > len(self.board) or x > len(self.board[0]) or y < 0 or x < 0:
            raise ValueError("Piece position out of board bounds.")
        return self.board[y][x]

    def add_piece(self, piece: ChessPiece):
        x, y = piece.pos
        if y > len(self.board) or x > len(self.board[0]) or y < 0 or x < 0:
            raise ValueError("Piece position out of board bounds.")
        self.board[y][x] = piece

    def __getitem__(self, position: tuple[int, int]) -> Optional[ChessPiece]:
        x, y = position
        return self.board[y][x]

    def __setitem__(self, position: tuple[int, int], piece: Optional[ChessPiece]):
        x, y = position
        self.board[y][x] = piece


class Game:
    def __init__(
        self,
        board: ChessBoard,
        players: Iterator[Players] = cycle([WhitePlayers(), BlackPlayers()]),
    ):
        """The game logic implementation.

        Args:
            board (ChessBoard): The chess board.
            players (Iterator[Players], optional): The players in the game. Defaults to an iterator which `cycle`s through WhitePlayer and BlackPlayer.
        """
        self.board = board
        self.players = players
        self.turn = next(self.players)

    def switch_turn(self):
        self.turn = next(self.players)

    def move_piece(self, from_pos: tuple[int, int], to_pos: tuple[int, int]) -> bool:
        piece = self.board[from_pos]
        if piece and type(piece.side) == type(self.turn):
            valid_moves = piece.valid_moves(self.board)
            if to_pos in valid_moves:
                self.board[to_pos] = piece
                self.board[from_pos] = None
                piece.pos = to_pos
                return True
        return False

    def print_board(self):
        for y in range(len(self.board.board) - 1, 0, -1):
            row = ""
            for x in range(1, len(self.board.board[0])):
                piece = self.board[x, y]
                row += str(piece) if piece else ("." if (x + y) % 2 == 1 else "@")
                row += "  "
            print(row)

    def checkmate_status(self) -> list[Players]:
        """Check if the given color is in checkmate.
        You can override this method to make more subclass of Game for making more varieties of chess.

        Returns:
            str: `''` if it is not in checkmate, otherwise, it's the color which has got checkmate.
        """
        kings = [k for row in self.board.board for k in row if isinstance(k, King)]
        all_players: list[Players] = []
        players_copy = deepcopy(self.players)
        for player in players_copy:
            if player in all_players:
                break
            all_players.append(player)
        kings_live = {type(players): False for players in all_players}
        for king in kings:
            if king:
                kings_live[type(king.side)] = True
        dead_kings = []
        for king_color, live in kings_live.items():
            if not live:
                dead_kings.append(king_color())
        return dead_kings


if __name__ == "__main__":
    try:
        from moves_writing import writing_to_pos
        board = ChessBoard()
        game = Game(board)
        game.print_board()
        continuing = True
        print("Whatever which input, you can use 'exit' to quit.")
        while continuing:
            # print(f"{game.turn.get_name()}'s turn!")
            while continuing:
                from_pos = input(
                    "Enter the position of the piece to move (e.g., 'e2'): "
                )
                if from_pos.lower() == "exit":
                    continuing = False
                    break
                try:
                    from_x, from_y = writing_to_pos(from_pos)
                except ValueError:
                    print("Oh, you didn't input correct position! Try again.")
                    continue
                from_pos = (from_x, from_y)
                piece = game.board[from_pos]
                if piece:
                    if type(piece.side) != type(game.turn):  # type: ignore
                        print(f"Hey, it's not your turn! This is {game.turn.get_name()}'s turn.")
                        continue
                    valid_moves = piece.valid_moves(game.board)  # type: ignore
                    print("Selected piece:", piece)
                    print("Valid moves:", valid_moves)
                    if not valid_moves:
                        print("But hey, It can't move, right? Try another piece.")
                        continue
                    break
                else:
                    print("No piece at that position. Try again.")
            while continuing:
                to_pos = input("Enter the position to move to (e.g., 'e4'): ")
                if to_pos.lower() == "exit":
                    continuing = False
                    break

                to_x, to_y = writing_to_pos(to_pos)
                to_pos = (to_x, to_y)
                if game.move_piece(from_pos, to_pos):  # type: ignore
                    piece = game.board[to_pos]
                    print("Executing after_process...")
                    if isinstance(piece, Pawn) and (to_pos[1] == 8 or to_pos[1] == 1):
                        promote_to = input("Your pawn can be promoted! Enter the piece you want to promote to (Q/R/B/N): ")
                        promote_dict: dict[str, type] = {
                            "Q": Queen,
                            "R": Rook,
                            "B": Bishop,
                            "N": Knight
                        }
                        if promote_to.upper() in promote_dict:
                            piece.after_process(game.board, promote_dict[promote_to.upper()])
                        else:
                            print("Invalid promotion choice. Promoting to Queen by default.")
                            piece.after_process(game.board, Queen)
                    else:
                        piece.after_process(game.board)  # type: ignore
                    break
                else:
                    print("Invalid move. Try again.")
            if continuing:
                game.print_board()
                game.switch_turn()
                # print(f"Switch turn! {game.turn.get_name()}'s turn right now.")
            if game.checkmate_status():
                print(
                    f"It's checkmate! {", ".join([dead_player.get_name() for dead_player in game.checkmate_status()])} loses."
                )
                continuing = False
        print("Exit...")
    except Exception as e:
        print("Oops! Looks there's some error.")
        print(f"{e.__class__.__name__}: {e}")
    except KeyboardInterrupt:
        print("\nGame interrupted. Exiting...")