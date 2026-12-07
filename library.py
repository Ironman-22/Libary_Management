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
            # 5. Borrow
            # 6. Return
            # 7. Sort
            # 8. Delete
            print("0. Exit")

            choice = input("Enter your choice: ").strip()

            if choice == "1":
                title = input("Enter book title: ").strip()
                author = input("Enter author name: ").strip()

                if not title or not author:
                    print("Title and author cannot be empty.")
                    continue

                next_id = max(
                    (
                        book["id"]
                        for book in books
                        if type(book.get("id")) is int
                    ),
                    default=0,
                ) + 1
                books.append(
                    {
                        "id": next_id,
                        "title": title,
                        "author": author,
                        "available": True,
                    }
                )
                save_books()
                print(f"Book '{title}' by {author} added (ID: {next_id}).")

            elif choice == "2":
                if not books:
                    print("No books in the library.")
                    continue

                print("\n--- Library Books ---")
                for book in books:
                    book_id = book.get("id", "-")
                    title = book.get("title", "Unknown")
                    author = book.get("author", "Unknown")
                    status = "Available" if book.get("available", True) else "Borrowed"
                    print(
                        f"ID: {book_id} | Title: {title} | "
                        f"Author: {author} | Status: {status}"
                    )

            # elif choice == "3":  # Search
            # elif choice == "4":  # Availability
            # elif choice == "5":  # Borrow
            # elif choice == "6":  # Return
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
