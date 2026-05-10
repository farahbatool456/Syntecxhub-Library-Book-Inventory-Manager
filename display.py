"""
display.py — Terminal display helpers with color support.

All print/formatting logic lives here so main.py stays clean.
Uses ANSI escape codes (gracefully disabled if terminal doesn't support them).
"""

import os
import sys
from book import Book



# Color codes                                                          


def _supports_color() -> bool:
    """Detect whether the terminal supports ANSI colors."""
    if sys.platform == "win32":
        # Windows 10+ supports ANSI via ENABLE_VIRTUAL_TERMINAL_PROCESSING
        return os.environ.get("TERM") is not None or "WT_SESSION" in os.environ
    return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()


USE_COLOR = _supports_color()


class C:
    """ANSI color constants."""
    RESET   = "\033[0m"  if USE_COLOR else ""
    BOLD    = "\033[1m"  if USE_COLOR else ""
    RED     = "\033[91m" if USE_COLOR else ""
    GREEN   = "\033[92m" if USE_COLOR else ""
    YELLOW  = "\033[93m" if USE_COLOR else ""
    BLUE    = "\033[94m" if USE_COLOR else ""
    MAGENTA = "\033[95m" if USE_COLOR else ""
    CYAN    = "\033[96m" if USE_COLOR else ""
    WHITE   = "\033[97m" if USE_COLOR else ""
    DIM     = "\033[2m"  if USE_COLOR else ""



# Reusable primitives                                                  

def print_success(msg: str):
    print(f"{C.GREEN}✓  {msg}{C.RESET}")

def print_error(msg: str):
    print(f"{C.RED}✗  {msg}{C.RESET}")

def print_warning(msg: str):
    print(f"{C.YELLOW}⚠  {msg}{C.RESET}")

def print_info(msg: str):
    print(f"{C.CYAN}ℹ  {msg}{C.RESET}")

def divider(char: str = "─", width: int = 68):
    print(f"{C.DIM}{char * width}{C.RESET}")

def header(title: str, width: int = 68):
    print()
    divider("═", width)
    padding = (width - len(title) - 2) // 2
    print(f"{C.BOLD}{C.BLUE}{'═' * padding} {title} {'═' * padding}{C.RESET}")
    divider("═", width)



# Book table                                                          


# Column widths
_COL = {"isbn": 13, "title": 28, "author": 20, "genre": 12, "copies": 9}

def _row(isbn, title, author, genre, copies, color=""):
    """Format one table row."""
    return (
        f"{color}"
        f"{isbn:<{_COL['isbn']}}"
        f"{title:<{_COL['title']}}"
        f"{author:<{_COL['author']}}"
        f"{genre:<{_COL['genre']}}"
        f"{copies:^{_COL['copies']}}"
        f"{C.RESET}"
    )

def print_book_table(books: list[Book], title: str = "Books"):
    if not books:
        print_warning("No books to display.")
        return

    header(title)
    # Table header row
    print(
        f"{C.BOLD}"
        f"{'ISBN':<{_COL['isbn']}}"
        f"{'Title':<{_COL['title']}}"
        f"{'Author':<{_COL['author']}}"
        f"{'Genre':<{_COL['genre']}}"
        f"{'Avail/Total':^{_COL['copies']}}"
        f"{C.RESET}"
    )
    divider()

    for book in books:
        # Truncate long strings to fit the column
        isbn   = book.isbn[:_COL["isbn"]-1]
        title_ = book.title[:_COL["title"]-1]
        author = book.author[:_COL["author"]-1]
        genre  = book.genre[:_COL["genre"]-1]
        copies = f"{book.available}/{book.total_copies}"

        # Color row based on availability
        if book.available == 0:
            color = C.RED
        elif book.available < book.total_copies:
            color = C.YELLOW
        else:
            color = C.GREEN

        print(_row(isbn, title_, author, genre, copies, color))

    divider()
    print(f"{C.DIM}  Green = all available  |  Yellow = partially issued  |  Red = all issued{C.RESET}")
    print()



