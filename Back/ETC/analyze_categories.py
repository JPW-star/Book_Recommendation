
import json
import os
import sys

# 카테고리 정의
CATEGORIES = {
    1: "소설",
    2: "시/에세이",
    3: "경제/경영",
    4: "자기계발",
    5: "인문/사회/역사",
    6: "과학/IT",
    7: "어린이/청소년",
    8: "만화/웹툰",
    9: "수험서/자격증",
    10: "기타"
}

def analyze_data():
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

    category_counts = {k: 0 for k in CATEGORIES.keys()}
    
    for item in data:
        cat_id = item.get('fields', {}).get('category')
        if cat_id in category_counts:
            category_counts[cat_id] += 1

    output_file = os.path.join(os.path.dirname(file_path), '..', 'ETC', 'category_stats.txt')
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(f"📊 Total Books: {len(data)}\n\n")
        f.write("📚 Category Statistics:\n")
        f.write("-" * 30 + "\n")
        sorted_stats = sorted(category_counts.items(), key=lambda x: x[1], reverse=True)
        
        for cat_id, count in sorted_stats:
            cat_name = CATEGORIES.get(cat_id, "Unknown")
            percentage = (count / len(data)) * 100 if len(data) > 0 else 0
            f.write(f"{cat_name:<15} ({cat_id:>2}): {count:>5}권 ({percentage:.1f}%)\n")
        f.write("-" * 30 + "\n")
    
    print(f"Stats saved to {output_file}")

if __name__ == "__main__":
    analyze_data()
