"""Object permissions for threads and comments (spec §4.5).

| action          | allowed                                   |
|-----------------|-------------------------------------------|
| PATCH thread    | author                                    |
| DELETE thread   | author, staff                             |
| PATCH comment   | comment author                            |
| DELETE comment  | comment author, thread author, staff      |

Lookups use visibility-filtered querysets first, so hidden content is a 404 (not 403) for
non-staff before these checks run.
"""

from rest_framework.permissions import SAFE_METHODS, BasePermission

from core.permissions import is_owner


def _is_staff(user) -> bool:
    return bool(user and user.is_authenticated and user.is_staff)


class ThreadObjectPermission(BasePermission):
    message = "작성자만 수정하거나 삭제할 수 있습니다."

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        if request.method == "DELETE":
            return is_owner(request.user, obj) or _is_staff(request.user)
        return is_owner(request.user, obj)


class CommentObjectPermission(BasePermission):
    """Needs ``comment.thread`` loaded (``select_related("thread")``) for the thread-owner rule."""

    message = "댓글을 수정하거나 삭제할 권한이 없습니다."

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        if request.method == "DELETE":
            return (
                is_owner(request.user, obj)
                or is_owner(request.user, obj.thread)
                or _is_staff(request.user)
            )
        return is_owner(request.user, obj)
