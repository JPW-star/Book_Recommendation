
import os
import chromadb
from django.core.management.base import BaseCommand
from django.conf import settings
from books.models import Book
from openai import OpenAI
from dotenv import load_dotenv

# .env 로드 (API KEY) - 절대 경로 지정
env_path = os.path.join(settings.BASE_DIR, '.env')
load_dotenv(env_path)

class Command(BaseCommand):
    help = 'Embed all books descriptions and store them in ChromaDB'

    def handle(self, *args, **options):
        self.stdout.write("🚀 Starting book embedding process...")
        
        api_key = os.getenv("OPENAI_API_KEY")
        self.stdout.write(f"🔑 Loaded API Key: {api_key[:10] if api_key else 'None'}...")
        
        if not api_key:
            self.stdout.write(self.style.ERROR("❌ OPENAI_API_KEY is missing in .env"))
            return

        client = OpenAI(
            api_key=api_key,
            base_url="https://gms.ssafy.io/gmsapi/api.openai.com/v1"
        )

        # ChromaDB setup (Persistent)
        # 프로젝트 루트 기준 Back/vector_storage 에 저장
        persist_directory = os.path.join(settings.BASE_DIR, 'vector_storage')
        chroma_client = chromadb.PersistentClient(path=persist_directory)
        
        # 컬렉션 생성 (이미 있으면 가져옴)
        collection = chroma_client.get_or_create_collection(name="books_v1")
        
        # 전체 책 조회
        all_books = Book.objects.all()
        total_count = all_books.count()
        self.stdout.write(f"📚 Total books to process: {total_count}")

        if total_count == 0:
            self.stdout.write(self.style.WARNING("⚠️ No books found in DB."))
            return

        batch_size = 100
        processed_count = 0

        # Batch Processing
        self.stdout.write(f"ℹ️ Starting loop with batch_size={batch_size}")
        for i in range(0, total_count, batch_size):
            batch_books = all_books[i : i + batch_size]
            self.stdout.write(f"   Processing batch {i} to {i+batch_size} (Count: {len(batch_books)})...")
            
            ids = []
            documents = []
            metadatas = []
            
            for book in batch_books:
                # 텍스트 정제 (제목 + 설명)
                desc = book.description if book.description else "줄거리 정보 없음"
                # 너무 긴 텍스트는 자름 (OpenAI Token Limit 방지, 보통 8191토큰이지만 안전하게 줄임)
                text_content = f"Title: {book.title}\nAuthor: {book.author}\nDescription: {desc}"
                text_content = text_content[:8000] 

                ids.append(str(book.id))
                documents.append(text_content)
                metadatas.append({
                    "id": book.id,
                    "title": book.title, 
                    "category": book.category.name if book.category else "Unknown"
                })

            try:
                self.stdout.write("      Call OpenAI API...")
                # 1. Embedding API Call (Batch)
                response = client.embeddings.create(
                    input=documents,
                    model="text-embedding-3-small"
                )
                embeddings = [item.embedding for item in response.data]
                
                self.stdout.write("      Save to ChromaDB...")
                # 2. Store in ChromaDB
                collection.upsert(
                    ids=ids,
                    embeddings=embeddings,
                    metadatas=metadatas,
                    documents=documents 
                )
                
                processed_count += len(batch_books)
                self.stdout.write(f"✅ Processed batch. Total: {processed_count}/{total_count}")

            except Exception as e:
                self.stdout.write(self.style.ERROR(f"❌ Error in batch {i}: {e}"))
                import traceback
                traceback.print_exc()

        self.stdout.write(self.style.SUCCESS("🎉 All books embedded and stored in ChromaDB!"))
