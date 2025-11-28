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
"""

class Board:
    """Represents the board of connect four.

    Handles game logic, like wins, draws and placing pieces.
    """
    EMPTY = "-"
    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.board = [[self.EMPTY]*width for _ in range(height)]

class ConnectFour:
    """Represents the game of connect four.

    Handles user input and the main game loop.
    """


if __name__ == "__main__":
    game_board = Board(7,6) # official dimensions
    game = ConnectFour()
