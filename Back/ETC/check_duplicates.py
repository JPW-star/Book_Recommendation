
import json
import os
import sys

def check_duplicates():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    file_path = os.path.join(base_dir, 'fixtures', 'master_data.json')
    
    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        return

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        print(f"Error reading file: {e}")
        return

    print(f"🔍 Checking for duplicates in {len(data)} books...")
    
    isbn_counts = {}
    pk_counts = {}
    duplicates = []
    
    for item in data:
        # Check ISBN13
        isbn = item.get('fields', {}).get('isbn13')
        if isbn:
            if isbn in isbn_counts:
                isbn_counts[isbn] += 1
                duplicates.append(f"Duplicate ISBN: {isbn} (Title: {item.get('fields', {}).get('title')})")
            else:
                isbn_counts[isbn] = 1
        
        # Check PK
        pk = item.get('pk')
        if pk:
            if pk in pk_counts:
                pk_counts[pk] += 1
                print(f"⚠️ Duplicate PK found: {pk}")
            else:
                pk_counts[pk] = 1

    unique_isbns = len(isbn_counts)
    total_books = len(data)
    duplicate_count = len(duplicates)

    print("\n📊 Result:")
    print(f"Total Books in file: {total_books}")
    print(f"Unique ISBNs: {unique_isbns}")
    
    if duplicate_count == 0:
        print("\n✅ No duplicate ISBNs found. The data is clean.")
    else:
        print(f"\n❌ Found {duplicate_count} duplicates!")
        for dup in duplicates[:10]: # Show first 10
            print(f"   - {dup}")
        if duplicate_count > 10:
            print(f"   ... and {duplicate_count - 10} more.")

if __name__ == "__main__":
    check_duplicates()
