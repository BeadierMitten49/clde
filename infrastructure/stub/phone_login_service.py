class StubPhoneLoginService:

    class PhoneNumberInvalidError(Exception): ...
    class CodeInvalid(Exception): ...
    class SessionPasswordNeededError(Exception): ...
    class WrongPassword(Exception): ...

    async def send_code(self, phone: str) -> None:
        print(f"[STUB] Sending code to {phone}")

    async def confirm_code(self, phone: str, code: str) -> str:
        print(f"[STUB] Confirming code {code} for {phone}")
        raise self.SessionPasswordNeededError
        # return f"stub_session_string_{phone}"

    async def confirm_2fa(self, password: str) -> str:
        print(f"[STUB] Confirming 2FA with password {password}")
        return f"stub_session_string_2fa_{password}"
