import asyncio
import json

import aiohttp
import requests


class TranslateTask:
    def __init__(self, raw, langfrom="en", langto="zh-CN", result=None, secret=None):
        self.langfrom = langfrom
        self.langto = langto
        self.raw = raw
        self.result = result
        self.secret = secret


async def async_ollama_translate(data, ollama_url="http://100.84.199.63:11434", proxy=None):
    """
    使用本地 Ollama API 实现翻译，替换原 Google Translate 逻辑。
    - 使用 /api/generate 端点生成翻译。
    - 提示模板：假设源语言为英文，目标为 langto。
    - 支持流式响应，收集完整输出。
    - 重试机制保留。
    """
    error = 0
    prompt = f"Translate the following text from {data.langfrom} to {data.langto} without any additional explanation: {data.raw}"
    
    while error <= 3:
        try:
            async with aiohttp.ClientSession(trust_env=True) as session:
                async with session.post(
                    f"{ollama_url}/api/generate",
                    proxy=proxy,  # 如果 Ollama 支持代理，否则忽略
                    json={
                        "model": "qwen3:0.6b",  # 用户指定的模型
                        "prompt": prompt,
                        "stream": True  # 流式响应
                    }
                ) as response:
                    response.raise_for_status()
                    
                    result = ""
                    async for line in response.content:
                        if line:
                            chunk = json.loads(line)
                            if "response" in chunk:
                                result += chunk["response"]
                            if chunk.get("done", False):
                                break
                    
                    data.result = result.strip()  # 去除多余空格
                return
        except Exception as e:
            error += 1
            # 可以添加日志，但这里 pass 继续重试
            pass


async def async_translate(text, langto="zh-CN", proxy=None):
    task = TranslateTask(raw=text, langto=langto)
    await async_ollama_translate(task, proxy=proxy)
    return task.result


def ollama_translate(data, ollama_url="http://100.84.199.63:11434", proxy=None):
    """
    同步版本，使用 requests 调用 Ollama API。
    """
    prompt = f"Translate the following text from {data.langfrom} to {data.langto} without any additional explanation: {data.raw}"
    
    response = requests.post(
        f"{ollama_url}/api/generate",
        json={
            "model": "qwen3:0.6b",
            "prompt": prompt,
            "stream": False  # 同步版本用非流式以简化
        },
        proxies={"https": proxy} if proxy else None
    )
    
    response.raise_for_status()
    json_response = response.json()
    data.result = json_response.get("response", "").strip()


def translate(text, langto="zh-CN", proxy=None):
    task = TranslateTask(raw=text, langto=langto)
    ollama_translate(task, proxy=proxy)
    return task.result


# 示例Demo
async def main(proxy=None):  # 移除代理示例，因为 Ollama 是本地
    text = await async_translate("Hello, world! system user: function calling", proxy=proxy)
    print(f"Async Translated text: {text}")
    print("Translated text:", translate("hello world", proxy=proxy))


if __name__ == "__main__":
    asyncio.run(main())