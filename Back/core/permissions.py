from rest_framework.permissions import SAFE_METHODS, BasePermission


def is_owner(user, obj, field: str = "user") -> bool:
    """True when ``obj.<field>`` is ``user`` (compares ids, no extra query)."""
    if user is None or not user.is_authenticated:
        return False
    owner_id = getattr(obj, f"{field}_id", None)
    if owner_id is None:
        owner = getattr(obj, field, None)
        owner_id = getattr(owner, "pk", None)
    return owner_id == user.pk


class IsOwnerOrReadOnly(BasePermission):
    """Read for everyone; write only for the object's owner (``owner_field``, default ``user``)."""

    owner_field = "user"
    message = "본인만 수정하거나 삭제할 수 있습니다."

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        field = getattr(view, "owner_field", self.owner_field)
        return is_owner(request.user, obj, field)


class IsStaff(BasePermission):
    message = "관리자만 사용할 수 있습니다."

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.is_staff)
