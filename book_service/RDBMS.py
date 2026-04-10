import json
import os

# 1. Define the Contract
table_contract = {
    "table_name": "Books",
    "primary_key": "book_id",
    "columns": {
        "book_id": "str", 
        "genre": "str",
        "pages": "int",
        "author": "str"
    },
    "rows": [] 
}

def get_table(table_name):
    file_path = f"{table_name}.json"
    if os.path.exists(file_path):
        with open(file_path, "r") as f:
            return json.load(f)
    else:
        return None

def save_to_disk(table):
    file_name = f"{table['table_name']}.json"
    with open(file_name, "w") as f:
        json.dump(table, f, indent=4)
    print(f"Success: {file_name} updated on disk! 💾")

def validate_row(new_row, table_contract):
    blueprint = table_contract["columns"]
    for column_name, expected_type in blueprint.items():
        if column_name not in new_row:
            print(f"Error: Missing {column_name}")
            return False
        provided_value = new_row[column_name]
        if type(provided_value).__name__ != expected_type:
            print(f"Error: {column_name} must be {expected_type}")
            return False
            
    new_id = new_row["book_id"]
    for existing_row in table_contract["rows"]:
        if existing_row["book_id"] == new_id:
            print("Invalid Data: Duplicate Primary Key (Book Title) found!")
            return False    
    return True
    
def insert_into_table(new_row, table_contract):
    # SYNC: Load latest data from disk before adding
    current_data = get_table(table_contract["table_name"])
    if current_data:
        table_contract["rows"] = current_data["rows"]

    if validate_row(new_row, table_contract):
        table_contract["rows"].append(new_row)
        save_to_disk(table_contract) 
        print(f"Success: Record added!")
    else:
        print("Insert failed.")   
        
def delete_row(target_id, table_contract):
    # SYNC: Load latest data from disk before filtering
    current_data = get_table(table_contract["table_name"])
    if current_data:
        updated_rows = [book for book in current_data["rows"] if book["book_id"] != target_id]
        table_contract["rows"] = updated_rows
        save_to_disk(table_contract)
    
def select_by_id(target_id, table_contract):
    current_data = get_table(table_contract["table_name"])
    rows = current_data["rows"] if current_data else table_contract["rows"]
    for book in rows:
        if book["book_id"] == target_id:
            return book
    return None 
    
def update_row(target_id, column_to_change, new_value, table_contract):
    # SYNC: Load latest data from disk before updating
    current_data = get_table(table_contract["table_name"])
    if current_data:
        table_contract["rows"] = current_data["rows"]

    for book in table_contract["rows"]:
        if book["book_id"] == target_id:
            book[column_to_change] = new_value
            save_to_disk(table_contract)
            return True
    return False    

def start_repl(table_contract):
    print("Welcome to MyDBMS. Type 'EXIT' to quit.")
    while True:
        query = input("SQL> ").strip()
        if not query:
            continue
        words = query.split()
        command_type = words[0].upper()
        if command_type == "EXIT":
            print("Goodbye!")
            break
        run_parser(command_type, words, table_contract)

def run_parser(action, words, table_contract):
    if action == "INSERT":
        new_row_dict = parse_insert(words, table_contract)
        insert_into_table(new_row_dict, table_contract)
        
    elif action == "SELECT":
        current_data = get_table(table_contract["table_name"])
        rows = current_data["rows"] if current_data else []
        if "WHERE" in words:
            eq_index = words.index("=")
            target_id = " ".join(words[eq_index + 1:]).strip("'\"")
            result = select_by_id(target_id, table_contract)
            print(f"Result: {result}")
        else:
            for row in rows:
                print(row)

    elif action == "DELETE":
        eq_index = words.index("=")
        target_id = " ".join(words[eq_index + 1:]).strip("'\"")
        delete_row(target_id, table_contract)
        print(f"Target '{target_id}' processed for deletion.") 

    elif action == "UPDATE":
        set_index = words.index("SET")
        where_index = words.index("WHERE")
        column_to_change = words[set_index + 1]
        new_val_parts = words[set_index + 3 : where_index]
        new_value = " ".join(new_val_parts).strip("'\"")
        if new_value.isdigit():
            new_value = int(new_value)
            
        target_id = " ".join(words[where_index + 3:]).strip("'\"")
        success = update_row(target_id, column_to_change, new_value, table_contract)
        if success:
            print(f"Success: Record '{target_id}' updated.")
        else:
            print("Update failed: Title not found.")      

def parse_insert(words, table_contract):
    val_index = words.index("VALUES")
    data_string = " ".join(words[val_index + 1:])
    clean_string = data_string.strip("()")
    raw_values = clean_string.split(",")
    
    final_values = []
    keys = list(table_contract["columns"].keys())
    
    for i, item in enumerate(raw_values):
        val = item.strip().strip("'").strip('"')
        expected_type = table_contract["columns"][keys[i]]
        if expected_type == "int" and val.isdigit():
            val = int(val)
        final_values.append(val)
        
    return dict(zip(keys, final_values))

# --- TESTING ---
if not os.path.exists("Books.json"):
    save_to_disk(table_contract)

if __name__ == "__main__":
    start_repl(table_contract)