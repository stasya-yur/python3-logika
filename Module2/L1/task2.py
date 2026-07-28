import pandas as pd

books = [
    "1984",
    "Лісова пісня",
    "Кайдашева сім'я",
    "Гаррі Поттер і філософський камінь",
    "Володар перснів"
]

authors = [
    "Джордж Оруелл",
    "Леся Українка",
    "Іван Нечуй-Левицький",
    "Дж. К. Роулінг",
    "Дж. Р. Р. Толкін"
]

favorite_books = pd.Series(books, index=authors)

print(favorite_books)