# Single book detail card                                             


def print_book_detail(book: Book):
    header(f"Book Detail — {book.isbn}")
    fields = [
        ("Title",   book.title),
        ("Author",  book.author),
        ("Genre",   book.genre),
        ("ISBN",    book.isbn),
        ("Copies",  f"{book.available} available / {book.total_copies} total"),
    ]
    for label, value in fields:
        print(f"  {C.BOLD}{label:<10}{C.RESET} {value}")

    if book.issued_to:
        divider()
        print(f"  {C.BOLD}Active Loans:{C.RESET}")
        for member, due in book.issued_to.items():
            overdue_flag = (
                f" {C.RED}[OVERDUE]{C.RESET}" if book.is_overdue(member) else ""
            )
            print(f"    • Member {C.CYAN}{member}{C.RESET}  →  due {due}{overdue_flag}")
    print()



# Report display                                                      

def print_report(report: dict):
    header("Library Report")

    # Summary numbers
    stats = [
        ("Total unique titles",  report["total_books"],    C.BLUE),
        ("Total physical copies",report["total_copies"],   C.BLUE),
        ("Currently issued",     report["issued_count"],   C.YELLOW),
        ("Currently available",  report["available_count"],C.GREEN),
        ("Overdue loans",        len(report["overdue_loans"]), C.RED),
    ]
    for label, value, color in stats:
        bar_len = min(value, 40)
        bar = "█" * bar_len
        print(f"  {label:<26} {color}{value:>4}  {bar}{C.RESET}")

    # Genre breakdown
    divider()
    print(f"\n  {C.BOLD}Genre Breakdown{C.RESET}")
    for genre, count in sorted(report["genre_breakdown"].items(),
                               key=lambda x: -x[1]):
        bar = "▪" * count
        print(f"    {genre:<18} {C.MAGENTA}{count:>3}  {bar}{C.RESET}")

    # Top issued
    if report["top_issued"]:
        divider()
        print(f"\n  {C.BOLD}Most Active Books (current loans){C.RESET}")
        for i, item in enumerate(report["top_issued"], 1):
            print(f"    {i}. {item['title'][:40]}  {C.CYAN}({item['loans']} loan/s){C.RESET}")

    # Overdue loans
    if report["overdue_loans"]:
        divider()
        print(f"\n  {C.BOLD}{C.RED}Overdue Loans{C.RESET}")
        for loan in report["overdue_loans"]:
            print(
                f"    • {loan['title'][:30]}  "
                f"Member: {C.CYAN}{loan['member']}{C.RESET}  "
                f"Due: {loan['due']}  "
                f"{C.RED}({loan['days_late']} days late){C.RESET}"
            )
    else:
        divider()
        print_success("No overdue loans.")

    print()



# Main menu                                                            

def print_menu():
    header("Library Book Inventory Manager")
    menu_items = [
        ("1", "Add Book"),
        ("2", "Search Books"),
        ("3", "View All Books"),
        ("4", "Book Detail / Loan Info"),
        ("5", "Issue Book"),
        ("6", "Return Book"),
        ("7", "Remove Book"),
        ("8", "Generate Report"),
        ("0", "Exit"),
    ]
    for key, label in menu_items:
        print(f"  {C.BOLD}{C.CYAN}[{key}]{C.RESET}  {label}")
    divider()
    print()



# Input prompt                                                         

def prompt(label: str, required: bool = True, default: str = "") -> str:
    """
    Display a labeled input prompt.
    If 'required' is True and user enters nothing, re-prompt.
    If 'required' is False and user enters nothing, return 'default'.
    """
    suffix = f" [{default}]" if default else (" *" if required else "")
    while True:
        value = input(f"  {C.BOLD}{label}{suffix}:{C.RESET} ").strip()
        if value:
            return value
        if not required:
            return default
        print_warning(f"{label} is required.")
