"""Embed books into the Chroma vector store (incremental).

    python manage.py embed_books                 # new/changed books only, prune deleted ones
    python manage.py embed_books --rebuild       # drop the collection and embed everything
    python manage.py embed_books --dry-run       # show what would change, no API calls

Run it while the API server is stopped (Chroma's local mode is single-process), or restart
the server afterwards. The API key is never printed.
"""

from django.core.management.base import BaseCommand, CommandError

from recommendations import conf
from recommendations.clients import get_embedder
from recommendations.errors import AINotConfigured, EmbeddingModelMismatch, VectorStoreError
from recommendations.retrieval.indexing import IndexingAborted, SyncReport, sync_index
from recommendations.retrieval.vector_store import get_vector_store

MAX_BATCH_SIZE = 2048


class Command(BaseCommand):
    help = "도서 임베딩을 계산해 벡터 DB(Chroma)에 증분 저장합니다."

    def add_arguments(self, parser):
        parser.add_argument(
            "--rebuild",
            action="store_true",
            help="컬렉션을 지우고 모든 도서를 다시 임베딩합니다(임베딩 모델을 바꿀 때 필요).",
        )
        parser.add_argument(
            "--batch-size",
            type=int,
            default=100,
            help="임베딩 API 한 번에 보낼 도서 수 (기본 100)",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="API를 호출하지 않고 바뀔 내용만 보여 줍니다.",
        )

    def handle(self, *args, **options):
        batch_size = options["batch_size"]
        if not 1 <= batch_size <= MAX_BATCH_SIZE:
            raise CommandError(f"--batch-size는 1~{MAX_BATCH_SIZE} 사이여야 합니다.")
        rebuild, dry_run = options["rebuild"], options["dry_run"]

        embedder = None
        model = conf.embedding_model()
        if not dry_run:
            try:
                embedder = get_embedder()
            except AINotConfigured as exc:
                raise CommandError(
                    "OPENAI_API_KEY가 설정되지 않았습니다. Back/.env를 확인하세요."
                ) from exc
            model = embedder.model

        store = get_vector_store()
        mode = "rebuild" if rebuild else "incremental"
        self.stdout.write(
            f"collection={store.name} location={store.location} model={model} mode={mode}"
            + (" (dry-run)" if dry_run else "")
        )

        try:
            report = sync_index(
                store=store,
                embedder=embedder,
                model=model,
                rebuild=rebuild,
                batch_size=batch_size,
                dry_run=dry_run,
                progress=self.stdout.write,
            )
        except EmbeddingModelMismatch as exc:
            raise CommandError(
                f"컬렉션이 다른 임베딩 모델로 만들어졌습니다. 현재 설정({model})으로 바꾸려면 "
                "--rebuild를 붙여 다시 실행하세요."
            ) from exc
        except IndexingAborted as exc:
            self._summary(exc.report)
            raise CommandError(str(exc)) from exc
        except VectorStoreError as exc:
            raise CommandError(f"벡터 DB 작업에 실패했습니다 ({exc.reason}).") from exc

        self._summary(report)
        if report.failures:
            raise CommandError(
                f"{len(report.failures)}개 배치({report.failed_books}권)가 실패했습니다. "
                "다시 실행하면 실패한 도서만 이어서 임베딩합니다."
            )

    def _summary(self, report: SyncReport) -> None:
        verb = "임베딩 예정" if report.dry_run else "임베딩"
        self.stdout.write(
            f"도서 {report.total_books}권: {verb} {report.embedded}, 변경 없음 {report.unchanged}, "
            f"정리 {report.pruned}, 실패 {report.failed_books}"
        )
        for failure in report.failures:
            status = f", HTTP {failure.status_code}" if failure.status_code else ""
            self.stdout.write(
                self.style.WARNING(
                    f"  실패 배치: id {failure.first_id}~{failure.last_id} "
                    f"({failure.size}권, {failure.reason}{status})"
                )
            )
        if not report.failures and not report.aborted:
            self.stdout.write(self.style.SUCCESS("완료"))
