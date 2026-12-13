"""Library Management System - conflict-demo version"""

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


def sort_books():
    """Prompt for a sort option and print books in the chosen order."""
    if not books:
        print("No books found")
        return

    print("\nSort books by:")
    print("1. Newest first")
    print("2. Title (A-Z)")
    print("3. Author (A-Z)")
    choice = input("Enter your choice: ").strip()

    if choice == "1":
        keyed = []
        for index, book in enumerate(books):
            ts = None
            for ts_field in ("timestamp", "created_at", "added_at"):
                candidate = book.get(ts_field)
                if candidate is not None and candidate != "":
                    ts = candidate
                    break

            if ts is not None:
                if isinstance(ts, (int, float)) and not isinstance(ts, bool):
                    ts_key = (1, 2, ts)
                else:
                    ts_key = (1, 1, str(ts))
            else:
                ts_key = (0, 0, "")

            book_id = book.get("id")
            if book_id is not None and book_id != "":
                if isinstance(book_id, (int, float)) and not isinstance(book_id, bool):
                    id_key = (1, 2, book_id)
                elif isinstance(book_id, str):
                    stripped_id = book_id.strip()
                    if stripped_id.isdigit() or (
                        stripped_id.startswith("-") and stripped_id[1:].isdigit()
                    ):
                        id_key = (1, 2, int(stripped_id))
                    else:
                        id_key = (1, 1, stripped_id)
                else:
                    id_key = (1, 1, str(book_id))
            else:
                id_key = (0, 0, "")

            keyed.append((ts_key, id_key, index, book))

        keyed.sort(key=lambda item: (item[0], item[1], item[2]), reverse=True)
        sorted_books = [item[3] for item in keyed]
    elif choice == "2":
        sorted_books = sorted(
            books,
            key=lambda book: (
                ("" if book.get("title") is None else str(book.get("title"))).lower(),
                "" if book.get("title") is None else str(book.get("title")),
            ),
        )
    elif choice == "3":
        sorted_books = sorted(
            books,
            key=lambda book: (
                ("" if book.get("author") is None else str(book.get("author"))).lower(),
                "" if book.get("author") is None else str(book.get("author")),
                ("" if book.get("title") is None else str(book.get("title"))).lower(),
            ),
        )
    else:
        print("Invalid choice.")
        return

    print("\n--- Sorted Library Books ---")
    for index, book in enumerate(sorted_books, start=1):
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


def delete_book():
    """Prompt for a book title, confirm deletion, remove it, and save."""
    title_query = input("Enter book title to delete: ").strip()
    if not title_query:
        print("Book not found")
        return

    target = title_query.lower()
    match_index = None
    for index, book in enumerate(books):
        book_title = book.get("title")
        if book_title is not None and str(book_title).strip().lower() == target:
            match_index = index
            break

    if match_index is None:
        print("Book not found")
        return

    matched_title = books[match_index].get("title", title_query)
    confirm = input(
        f"Are you sure you want to delete '{matched_title}'? (y/n): "
    ).strip().lower()
    if confirm in ("y", "yes"):
        books.pop(match_index)
        save_books()
        print(f"Book '{matched_title}' deleted successfully.")
    else:
        print("Deletion cancelled.")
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
def search_books():
    """Prompt for a search term and print books matching title, author, or ISBN."""
    term = input("Enter search term (title, author, or ISBN): ").strip().lower()
    if not term:
        print("Search term cannot be empty.")
        return

    matches = []
    for index, book in enumerate(books, start=1):
        raw_title = book.get("title")
        raw_author = book.get("author")
        raw_isbn = book.get("isbn")

        title_text = "" if raw_title is None else str(raw_title)
        author_text = "" if raw_author is None else str(raw_author)
        isbn_text = "" if raw_isbn is None else str(raw_isbn)

        if (
            term in title_text.lower()
            or term in author_text.lower()
            or term in isbn_text.lower()
        ):
            raw_id = book.get("id")
            book_id = index if raw_id is None else raw_id
            title = title_text if title_text else "Unknown"
            author = author_text if author_text else "Unknown"

            raw_available = book.get("available")
            available = 0 if raw_available is None else raw_available
            copies = book.get("copies")
            if copies is not None:
                availability_text = f"Available: {available}/{copies} copies"
            elif isinstance(available, bool):
                availability_text = (
                    "Availability: Available"
                    if available
                    else "Availability: Unavailable"
                )
            elif isinstance(available, int):
                availability_text = f"Available: {available} copies"
            else:
                availability_text = f"Availability: {available}"

            matches.append(
                f"ID: {book_id} | {title} by {author} | {availability_text}"
            )

    if not matches:
        print("No books found")
        return

    print("\n--- Search Results ---")
    for line in matches:
        print(line)


def check_availability():
    """Prompt for a book title and print its availability or issued status."""
    title_query = input("Enter book title: ").strip().lower()
    if not title_query:
        print("Title cannot be empty.")
        return

    found = False
    for book in books:
        raw_title = book.get("title")
        if raw_title is None:
            continue
        book_title = str(raw_title)
        if book_title.strip().lower() == title_query:
            found = True
            raw_available = book.get("available")
            raw_copies = book.get("copies")
            available = 0 if raw_available is None else raw_available
            copies = 0 if raw_copies is None else raw_copies
            if available > 0:
                print(
                    f"{book_title} - Available: {available}/{copies} copies"
                )
            else:
                print(
                    f"{book_title} is currently issued "
                    f"({available}/{copies} copies left)."
                )

    if not found:
        print("Book not found")


def main():
    """Run the main CLI menu loop for the library management system."""
    load_books()
try:
        while True:
            print("\n=== Library Book Management System ===")
            print("1. Add book")
            print("2. Display books")
            # 3. Search
            print("4. Check availability")
            # 5. Borrow
            # 6. Return
            # 7. Sort
            # 8. Delete
            print("3. Search books")
            print("4. Check availability")
            print("5. Borrow book")
            print("6. Return book")
            print("7. Sort books")
            print("8. Delete book")
            print("0. Exit")

            choice = input("Enter your choice: ").strip()
            if choice == "1":
                add_book()

            elif choice == "2":
                display_books()

            # elif choice == "3":  # Search
            elif choice == "4":
                check_availability()
            # elif choice == "4":  # Availability
            elif choice == "5":
                borrow_book()

            elif choice == "6":
                return_book()

            elif choice == "3":
                search_books()

            elif choice == "4":
                check_availability()

            # elif choice == "5":  # Borrow
            # elif choice == "6":  # Return
            elif choice == "7":
                sort_books()

            elif choice == "8":
                delete_book()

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
