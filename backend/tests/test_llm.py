import unittest
from unittest.mock import MagicMock, patch

from app.services.llm import LLMConfigError, generate_answer


class GenerateAnswerConfigTests(unittest.TestCase):
    def test_missing_api_key_has_setup_message(self):
        with patch("app.services.llm.GROK_API_KEY", "  "):
            with self.assertRaisesRegex(LLMConfigError, "GROK_API_KEY is not set"):
                generate_answer("question", [])

    def test_api_key_and_prompt_are_passed_to_grok_client(self):
        response = MagicMock()
        response.choices[0].message.content = "generated answer"
        client = MagicMock()
        client.chat.completions.create.return_value = response
        sources = [{"file": "sample.pdf", "page": 2, "text": "source passage"}]
        history = [{"role": "user", "content": "previous question"}]
        with (
            patch("app.services.llm.GROK_API_KEY", " valid-api-key "),
            patch("app.services.llm.GROK_MODEL", "grok-test"),
            patch("app.services.llm.OpenAI", return_value=client) as create_client,
        ):
            answer = generate_answer("question", sources, history)

        self.assertEqual(answer, "generated answer")
        create_client.assert_called_once_with(
            api_key="valid-api-key", base_url="https://api.x.ai/v1"
        )
        client.chat.completions.create.assert_called_once()
        call = client.chat.completions.create.call_args.kwargs
        self.assertEqual(call["model"], "grok-test")
        self.assertEqual(len(call["messages"]), 1)
        prompt = call["messages"][0]["content"]
        self.assertIn("source passage", prompt)
        self.assertIn("previous question", prompt)
        self.assertIn("QUESTION: question", prompt)


if __name__ == "__main__":
    unittest.main()
