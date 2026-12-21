from django.db import migrations

# spec §2 gamification: default badges
BADGES = [
    ("FIRST_THREAD", "첫 기록", "첫 번째 스레드를 작성했어요.", "THREAD_COUNT", 1, "✍️"),
    ("THREAD_5", "소통의 시작", "스레드를 5개 작성했어요.", "THREAD_COUNT", 5, "💬"),
    ("ATTENDANCE_10", "꾸준함의 증명", "10일 출석했어요.", "ATTENDANCE_COUNT", 10, "📅"),
    ("READ_10", "열 권의 여정", "책을 10권 다 읽었어요.", "READ_COUNT", 10, "📚"),
    ("REVIEWER_5", "별점 감별사", "책 5권에 별점을 남겼어요.", "RATING_COUNT", 5, "⭐"),
    ("FOLLOWER_10", "작은 정원사", "팔로워가 10명이 되었어요.", "FOLLOWER_COUNT", 10, "🌱"),
    ("COMMENT_20", "수다쟁이", "댓글을 20개 남겼어요.", "COMMENT_COUNT", 20, "🗨️"),
]


def seed_badges(apps, schema_editor):
    Badge = apps.get_model("gamification", "Badge")
    for code, name, description, rule, threshold, icon in BADGES:
        Badge.objects.update_or_create(
            code=code,
            defaults={
                "name": name,
                "description": description,
                "rule": rule,
                "threshold": threshold,
                "icon": icon,
            },
        )


def unseed_badges(apps, schema_editor):
    Badge = apps.get_model("gamification", "Badge")
    Badge.objects.filter(code__in=[row[0] for row in BADGES]).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("gamification", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_badges, unseed_badges),
    ]
