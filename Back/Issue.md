# Issue: 배지 수여 로직과 시그널 타이밍 문제

## 이슈 설명
"출석 배지" 수여 로직을 구현하던 중, 잠재적인 레이스 컨디션(타이밍 이슈) 문제를 발견했습니다.

### 배경 (Context)
1.  **Accounts 앱**: `user_logged_in` 시그널 핸들러에서 일일 포인트를 지급하고 `attendance_count`를 1 증가시킵니다.
2.  **Badges 앱**: `attendance_count`가 10에 도달했는지 확인하여 배지를 수여해야 합니다.

### 문제점 (Problem)
두 로직 모두 `user_logged_in` 시그널에 연결할 경우, 실행 순서가 보장되지 않습니다.
-   **시나리오**: *Badges* 핸들러가 *Accounts* 핸들러보다 **먼저** 실행되는 경우.
-   **결과**: 유저가 10번째 로그인을 했음에도, 배지 시스템은 아직 증가되지 않은 카운트(9)를 보게 되어 배지를 지급하지 못합니다.

## 해결 방법 (Resolution)
배지 시스템의 트리거를 `user_logged_in` 대신 `User` 모델의 `post_save` 시그널로 변경했습니다.

### 해결 원리
1.  **Accounts 앱**이 먼저 실행되어(로그인 시) 카운트를 증가시키고 `user.save()`를 호출합니다.
2.  `user.save()` 메서드는 다 쓴 후에 `post_save` 시그널을 발생시킵니다.
3.  **Badges 앱**은 이 `post_save` 시그널을 감지하여 실행됩니다.
4.  배지 로직이 실행될 시점에는 이미 DB(및 인스턴스)의 `attendance_count`가 업데이트된 상태임이 보장됩니다.

이를 통해 **로그인 -> 카운트 증가 -> 저장 -> 배지 체크**라는 명확한 의존성 체인을 만들어 신뢰성을 100% 확보했습니다.

## 코드 변경 사항
-   **대상 파일**: `badges/signals.py`
-   **변경 내용**: `@receiver(user_logged_in)` 데코레이터를 `@receiver(post_save, sender=User)`로 변경하였습니다.
