"""
library.py — Core Library class.

Uses a dict (isbn -> Book) as a HashMap for O(1) lookup by ISBN.
Secondary indexes (title_index, author_index) allow fast search
without scanning every book on every query.
"""

import json
import os
from datetime import datetime
from book import Book


class Library:
    """
    Manages the entire collection of books.

    Internal data structures:
        _books        : {isbn: Book}  — primary HashMap lookup
        _title_index  : {normalised_title_word: [isbn, ...]}
        _author_index : {normalised_author_word: [isbn, ...]}
    """

    def __init__(self, data_file: str = "data/books.json"):
        self.data_file = data_file
        self._books: dict[str, Book] = {}       # primary store (HashMap)
        self._title_index: dict[str, list] = {} # inverted index for titles
        self._author_index: dict[str, list] = {}# inverted index for authors
        self._load()

  
    # Index helpers (so search is keyword-based, not full-scan)           

    def _tokenise(self, text: str) -> list[str]:
        """Split text into lowercase words for indexing / querying."""
        return [w.lower() for w in text.split() if w]

    def _add_to_index(self, index: dict, key_text: str, isbn: str):
        for token in self._tokenise(key_text):
            index.setdefault(token, [])
            if isbn not in index[token]:
                index[token].append(isbn)

    def _remove_from_index(self, index: dict, key_text: str, isbn: str):
        for token in self._tokenise(key_text):
            if token in index and isbn in index[token]:
                index[token].remove(isbn)
                if not index[token]:
                    del index[token]

    def _rebuild_indexes(self):
        """Rebuild both indexes from scratch (called after load)."""
        self._title_index = {}
        self._author_index = {}
        for book in self._books.values():
            self._add_to_index(self._title_index, book.title, book.isbn)
            self._add_to_index(self._author_index, book.author, book.isbn)

   
    # Persistence                                                          
    

    def _load(self):
        """Load book data from the JSON file if it exists."""
        if not os.path.exists(self.data_file):
            return
        try:
            with open(self.data_file, "r", encoding="utf-8") as f:
                raw: dict = json.load(f)
            for isbn, data in raw.items():
                self._books[isbn] = Book.from_dict(data)
            self._rebuild_indexes()
        except (json.JSONDecodeError, KeyError) as exc:
            print(f"[WARNING] Could not load data file: {exc}")

    def save(self):
        """Persist all book data to the JSON file."""
        os.makedirs(os.path.dirname(self.data_file), exist_ok=True)
        with open(self.data_file, "w", encoding="utf-8") as f:
            json.dump(
                {isbn: book.to_dict() for isbn, book in self._books.items()},
                f,
                indent=2,
            )

    
    # CRUD operations                                                      
   

    def add_book(self, isbn: str, title: str, author: str,
                 genre: str = "General", copies: int = 1) -> Book:
        """
        Add a new book or increase copies if ISBN already exists.
        Raises ValueError for invalid inputs.
        """
        isbn = isbn.strip().upper()

        if not isbn or not title.strip() or not author.strip():
            raise ValueError("ISBN, title, and author are all required.")
        if copies < 1:
            raise ValueError("Number of copies must be at least 1.")

        if isbn in self._books:
            # Duplicate ISBN — just add more copies
            existing = self._books[isbn]
            existing.total_copies += copies
            existing.available += copies
            self.save()
            return existing

        book = Book(isbn, title, author, genre, copies)
        self._books[isbn] = book
        self._add_to_index(self._title_index, title, isbn)
        self._add_to_index(self._author_index, author, isbn)
        self.save()
        return book

    def remove_book(self, isbn: str) -> Book:
        """
        Permanently remove a book by ISBN.
        Raises KeyError if not found; ValueError if copies are still issued.
        """
        isbn = isbn.strip().upper()
        book = self._get_or_raise(isbn)

        if book.issued_to:
            raise ValueError(
                f"Cannot remove '{book.title}' — "
                f"{len(book.issued_to)} copy/copies are still on loan."
            )

        del self._books[isbn]
        self._remove_from_index(self._title_index, book.title, isbn)
        self._remove_from_index(self._author_index, book.author, isbn)
        self.save()
        return book

   
    # Search                                                               
   

    def search(self, query: str, field: str = "any") -> list[Book]:
        """
        Search books by title, author, isbn, or genre.

        field options: 'title' | 'author' | 'isbn' | 'genre' | 'any'
        Returns a list of matching Book objects (deduplicated).
        """
        query = query.strip()
        if not query:
            return []

        matched_isbns: set[str] = set()

        if field in ("isbn", "any"):
            if query.upper() in self._books:
                matched_isbns.add(query.upper())

        if field in ("title", "any"):
            for token in self._tokenise(query):
                for isbn in self._title_index.get(token, []):
                    matched_isbns.add(isbn)

        if field in ("author", "any"):
            for token in self._tokenise(query):
                for isbn in self._author_index.get(token, []):
                    matched_isbns.add(isbn)

        if field in ("genre", "any"):
            query_lower = query.lower()
            for book in self._books.values():
                if query_lower in book.genre.lower():
                    matched_isbns.add(book.isbn)

        return [self._books[isbn] for isbn in matched_isbns]

    def get_all_books(self, sort_by: str = "title") -> list[Book]:
        """
        Return all books sorted by a given field.
        sort_by options: 'title' | 'author' | 'isbn' | 'genre' | 'available'
        """
        books = list(self._books.values())
        sort_key_map = {
            "title": lambda b: b.title.lower(),
            "author": lambda b: b.author.lower(),
            "isbn": lambda b: b.isbn,
            "genre": lambda b: b.genre.lower(),
            "available": lambda b: -b.available,   # most available first
        }
        key_fn = sort_key_map.get(sort_by, sort_key_map["title"])
        return sorted(books, key=key_fn)

  
    # Issue / Return                                                       
   

    def issue_book(self, isbn: str, member_id: str) -> str:
        """Issue a copy; returns due-date string."""
        book = self._get_or_raise(isbn.strip().upper())
        due_date = book.issue(member_id)
        self.save()
        return due_date

    def return_book(self, isbn: str, member_id: str):
        """Accept a returned copy."""
        book = self._get_or_raise(isbn.strip().upper())
        book.return_book(member_id)
        self.save()

    
    # Reports                                                              
   

    def generate_report(self) -> dict:
        """
        Return a summary report dict:
            total_books, total_copies, issued_count, available_count,
            overdue_loans, genre_breakdown, top_issued
        """
        total_books = len(self._books)
        total_copies = sum(b.total_copies for b in self._books.values())
        issued_count = sum(len(b.issued_to) for b in self._books.values())
        available_count = sum(b.available for b in self._books.values())

        # Overdue loans
        overdue = []
        today = datetime.now()
        for book in self._books.values():
            for member_id, due_str in book.issued_to.items():
                due_date = datetime.strptime(due_str, "%Y-%m-%d")
                if today > due_date:
                    days_late = (today - due_date).days
                    overdue.append({
                        "title": book.title,
                        "isbn": book.isbn,
                        "member": member_id,
                        "due": due_str,
                        "days_late": days_late,
                    })

        # Genre breakdown
        genre_count: dict[str, int] = {}
        for book in self._books.values():
            genre_count[book.genre] = genre_count.get(book.genre, 0) + 1

        # Top 5 most-issued (by how many copies are currently out)
        top_issued = sorted(
            self._books.values(),
            key=lambda b: len(b.issued_to),
            reverse=True,
        )[:5]

        return {
            "total_books": total_books,
            "total_copies": total_copies,
            "issued_count": issued_count,
            "available_count": available_count,
            "overdue_loans": overdue,
            "genre_breakdown": genre_count,
            "top_issued": [
                {"title": b.title, "loans": len(b.issued_to)}
                for b in top_issued if b.issued_to
            ],
        }

   
    # Internal helpers                                                     
   

    def _get_or_raise(self, isbn: str) -> Book:
        if isbn not in self._books:
            raise KeyError(f"No book found with ISBN '{isbn}'.")
        return self._books[isbn]

    def __len__(self) -> int:
        return len(self._books)
