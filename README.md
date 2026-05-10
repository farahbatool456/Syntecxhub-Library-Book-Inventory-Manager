# 📚 Library Book Inventory Manager

A clean, menu-driven command-line application for managing a library's book inventory.
Built with Python OOP principles, HashMap-style dict lookups, and JSON persistence.

---

## Features

| Feature | Details |
|---|---|
| Add books | ISBN, title, author, genre, copies — duplicates increase stock |
| Search | By title, author, ISBN, or genre with keyword indexing |
| View all | Sortable table (title / author / ISBN / genre / availability) |
| Issue books | Assigns a 14-day due date, validates availability |
| Return books | Validates active loan before accepting return |
| Remove books | Guards against removing books still on loan |
| Reports | Summary stats, genre breakdown, top issued, overdue list |
| Color output | ANSI colors for availability states and overdue warnings |
| Persistence | All data saved to `data/books.json` on every write |

---

## Project Structure

```
library_manager/
├── main.py          ← Entry point / menu loop
├── book.py          ← Book data model (OOP)
├── library.py       ← Library class (CRUD, search, reports)
├── display.py       ← All terminal output / color helpers
├── data/
│   └── books.json   ← Persistent storage (auto-created)
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Quick Start

```bash
# No installation needed — pure standard library
git clone https://github.com/your-username/library-manager.git
cd library-manager
python main.py
```

Requires **Python 3.8+**. No third-party packages.

---

## How It Works

### Data structures

```
Library._books = {
    "ISBN-001": Book(...),   ← O(1) lookup by ISBN (HashMap)
    "ISBN-002": Book(...),
    ...
}

Library._title_index = {
    "clean": ["ISBN-001"],   ← Inverted index for keyword search
    "code":  ["ISBN-001"],
    ...
}
```

`Book.issued_to` maps `member_id → due_date_string` for tracking active loans.

### File persistence

Every write operation (`add_book`, `issue_book`, `return_book`, `remove_book`)
calls `Library.save()`, which serialises all books to `data/books.json`.
On startup, `Library._load()` reads the file and reconstructs the in-memory state.

### Search

Search tokenises both the query and the indexed fields (title, author).
This means searching "martin" returns books by "Robert C. Martin" even though
the query doesn't match the full name.

---

## Sample Session

```
  Welcome to the Library Book Inventory Manager
  Data file: data/books.json

ℹ  Library loaded — 10 unique title(s) on record.

════ Library Book Inventory Manager ════
  [1]  Add Book
  [2]  Search Books
  [3]  View All Books
  [4]  Book Detail / Loan Info
  [5]  Issue Book
  [6]  Return Book
  [7]  Remove Book
  [8]  Generate Report
  [0]  Exit

  Enter option: 5

════ Issue Book ════
  ISBN *: ISBN-001
  Member ID *: MEM-999
✓  Issued. Due back by: 2026-05-24
```

---

## OOP Design

| Class | Responsibility |
|---|---|
| `Book` | Encapsulates one title: metadata, availability, loans, serialisation |
| `Library` | Manages the collection: CRUD, indexing, search, reports, persistence |

`display.py` is a module (not a class) — it contains pure functions that format
and print data. Keeping display separate from business logic makes both easier to test.

---

## Extending the Project

- **GUI**: Replace `display.py` and `main.py` with a Tkinter or web front-end;
  `Library` and `Book` require zero changes.
- **Database**: Swap `_load` / `save` in `Library` for SQLite calls.
- **Member model**: Add a `Member` class and a members dictionary alongside `_books`.
- **Fine calculation**: `Book.is_overdue()` already exists — multiply days late by a daily rate.

---

## License

MIT — free to use, modify, and distribute.
