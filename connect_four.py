"""Connect four

Plan:

All games like this have 4 major components;

- Game loop
- Game logic
- User input (and validation)
- Printing the game state

The most important part is the logic. It will take the longest time to
implement. The main thing that needs to be done here is checking for a win.
This is rather simple, one should start from a specific position and move
in each cardinal(?) direction until you reach out of bounds or a piece that
is not the one being searched for. For each line, hold a count of peices. If
this reaches the goal (4), it is a win.

To check for a draw, you just need to check if there are any places that aren't
empty.

For placing pieces, you want to be moving down the board until you find a
place that is the last empty one. You could also flip the board upsidedown
and go the opposite direction, but that would making printing board state
harder.


Edit:
I forgot the CPU. This is fine as it is just picking randomly. It will be
its own class. It simply needs to know how many columns exist in the board
and will randomly pick columns until one is valid.

"""

import random
import time
import sys


class GameLogicError(Exception):
    """An exception that represents an error in game logic."""


class InvalidMove(Exception):
    """An exception that represents an invalid move."""


class Board:
    """Represents the board of connect four.

    Handles game logic, like wins, draws and placing pieces.
    """

    EMPTY = "-"
    IN_A_ROW_GOAL = 4  # connect four, could be put into initialiser

    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.board = [[self.EMPTY] * width for _ in range(height)]

    def check_for_win(
        self, row_to_check: int, column_to_check: int, piece_to_match: str
    ) -> bool:
        def in_bounds(row, column):
            if row < 0 or row >= self.height or column < 0 or column >= self.width:
                return False
            return True

        def count_in_direction(
            start_row: int,
            start_column: int,
            direction: tuple[int, int],
            piece_to_match: str,
        ) -> int:
            """Count the number of pieces found that match in a direction."""
            direction_row, direction_column = direction
            row, column = start_row, start_column
            count = 0
            while in_bounds(row, column):
                if self.board[row][column] != piece_to_match:
                    return count
                else:
                    count += 1
                # Early exit, there is no need to count more pieces if the
                # goal is already reached
                if count >= self.IN_A_ROW_GOAL:
                    return count

                # update row and column
                row += direction_row
                column += direction_column
            return count

        direction_pairs = [
            [(-1, -1), (1, 1)],  # / (major diagonal)
            [(-1, 1), (1, -1)],  # | (minor diagonal)
            [(1, 0), (-1, 0)],  # | (up/down)
            [(0, 1), (0, -1)],  # -- (left/right)
        ]
        for direction_pair in direction_pairs:
            count = 0
            direction_positive, direction_negative = direction_pair

            count += count_in_direction(
                row_to_check, column_to_check, direction_positive, piece_to_match
            )
            if count >= self.IN_A_ROW_GOAL:
                return True

            count += count_in_direction(
                row_to_check, column_to_check, direction_negative, piece_to_match
            )
            # We have double counted the piece at the start position
            count -= 1
            if count >= self.IN_A_ROW_GOAL:
                return True

        return False

    def is_valid_move(self, column_number: int) -> bool:
        """Check if a new piece can be added.

        Raises:
            GameLogicError:
                If the column number is out of bounds.
        """
        if column_number >= self.width or column_number < 0:
            raise GameLogicError(
                f"Piece must be place in range [0,{self.width - 1}] ({column_number})"
            )
        if self.board[0][column_number] == self.EMPTY:
            return True
        return False

    def check_draw(self):
        """Check if the board is full => draw."""
        for column in range(self.width):
            if self.is_valid_move(column):
                return False
        return True

    def place_piece(self, column_number: int, piece_to_place: str) -> int:
        """Place the piece in the lowest row that is still empty.

        Returns:
            The row in which the piece was placed.

        """
        if not self.is_valid_move(column_number):
            raise GameLogicError(f"Piece couldn't be placed in column {column_number}")
        # I would prefer to not assign this anything, but python doesn't
        # let you do that
        lowest_row = self.height
        for row_number, row in enumerate(self.board):
            if row[column_number] == self.EMPTY:
                lowest_row = row_number

        if lowest_row == self.height:
            # Should never happen
            raise GameLogicError(f"Piece couldn't be placed in column {column_number}")

        self.board[lowest_row][column_number] = piece_to_place
        return lowest_row

    def print_board(self) -> None:
        """Print the board to the standard output."""
        for column_number in range(self.width):
            # print with 1 based indexing to assist with user input
            print(column_number + 1, end="")
        print()
        for row in self.board:
            for cell in row:
                print(cell, end="")
            print()


