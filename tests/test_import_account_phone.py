import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from domain.models.account import AccountStatus
from infrastructure.stub.account_repository import InMemoryAccountRepository
from infrastructure.stub.session_repository import InMemorySessionRepository
from infrastructure.stub.phone_login_service import StubPhoneLoginService
from application.use_cases.account.import_account_phone import ImportAccountPhone


async def test_phone_login_success():
    print("\n=== Test: successful phone login ===")

    use_case = ImportAccountPhone(
        phone_login_service=StubPhoneLoginService(),
        account_repository=InMemoryAccountRepository(),
        session_repository=InMemorySessionRepository(),
    )

    await use_case.send_code("+79001234567")

    account = await use_case.confirm_code("+79001234567", "12345")

    assert account.id is not None, "account.id должен быть проставлен"
    assert account.phone == "+79001234567", "phone должен совпадать"
    assert account.status == AccountStatus.ACTIVE, "статус должен быть ACTIVE"

    print(f"✓ Аккаунт создан: id={account.id}, phone={account.phone}, status={account.status}")


async def test_phone_login_2fa():
    print("\n=== Test: phone login with 2FA ===")

    account_repo = InMemoryAccountRepository()
    session_repo = InMemorySessionRepository()

    use_case = ImportAccountPhone(
        phone_login_service=StubPhoneLoginService(),
        account_repository=account_repo,
        session_repository=session_repo,
    )

    await use_case.send_code("+79009999999")
    account = await use_case.confirm_2fa("+79009999999", "mypassword")

    assert account.id is not None, "account.id должен быть проставлен"
    assert account.phone == "+79009999999", "phone должен совпадать"

    session = session_repo.get(account.id)
    assert session is not None, "session_string должен быть сохранён"
    assert "2fa" in session, "session_string должен содержать 2fa метку"

    print(f"✓ Аккаунт создан с 2FA: id={account.id}, session={session}")


async def test_session_saved():
    print("\n=== Test: session is saved correctly ===")

    account_repo = InMemoryAccountRepository()
    session_repo = InMemorySessionRepository()

    use_case = ImportAccountPhone(
        phone_login_service=StubPhoneLoginService(),
        account_repository=account_repo,
        session_repository=session_repo,
    )

    await use_case.send_code("+79001111111")
    account = await use_case.confirm_code("+79001111111", "99999")

    session = session_repo.get(account.id)
    assert session == f"stub_session_string_+79001111111", "session_string должен совпадать"

    print(f"✓ Сессия сохранена корректно: {session}")


async def main():
    await test_phone_login_success()
    await test_phone_login_2fa()
    await test_session_saved()
    print("\n✓ Все тесты прошли успешно")


if __name__ == "__main__":
    asyncio.run(main())
