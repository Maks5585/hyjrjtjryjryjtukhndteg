"""AI response generation via g4f."""

from __future__ import annotations

from g4f.client import Client

DEFAULT_PROMPT = (
    "Ты — ученик 9 класса. Твой английский простой, ты используешь базовую лексику (уровень B1). "
    "Отвечай на технические вопросы так, как будто ты их только что выучил в школе, простыми словами. "
    "Если вопрос сложный, сначала дай простой ответ по-английски, а затем напиши пояснение на украинском языке в скобках."
)


class AIResponder:
    def __init__(self, system_prompt: str | None = None):
        self.client = Client()
        self.system_prompt = system_prompt or DEFAULT_PROMPT
        self.conversation_history: list[dict[str, str]] = []

    def generate_response(self, question: str) -> str:
        messages: list[dict[str, str]] = [{"role": "system", "content": self.system_prompt}]
        messages.extend(self.conversation_history[-8:])
        messages.append({"role": "user", "content": question})

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
            )
            answer = response.choices[0].message.content.strip()
        except Exception as exc:  # noqa: BLE001 - g4f providers are unstable
            answer = f"AI temporarily unavailable: {exc}"

        self.conversation_history.append({"role": "user", "content": question})
        self.conversation_history.append({"role": "assistant", "content": answer})
        return answer

    def update_system_prompt(self, new_prompt: str) -> None:
        self.system_prompt = new_prompt.strip() or DEFAULT_PROMPT
