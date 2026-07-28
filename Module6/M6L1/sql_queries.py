import sqlite3
conn = sqlite3.connect('Artistc.db')
c = conn.cursor()

# Запитання 1. Інформація про скількох художників представлена у базі даних?
c.execute("SELECT COUNT(*) FROM artists;")
print(c.fetchall())

# Запитання 2. Скільки жінок (Female) у базі?
c.execute("SELECT COUNT(*) FROM artists WHERE Gender='Female';")
print(c.fetchall())

# Запитання 3. Скільки людей у базі даних народилися до 1900 року?
c.execute('SELECT COUNT(*) FROM artists WHERE "Birth Year"<1900;')
print(c.fetchall())

# Запитання 4*. Як звати найстаршого художника?
c.execute('SELECT Name FROM artists ORDER BY "Birth Year" ASC LIMIT 1;')
print(c.fetchall())

