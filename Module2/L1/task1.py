import pandas as pd

books = [
    "1984",
    "Лісова пісня",
    "Кайдашева сім'я",
    "Гаррі Поттер і філософський камінь",
    "Володар перснів"
]

favorite_books = pd.Series(books)
favorite_books.index += 1

print(favorite_books)
