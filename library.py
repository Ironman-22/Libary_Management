"""Command-line Library Book Management System."""

import json

BOOKS_FILE = "books.json"
books = []


def load_books():
    """Load books from books.json into the global books list."""
    try:
        with open(BOOKS_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
    except FileNotFoundError:
        books.clear()
        return books
    except (json.JSONDecodeError, OSError) as exc:
        print(f"Warning: Could not load {BOOKS_FILE} ({exc}). Starting empty.")
        books.clear()
        return books

    if isinstance(data, list) and all(isinstance(item, dict) for item in data):
        books.clear()
        books.extend(data)
    else:
        print(f"Warning: {BOOKS_FILE} has unexpected format. Starting empty.")
        books.clear()
    return books


def save_books():
    """Save the global books list to books.json."""
    try:
        with open(BOOKS_FILE, "w", encoding="utf-8") as file:
            json.dump(books, file, indent=4, ensure_ascii=False)
    except OSError as exc:
        print(f"Error: Could not save {BOOKS_FILE} ({exc}).")


def add_book():
    """Prompt for book details, add the book to the global list, and save."""
    book = {}
    for key, prompt_label, error_label in (
        ("title", "title", "Title"),
        ("author", "author", "Author"),
        ("subject", "subject", "Subject"),
        ("isbn", "ISBN", "ISBN"),
    ):
        value = input(f"Enter {prompt_label}: ").strip()
        if not value:
            print(f"{error_label} cannot be empty.")
            return
        book[key] = value

    for key, label in (("year", "Year"), ("copies", "Copies")):
        try:
            value = int(input(f"Enter {label.lower()}: ").strip())
        except ValueError:
            print(f"{label} must be a valid integer.")
            return
        if value <= 0:
            print(f"{label} must be a positive integer.")
            return
        book[key] = value

    book["available"] = book["copies"]
    books.append(book)
    save_books()
    print(f"Book '{book['title']}' by {book['author']} added.")


def display_books():
    """Print all books with available/total copies, or 'No books found'."""
    if not books:
        print("No books found")
        return

    print("\n--- Library Books ---")
    for index, book in enumerate(books, start=1):
        title = book.get("title", "Unknown")
        author = book.get("author", "Unknown")
        subject = book.get("subject", "Unknown")
        isbn = book.get("isbn", "N/A")
        year = book.get("year", "N/A")
        available = book.get("available", 0)
        copies = book.get("copies", 0)
        print(
            f"{index}. {title} by {author} | Subject: {subject} | "
            f"ISBN: {isbn} | Year: {year} | Available: {available}/{copies} copies"
        )


def borrow_book():
    """Prompt for a book title, decrement available copies if possible, and save."""
    title = input("Enter book title: ").strip()
    target = title.lower()
    matched_book = next(
        (
            book
            for book in books
            if target
            and isinstance(book.get("title"), str)
            and book["title"].strip().lower() == target
        ),
        None,
    )

    if matched_book is None:
        print("Book not found")
        return

    available = matched_book.get("available", 0)
    if available <= 0:
        print("No copies available")
        return

    matched_book["available"] = available - 1
    save_books()
    print(
        f"Book '{matched_book['title']}' borrowed successfully. "
        f"Available copies: {matched_book['available']}."
    )


def return_book():
    """Prompt for a book title, increment available copies if possible, and save."""
    title = input("Enter book title: ").strip()
    target = title.lower()
    matched_book = next(
        (
            book
            for book in books
            if target
            and isinstance(book.get("title"), str)
            and book["title"].strip().lower() == target
        ),
        None,
    )

    if matched_book is None:
        print("Book not found")
        return

    available = matched_book.get("available", 0)
    copies = matched_book.get("copies", 0)
    if available >= copies:
        print("All copies are already in the library")
        return

    matched_book["available"] = available + 1
    save_books()
    print(
        f"Book '{matched_book['title']}' returned successfully. "
        f"Available copies: {matched_book['available']}."
    )


def main():
    """Run the main CLI menu loop for the library management system."""
    load_books()

    try:
        while True:
            print("\n=== Library Book Management System ===")
            print("1. Add book")
            print("2. Display books")
            # 3. Search
            # 4. Availability
            print("5. Borrow book")
            print("6. Return book")
            # 7. Sort
            # 8. Delete
            print("0. Exit")

            choice = input("Enter your choice: ").strip()

            if choice == "1":
                add_book()

            elif choice == "2":
                display_books()

            # elif choice == "3":  # Search
            # elif choice == "4":  # Availability
            elif choice == "5":
                borrow_book()

            elif choice == "6":
                return_book()

            # elif choice == "7":  # Sort
            # elif choice == "8":  # Delete

            elif choice == "0":
                save_books()
                print("Goodbye!")
                break

            else:
                print("Invalid choice. Please try again.")
    except (EOFError, KeyboardInterrupt):
        print("\nExiting...")
        save_books()


if __name__ == "__main__":
    main()
