import time
from dataclasses import dataclass
from typing import List, Dict, Any

import requests


@dataclass
class AIConfig:
    api_key: str
    model: str
    base_url: str = "https://api.openai.com/v1"
    timeout: int = 120
    temperature: float = 0.2

    def headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }


class AIServiceError(RuntimeError):
    pass


def _build_url(config: AIConfig, path: str) -> str:
    return f"{config.base_url.rstrip('/')}/{path.lstrip('/')}"


def call_chat_completion(messages: List[Dict[str, str]], config: AIConfig) -> str:
    payload: Dict[str, Any] = {
        "model": config.model,
        "messages": messages,
        "temperature": config.temperature,
    }
    url = _build_url(config, "chat/completions")
    response = requests.post(url, headers=config.headers(), json=payload, timeout=config.timeout)
    if response.status_code != 200:
        raise AIServiceError(f"AI service responded with status {response.status_code}: {response.text}")

    data = response.json()
    try:
        message = data["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError) as exc:
        raise AIServiceError(f"Unexpected AI service response format: {data}") from exc
    return message


def translate_with_ai(text: str, config: AIConfig, target_language: str = "zh-CN") -> str:
    messages = [
        {
            "role": "system",
            "content": "You are a professional academic translator. Translate the user provided text into Simplified Chinese while keeping terminology accurate.",
        },
        {
            "role": "user",
            "content": f"Translate the following text into {target_language} and keep the original structure when possible:\n\n{text}",
        },
    ]
    return call_chat_completion(messages, config)


def summarize_with_ai(text: str, config: AIConfig, max_words: int = 120) -> str:
    messages = [
        {
            "role": "system",
            "content": "You are a medical research assistant who writes concise literature summaries in Simplified Chinese.",
        },
        {
            "role": "user",
            "content": (
                "根据以下摘要内容，提炼研究目的、方法、关键发现和潜在意义，"
                f"使用不超过{max_words}个中文词语进行总结。如果原文缺乏相关信息，请明确说明。\n\n{text}"
            ),
        },
    ]
    return call_chat_completion(messages, config)


def rate_limit(delay: float) -> None:
    if delay <= 0:
        return
    time.sleep(delay)

