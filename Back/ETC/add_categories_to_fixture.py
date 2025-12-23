
import json
import os

CATEGORIES = [
    (1, "소설"), (2, "시/에세이"), (3, "경제/경영"), (4, "자기계발"),
    (5, "인문/사회/역사"), (6, "과학/IT"), (7, "어린이/청소년"),
    (8, "만화/웹툰"), (9, "수험서/자격증"), (10, "기타")
]

def add_categories():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    file_path = os.path.join(base_dir, 'fixtures', 'master_data.json')
    
    if not os.path.exists(file_path):
        print("File not found.")
        return

    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    # Check if categories already exist
    has_categories = any(item.get('model') == 'books.category' for item in data)
    
    if has_categories:
        print("Categories already exist in the file.")
        return

    print("Adding categories...")
    category_data = []
    for pk, name in CATEGORIES:
        category_data.append({
            "model": "books.category",
            "pk": pk,
            "fields": {"name": name}
        })
        
    # Prepend categories
    final_data = category_data + data
    
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(final_data, f, ensure_ascii=False, indent=4)
        
    print("✅ Categories added to master_data.json")

if __name__ == "__main__":
    add_categories()
