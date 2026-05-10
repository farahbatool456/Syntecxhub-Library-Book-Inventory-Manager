"""
book.py — Defines the Book data model.

Each Book object holds all metadata about a single library book,
including its availability and issue/return history.
"""

from datetime import datetime, timedelta


class Book:
    """
    Represents a single book in the library.

    Attributes:
        isbn        : Unique identifier (acts as the HashMap key in Library)
        title       : Book title
        author      : Author name
        genre       : Category / genre (e.g. Fiction, Science)
        total_copies: How many physical copies the library owns
        available   : How many copies are currently on the shelf
        issued_to   : Dict mapping member_id -> due_date string for active loans
    """

    DUE_DAYS = 14  # standard loan period in days

    def __init__(self, isbn: str, title: str, author: str,
                 genre: str = "General", total_copies: int = 1):
        self.isbn = isbn.strip().upper()
        self.title = title.strip()
        self.author = author.strip()
        self.genre = genre.strip()
        self.total_copies = int(total_copies)
        self.available = int(total_copies)
        self.issued_to: dict[str, str] = {}   # {member_id: due_date_string}

  
    # Issue / Return helpers                                              

    def issue(self, member_id: str) -> str:
        """
        Mark one copy as issued to member_id.
        Returns the due-date string on success.
        Raises ValueError if no copies are available or member already holds it.
        """
        member_id = member_id.strip()

        if member_id in self.issued_to:
            raise ValueError(
                f"Member '{member_id}' already has a copy of '{self.title}'."
            )
        if self.available <= 0:
            raise ValueError(
                f"No copies of '{self.title}' are currently available."
            )

        due_date = datetime.now() + timedelta(days=self.DUE_DAYS)
        due_str = due_date.strftime("%Y-%m-%d")
        self.issued_to[member_id] = due_str
        self.available -= 1
        return due_str

    def return_book(self, member_id: str) -> bool:
        """
        Mark a copy as returned by member_id.
        Returns True on success, raises ValueError if member has no active loan.
        """
        member_id = member_id.strip()

        if member_id not in self.issued_to:
            raise ValueError(
                f"No active loan found for member '{member_id}' "
                f"for book '{self.title}'."
            )

        del self.issued_to[member_id]
        self.available += 1
        return True

    # Serialisation helpers                                                
   

    def to_dict(self) -> dict:
        """Convert Book to a plain dict suitable for JSON storage."""
        return {
            "isbn": self.isbn,
            "title": self.title,
            "author": self.author,
            "genre": self.genre,
            "total_copies": self.total_copies,
            "available": self.available,
            "issued_to": self.issued_to,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Book":
        """Reconstruct a Book from a plain dict (loaded from JSON)."""
        book = cls(
            isbn=data["isbn"],
            title=data["title"],
            author=data["author"],
            genre=data.get("genre", "General"),
            total_copies=data["total_copies"],
        )
        book.available = data["available"]
        book.issued_to = data.get("issued_to", {})
        return book

 
    # Display helper                                                       

    def is_overdue(self, member_id: str) -> bool:
        """Return True if member's loan is past the due date."""
        due_str = self.issued_to.get(member_id)
        if not due_str:
            return False
        due_date = datetime.strptime(due_str, "%Y-%m-%d")
        return datetime.now() > due_date

    def __repr__(self) -> str:
        return (
            f"Book(isbn={self.isbn!r}, title={self.title!r}, "
            f"author={self.author!r}, available={self.available}/{self.total_copies})"
        )
