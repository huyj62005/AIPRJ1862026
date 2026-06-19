import os
from engine.searcher import Search
from core.board_wrapper import BoardWrapper
from core.move_generator import MoveGenerator
from engine.opening_book import OpeningBook

class ChessBot:
    PIECE_VALUES = {
        'P': 100,
        'N': 320,
        'B': 330,
        'R': 500,
        'Q': 900,
        'K': 0,
    }

    def __init__(self):
        self.searcher = Search()
        self.move_generator = MoveGenerator()
        self.last_move = None
        self.en_passant_capture = None
        self.opening_book_max_ply = 4
        self.book_capture_threshold = self.PIECE_VALUES['N']
        try:
            book_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "Book.txt")
            self.opening_book = OpeningBook(file_path=book_path)
        except Exception as e:
            print(f"[Bot] Failed to load opening book: {e}")
            self.opening_book = None

    def get_best_large_capture(self, board_wrapper):
        moves = self.move_generator.generate_moves(board_wrapper, captures_only=True)
        best_move = None
        best_value = 0
        for move in moves:
            target_piece = board_wrapper.get_piece(move[1])
            target_value = self.PIECE_VALUES.get(target_piece[1].upper(), 0) if target_piece else 0
            if target_value >= self.book_capture_threshold and target_value > best_value:
                best_move = move
                best_value = target_value

        if best_move:
            print(f"[DEBUG] Bot.make_move(): uu tien nuoc an quan lon {best_move}, value={best_value}")
        return best_move

    def make_move(self, board_wrapper):
        print("[DEBUG] Bot.make_move(): bat dau goi search")

        board_array = board_wrapper.board_array
        turn = board_wrapper.is_white_to_move()
        castling_rights = board_wrapper.castling_rights
        last_move = board_wrapper.last_move

        move = None
        ply_count = getattr(board_wrapper, "ply_count", 0)
        should_use_book = self.opening_book and ply_count < self.opening_book_max_ply
        if should_use_book:
            move = self.get_best_large_capture(board_wrapper)

        if move:
            should_use_book = False
            print("[DEBUG] Bot.make_move(): bo qua Opening Book de an quan lon")

        if should_use_book and not move:
            color = 'w' if turn else 'b'
            book_move = self.opening_book.try_get_book_move(
                board_array, color, turn, castling_rights, last_move
            )
            if book_move:
                move = book_move
                print(f"[DEBUG] Bot.make_move(): chon nuoc tu Opening Book: {move}")
                self.last_move = move
        elif self.opening_book:
            if ply_count >= self.opening_book_max_ply:
                print(f"[DEBUG] Bot.make_move(): bo qua Opening Book vi da qua {self.opening_book_max_ply} ply")

        if not move:
            move = self.searcher.search(board_wrapper, time_limit=10.0)
            self.last_move = move

        self.en_passant_capture = None
        if move:
            start, end = move[0], move[1]

            if isinstance(start, int):
                start = (start % 8, start // 8)
            if isinstance(end, int):
                end = (end % 8, end // 8)

            sf, sr = start
            ef, er = end

            piece = board_array[sr][sf]
            if piece and piece[1] == 'P' and sf != ef and board_array[er][ef] == '':
                self.en_passant_capture = (ef, sr)

        print(f"[DEBUG] Bot.make_move(): bot chon nuoc {move}")
        return move


        
