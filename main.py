"""
main.py — Entry point for the Library Book Inventory Manager.

Run:   python main.py

All menu logic lives here. Business logic is in library.py / book.py.
Display logic is in display.py.
"""

import sys
from library import Library
from display import (
    print_menu, print_book_table, print_book_detail, print_report,
    print_success, print_error, print_warning, print_info,
    prompt, header, divider, C,
)


# Menu action handlers                      

def action_add_book(lib: Library):
    """Collect book details from user and add to library."""
    header("Add Book")
    isbn   = prompt("ISBN")
    title  = prompt("Title")
    author = prompt("Author")
    genre  = prompt("Genre", required=False, default="General")

    copies_str = prompt("Number of Copies", required=False, default="1")
    try:
        copies = int(copies_str)
    except ValueError:
        print_error("Copies must be a whole number. Defaulting to 1.")
        copies = 1

    try:
        book = lib.add_book(isbn, title, author, genre, copies)
        print_success(
            f"Added: '{book.title}' by {book.author} "
            f"({book.total_copies} copy/copies)."
        )
    except ValueError as exc:
        print_error(str(exc))


def action_search(lib: Library):
    """Search books by keyword, optionally filtered by field."""
    header("Search Books")
    query = prompt("Search query")
    print(f"\n  Filter by field:")
    print(f"  {C.DIM}1=Title  2=Author  3=ISBN  4=Genre  5=Any{C.RESET}")
    field_map = {"1": "title", "2": "author", "3": "isbn", "4": "genre", "5": "any"}
    choice = prompt("Field", required=False, default="5")
    field = field_map.get(choice, "any")

    results = lib.search(query, field)
    if results:
        print_info(f"Found {len(results)} result(s) for '{query}'.")
        print_book_table(results, title=f"Search: '{query}'")
    else:
        print_warning(f"No books found for '{query}'.")


def action_view_all(lib: Library):
    """Display all books with sort control."""
    header("View All Books")
    print(f"  Sort by:  {C.DIM}1=Title  2=Author  3=ISBN  4=Genre  5=Availability{C.RESET}")
    sort_map = {"1": "title", "2": "author", "3": "isbn", "4": "genre", "5": "available"}
    choice = prompt("Sort", required=False, default="1")
    sort_by = sort_map.get(choice, "title")

    books = lib.get_all_books(sort_by=sort_by)
    if not books:
        print_warning("Library is empty. Add some books first.")
        return
    print_book_table(books, title=f"All Books (sorted by {sort_by})")


def action_book_detail(lib: Library):
    """Show full detail card for one book."""
    header("Book Detail")
    isbn = prompt("ISBN")
    # Try direct lookup first; fall back to search
    books = lib.search(isbn, field="isbn")
    if not books:
        # Maybe user typed part of a title
        books = lib.search(isbn, field="title")
    if not books:
        print_error(f"No book found for '{isbn}'.")
        return
    if len(books) == 1:
        print_book_detail(books[0])
    else:
        print_info(f"{len(books)} matches found. Showing all:")
        print_book_table(books)


def action_issue(lib: Library):
    """Issue a book copy to a member."""
    header("Issue Book")
    isbn      = prompt("ISBN")
    member_id = prompt("Member ID")
    try:
        due_date = lib.issue_book(isbn, member_id)
        print_success(f"Issued. Due back by: {C.YELLOW}{due_date}{C.RESET}")
    except (KeyError, ValueError) as exc:
        print_error(str(exc))


def action_return(lib: Library):
    """Accept a returned book copy."""
    header("Return Book")
    isbn      = prompt("ISBN")
    member_id = prompt("Member ID")
    try:
        lib.return_book(isbn, member_id)
        print_success("Book returned successfully. Thank you!")
    except (KeyError, ValueError) as exc:
        print_error(str(exc))


def action_remove(lib: Library):
    """Permanently delete a book from the library."""
    header("Remove Book")
    isbn = prompt("ISBN to remove")
    # Confirm with the user
    books = lib.search(isbn, field="isbn")
    if not books:
        print_error(f"No book found with ISBN '{isbn}'.")
        return
    print_book_detail(books[0])
    confirm = prompt("Type YES to confirm permanent deletion", required=False)
    if confirm.upper() != "YES":
        print_warning("Removal cancelled.")
        return
    try:
        removed = lib.remove_book(isbn)
        print_success(f"'{removed.title}' has been removed from the library.")
    except (KeyError, ValueError) as exc:
        print_error(str(exc))


def action_report(lib: Library):
    """Generate and display the full library report."""
    report = lib.generate_report()
    print_report(report)


#Main loop 


ACTIONS = {
    "1": action_add_book,
    "2": action_search,
    "3": action_view_all,
    "4": action_book_detail,
    "5": action_issue,
    "6": action_return,
    "7": action_remove,
    "8": action_report,
}


def main():
    print(f"\n{C.BOLD}{C.BLUE}  Welcome to the Library Book Inventory Manager{C.RESET}")
    print(f"  {C.DIM}Data file: data/books.json{C.RESET}\n")

    lib = Library(data_file="data/books.json")
    print_info(f"Library loaded — {len(lib)} unique title(s) on record.")

    while True:
        print_menu()
        try:
            choice = input(f"  {C.BOLD}Enter option:{C.RESET} ").strip()
        except (KeyboardInterrupt, EOFError):
            # Ctrl+C / Ctrl+D → graceful exit
            choice = "0"

        if choice == "0":
            print(f"\n{C.CYAN}  Goodbye. Data has been saved.{C.RESET}\n")
            sys.exit(0)

        action_fn = ACTIONS.get(choice)
        if action_fn:
            try:
                action_fn(lib)
            except Exception as exc:
                # Catch-all so a bug never crashes the whole program
                print_error(f"Unexpected error: {exc}")
        else:
            print_warning("Invalid option. Enter a number from the menu.")

        # Pause so user can read the output before the menu redraws
        input(f"\n  {C.DIM}Press Enter to continue…{C.RESET}")


if __name__ == "__main__":
    main()
