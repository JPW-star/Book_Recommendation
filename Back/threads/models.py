from django.conf import settings
from django.core.validators import MaxLengthValidator
from django.db import models

COMMENT_MAX_LENGTH = 1000


class Thread(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="threads"
    )
    book = models.ForeignKey("books.Book", on_delete=models.PROTECT, related_name="threads")
    title = models.CharField("제목", max_length=200)
    content = models.TextField("내용")
    read_date = models.DateField("읽은 날", null=True, blank=True)
    is_hidden = models.BooleanField("숨김", default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "스레드"
        verbose_name_plural = "스레드"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["book", "-created_at"], name="threads_thread_book_idx"),
            models.Index(fields=["user", "-created_at"], name="threads_thread_user_idx"),
        ]

    def __str__(self):
        return self.title


class ThreadLike(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="thread_likes"
    )
    thread = models.ForeignKey(Thread, on_delete=models.CASCADE, related_name="likes")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "스레드 좋아요"
        verbose_name_plural = "스레드 좋아요"
        constraints = [
            models.UniqueConstraint(fields=["user", "thread"], name="unique_thread_like"),
        ]

    def __str__(self):
        return f"user {self.user_id} likes thread {self.thread_id}"


class Comment(models.Model):
    thread = models.ForeignKey(Thread, on_delete=models.CASCADE, related_name="comments")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="comments"
    )
    content = models.TextField("내용", validators=[MaxLengthValidator(COMMENT_MAX_LENGTH)])
    is_hidden = models.BooleanField("숨김", default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "댓글"
        verbose_name_plural = "댓글"
        ordering = ["created_at"]
        indexes = [
            models.Index(fields=["thread", "created_at"], name="threads_comment_thread_idx"),
        ]

    def __str__(self):
        # no related-object access here: admin/list rendering must not trigger extra queries
        preview = self.content[:30] + ("…" if len(self.content) > 30 else "")
        return f"#{self.pk} (thread {self.thread_id}) {preview}"
