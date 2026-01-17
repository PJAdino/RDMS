from flask import Flask, render_template, request, redirect, url_for
import RDBMS

app = Flask(__name__)

# --- READ (Display all books) ---
@app.route('/')
def index():
    table_data = RDBMS.get_table("Books")
    # If the file is empty or missing, send an empty list
    books = table_data["rows"] if table_data else []
    return render_template('index.html', books=books)

# --- CREATE (Add a new book) ---
@app.route('/add', methods=['POST'])
def add():
    new_book = {
        "book_id": request.form.get("book_id"),
        "genre": request.form.get("genre"),
        "pages": int(request.form.get("pages")),
        "author": request.form.get("author")
    }
    RDBMS.insert_into_table(new_book, RDBMS.table_contract)
    return redirect(url_for('index'))

# --- UPDATE (Change existing data) ---
@app.route('/update', methods=['POST'])
def update():
    target_title = request.form.get("book_id")
    column = request.form.get("column_to_change")
    new_value = request.form.get("new_value")
    
    # Type conversion for pages
    if column == "pages":
        new_value = int(new_value)
        
    RDBMS.update_row(target_title, column, new_value, RDBMS.table_contract)
    return redirect(url_for('index'))

# --- DELETE (Remove a book) ---
@app.route('/delete/<book_title>')
def delete(book_title):
    RDBMS.delete_row(book_title, RDBMS.table_contract)
    return redirect(url_for('index'))

if __name__ == '__main__':
    # Create the database file if it's missing before starting
    import os
    if not os.path.exists("Books.json"):
        RDBMS.save_to_disk(RDBMS.table_contract)
    app.run(debug=True)