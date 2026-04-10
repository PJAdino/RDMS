from flask import Flask,jsonify, render_template, request, redirect, url_for
import RDBMS
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# --- READ (Display all books) ---
@app.route('/')
def index():
    table_data = RDBMS.get_table("Books")
    # If the file is empty or missing, send an empty list
    #books = table_data["rows"] if table_data else []
    return jsonify(table_data)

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
    return jsonify({"status": "success", "message": "Operation completed"})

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
    return jsonify({"status": "success", "message": "Operation completed"})

# --- DELETE (Remove a book) ---
@app.route('/delete/<book_title>')
def delete(book_title):
    RDBMS.delete_row(book_title, RDBMS.table_contract)
    return jsonify({"status": "success", "message": "Operation completed"})

if __name__ == "__main__":
    
    # Create the database file if it's missing before starting
    import os
    if not os.path.exists("Books.json"):
        RDBMS.save_to_disk(RDBMS.table_contract)
    app.run(host="0.0.0.0", port=5000, debug=True)