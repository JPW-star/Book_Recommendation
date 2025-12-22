
import os
import sys
import django
import chromadb
from django.conf import settings

# Django 설정 로드
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "book_system.settings")
django.setup()

def check_chromadb():
    print("🔍 ChromaDB 상태 점검 시작...")
    
    persist_directory = os.path.join(settings.BASE_DIR, 'vector_storage')
    
    if not os.path.exists(persist_directory):
        print(f"❌ 벡터 저장소 폴더가 없습니다: {persist_directory}")
        return

    try:
        client = chromadb.PersistentClient(path=persist_directory)
        collection = client.get_collection(name="books_v1")
        
        count = collection.count()
        print(f"✅ 저장된 벡터(도서) 개수: {count}개")
        
        if count > 0:
            # 샘플 데이터 1개 조회
            sample = collection.peek(limit=1)
            print("\n[샘플 데이터 확인]")
            print(f"ID: {sample['ids'][0]}")
            print(f"Metadata: {sample['metadatas'][0]}")
            # print(f"Document: {sample['documents'][0][:50]}...") 
        else:
            print("⚠️ 컬렉션은 있지만 데이터가 0개입니다.")
            
    except Exception as e:
        print(f"❌ 에러 발생: {e}")
        # 컬렉션이 없는 경우 에러가 날 수 있음

if __name__ == "__main__":
    check_chromadb()
