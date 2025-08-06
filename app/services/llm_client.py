# app/services/llm_client.py
import os
from flask import current_app
from google import genai
from google.genai import types
from app.utils.editorjs import editorjs_to_markdown, markdown_to_editorjs
from app.utils.recaptcha import verify_recaptcha

# Инициализация клиента
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def handle_enhance_text(data):
    try:
        # Проверка reCAPTCHA
        recaptcha_response = data.get("g_recaptcha_response")
        if not recaptcha_response or not verify_recaptcha(
            recaptcha_response, action="enhance"
        ):
            return ("Подтвердите, что вы не робот", 400)

        description = data.get("description", "").strip()
        config = data.get("config", "").strip()
        json_data = data.get("editorjson")

        if not json_data:
            return ("Не передан json с содержимым Editor.js", 400)

        markdown = editorjs_to_markdown(json_data["blocks"])

        current_app.logger.info("Начат запрос к Gemini для улучшения текста")

        system_prompt = """
Ты — опытный системный аналитик 1С, твоя задача — формировать хорошо структурированные технические задания в формате Markdown.

Требования:
- Строго соблюдай синтаксис Markdown.
- Для ненумерованных списков используй **только символ `-`**, не используй `*`.
- Не используй обратные кавычки (`) для выделения текста. Вместо них используй обычные двойные кавычки (").
- Перед списками (начинающимися с '-', или '1.') обязательно добавляй пустую строку.
- Перед вложенными списками (начинающимися с '-', или '1.1') обязательно добавляй пустую строку.
- Не смешивай нумерованные и ненумерованные списки на одном уровне вложенности. Если используется нумерация ("1.", "2." и т. д.), все подпункты этого уровня также должны быть нумерованными ("1.1", "1.2" и т. д.), а не начинаться с "-".
- Перед заголовками (##, ### и т. д.) также должна быть пустая строка.
- Не добавляй HTML-теги, только Markdown.
- Используй `*курсив*` или `**жирный**` только при необходимости.
- Не добавляй комментарии, заголовки вроде "Отредактировано:", "Результат:" и т. п. — только тело ТЗ.
""".strip()

        user_prompt = f"""
Задача: Ниже представлен черновик технического задания, заполненный клиентом. 
Улучши его формулировки, сохрани деловой стиль, отредактируй и структурируй текст без искажения смысла. 
Верни результат строго в формате Markdown, без лишних комментариев или слов.
Следуй общей структуре, не добавляй лишние разделы.

Описание задачи:
{description}

Конфигурация 1С:
{config}

Черновик ТЗ:
{markdown}
""".strip()

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=user_prompt,
            config=types.GenerateContentConfig(
                temperature=0.6,
                max_output_tokens=2048,
                top_p=1.0,
                top_k=1,
                thinking_config=types.ThinkingConfig(thinking_budget=0),
                system_instruction=[system_prompt],
            ),
        )

        result = response.text.strip()

        blocks = markdown_to_editorjs(result)
        json_data["blocks"] = blocks
        return json_data

    except Exception as e:
        current_app.logger.exception(f"Ошибка при обращении к LLM: {e}")
        return ("Ошибка при обращении к LLM", 500)