class CPU:
    """Class that dictates how the CPU plays.

    One could inherit from this class to override the `get_move` method to
    implement a harder CPU.
    """

    def get_move(self, board: Board) -> int:
        """Get a random valid move from the CPU."""
        # Technically this could go on forever, but I trust that python's
        # random module will pick a seed that won't cause this to hang (highly
        # unlikely)
        while True:
            possible_move = random.randint(0, board.width - 1)
            if board.is_valid_move(possible_move):
                print(f"CPU went with column: {possible_move}")
                return possible_move


class ConnectFour:
    """Represents the game of connect four.

    Handles user input and the main game loop.
    """

    def __init__(
        self,
        game_board: Board,
        player_pieces: list[str],
        cpu: CPU,
        player_one_index: int,
    ) -> None:
        if player_one_index > len(player_pieces):
            player_one_index = player_one_index % len(player_pieces)
        self.board = game_board
        self.pieces = player_pieces
        self.cpu = cpu
        self.player_turn = player_one_index

    def play(self):
        """Initiate game loop."""
        game_running = True
        is_win = False
        while game_running:
            piece_to_place = self.pieces[self.player_turn]
            self.board.print_board()

            # To ensure column is bound (sentinel value)
            column = -1

            # user turn
            if self.player_turn == 0:
                column = self.get_user_input()

            # CPU turn
            if self.player_turn == 1:
                print("CPU is thinking...")
                time.sleep(2)
                column = self.cpu.get_move(self.board)

            if column == -1:
                raise GameLogicError(
                    f"No move was made by player {self.player_turn + 1}"
                )

            row = self.board.place_piece(column, piece_to_place)
            is_win = self.board.check_for_win(row, column, piece_to_place)
            is_draw = self.board.check_draw()
            if is_win:
                print(
                    f"Player {self.player_turn + 1} wins with the {piece_to_place} pieces!"
                )
                game_running = False
                self.board.print_board()
            elif is_draw:
                print("The game is a tie")
                game_running = False
                self.board.print_board()

            self.advance_player()

    def validate_user_input(self, column_number: int) -> None:
        """Check user input is valid.

        The column number must be within the bounds of the game board and must
        be a valid move.
        """
        if column_number < 0 or column_number >= self.board.width:
            raise InvalidMove(
                f"Column number must be in the range [1,{self.board.width}]"
            )
        try:
            if not self.board.is_valid_move(column_number):
                raise InvalidMove("That column is already filled with other pieces")
        except GameLogicError as e:
            raise InvalidMove from e

    def get_user_input(self) -> int:
        """Get a column number from user to place piece into."""
        while True:
            try:
                # Expected for the user to use 1 based indexing, whilst python
                # uses 0 based indexing
                column_number = (
                    int(
                        input(
                            f"Where would you like to place your piece ({self.pieces[self.player_turn]})?"
                            " (Use Ctrl+C/D to exit)"
                        )
                    )
                    - 1
                )
                self.validate_user_input(column_number)
                return column_number
            except ValueError as e:
                print(f"Column number must be an integer ({e} is not).")
            except InvalidMove as e:
                print(f"Invalid column number.\nReason: {e}")
            except (KeyboardInterrupt, EOFError):
                print("\nQuitting...")
                sys.exit(0)

    def advance_player(self) -> None:
        """Advance the player turn."""
        self.player_turn = (self.player_turn + 1) % len(self.pieces)


if __name__ == "__main__":
    game_board = Board(7, 6)  # official dimensions
    pieces = ["X", "O"]  # tic-tac-toe pieces for now

    # For now user gets to go first
    game = ConnectFour(game_board, pieces, CPU(), 0)
    game.play()
