import sqlite3
c=sqlite3.connect('todo.db')
print(list(c.execute("SELECT name FROM sqlite_master WHERE type='table'")))
