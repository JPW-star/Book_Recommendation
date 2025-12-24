from django.db import migrations

def create_initial_badges(apps, schema_editor):
    Badge = apps.get_model('badges', 'Badge')
    
    # 1. 스레드 작성 배지
    Badge.objects.get_or_create(
        code='THREAD_5',
        defaults={
            'name': '소통의 시작',
            'description': '스레드를 5개 이상 작성하여 활발한 소통을 시작했습니다.'
        }
    )
    
    # 2. 출석 배지
    Badge.objects.get_or_create(
        code='ATTENDANCE_10',
        defaults={
            'name': '꾸준함의 증명',
            'description': '10회 이상 출석하여 꾸준함을 증명했습니다.'
        }
    )

def remove_initial_badges(apps, schema_editor):
    Badge = apps.get_model('badges', 'Badge')
    Badge.objects.filter(code__in=['THREAD_5', 'ATTENDANCE_10']).delete()

class Migration(migrations.Migration):

    dependencies = [
        ('badges', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(create_initial_badges, remove_initial_badges),
    ]
