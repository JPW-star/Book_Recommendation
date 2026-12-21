"""Compare the vector store with the book table (no API calls).

Usage::

    python manage.py vector_health            # report
    python manage.py vector_health --strict   # exit with an error when anything is off
"""

from django.core.management.base import BaseCommand, CommandError

from recommendations import conf
from recommendations.errors import VectorStoreError
from recommendations.retrieval.indexing import inspect_index
from recommendations.retrieval.vector_store import get_vector_store


def _count_line(label: str, ids: list[int], size: int) -> str:
    line = f"{label}: {len(ids)}"
    if ids and size:
        shown = ", ".join(str(book_id) for book_id in ids[:size])
        line += f" (예: {shown}{', ...' if len(ids) > size else ''})"
    return line


class Command(BaseCommand):
    help = "벡터 DB 상태(벡터 수, 임베딩 모델, 누락·변경·고아 벡터)를 점검합니다."

    def add_arguments(self, parser):
        parser.add_argument("--strict", action="store_true", help="문제가 있으면 실패로 끝냅니다.")
        parser.add_argument("--show", type=int, default=10, help="예시로 보여 줄 id 개수")

    def handle(self, *args, **options):
        try:
            health = inspect_index(get_vector_store(), conf.embedding_model())
        except VectorStoreError as exc:
            raise CommandError(f"벡터 DB를 읽지 못했습니다 ({exc.reason}).") from exc

        show = max(options["show"], 0)
        write = self.stdout.write
        write(f"collection: {health.collection} @ {health.location}")
        if not health.exists:
            write(self.style.WARNING("컬렉션이 없습니다. embed_books로 먼저 만드세요."))
        model_state = "OK" if health.model_matches else "MISMATCH"
        write(
            f"embedding model: collection={health.collection_model or '-'} "
            f"configured={health.configured_model} [{model_state}]"
        )
        write(f"dimension: {health.dimension or '-'}")
        write(f"vectors: {health.vector_count} / books: {health.book_count}")
        write(_count_line("missing (벡터 없는 도서)", health.missing_ids, show))
        write(_count_line("stale (내용이 바뀐 도서)", health.stale_ids, show))
        write(_count_line("orphan (삭제된 도서의 벡터)", health.orphan_ids, show))

        if health.healthy:
            write(self.style.SUCCESS("정상"))
            return
        rebuild = health.exists and not health.model_matches
        command = "embed_books --rebuild" if rebuild else "embed_books"
        write(self.style.WARNING(f"python manage.py {command} 로 갱신하세요."))
        if options["strict"]:
            raise CommandError("벡터 DB가 도서 데이터와 맞지 않습니다.")
