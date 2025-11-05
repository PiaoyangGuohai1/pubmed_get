import random
import time
from typing import Optional

import requests

try:  # pragma: no cover - allow running from both source and bundled builds
    from .ai_services import (
        AIConfig,
        AIServiceError,
        rate_limit,
        summarize_with_ai,
        translate_with_ai,
    )
except ImportError:  # pragma: no cover
    from ai_services import (  # type: ignore
        AIConfig,
        AIServiceError,
        rate_limit,
        summarize_with_ai,
        translate_with_ai,
    )


def translate_text(query: str, appid: str, appkey: str, apispeed: float) -> str:
    from_lang = 'en'
    to_lang = 'zh'
    endpoint = 'http://api.fanyi.baidu.com'
    path = '/api/trans/vip/translate'
    url = endpoint + path

    def make_md5(s: str, encoding: str = 'utf-8') -> str:
        from hashlib import md5

        return md5(s.encode(encoding)).hexdigest()

    salt = random.randint(32768, 65536)
    sign = make_md5(appid + query + str(salt) + appkey)
    headers = {'Content-Type': 'application/x-www-form-urlencoded'}
    payload = {'appid': appid, 'q': query, 'from': from_lang, 'to': to_lang, 'salt': salt, 'sign': sign}
    response = requests.post(url, params=payload, headers=headers, timeout=120)
    result = response.json()
    try:
        translations = [item['dst'] for item in result['trans_result']]
        time.sleep(1 / apispeed)
    except KeyError as exc:
        raise RuntimeError("请检查api的准确性，并保证有足够的余额。") from exc
    return '\n '.join(translations)


def translate_df(df, appid: Optional[str], appkey: Optional[str], apispeed: float, ai_config: Optional[AIConfig] = None):
    if ai_config:
        print("正在通过AI接口翻译标题和摘要，请稍等...\n")
        for index, row in df.iterrows():
            text_t = row.get('Title', '')
            text_a = row.get('Abstract', '')
            try:
                if text_t:
                    df.loc[index, 'Title_translated'] = translate_with_ai(text_t, ai_config)
                    rate_limit(1 / apispeed if apispeed > 0 else 0)
                if text_a:
                    df.loc[index, 'Abstract_translated'] = translate_with_ai(text_a, ai_config)
                    rate_limit(1 / apispeed if apispeed > 0 else 0)
            except AIServiceError as exc:
                print(f"AI翻译失败: {exc}")
                break
        print("AI翻译结束！\n")
        return df

    if not appid or not appkey:
        raise ValueError("请提供api的appid和appkey，具体请前往百度翻译进行注册查看。")

    print("正在Q1期刊的翻译标题和摘要，请稍等。。。\n")
    if 'JCR Quartile' in df.columns:
        target_df = df[df['JCR Quartile'] == "Q1"]
    else:
        target_df = df
    for index, row in target_df.iterrows():
        try:
            text_t = row['Title']
            df.loc[index, 'Title_translated'] = translate_text(text_t, appid, appkey, apispeed)

            text_a = row['Abstract']
            df.loc[index, 'Abstract_translated'] = translate_text(text_a, appid, appkey, apispeed)
        except RuntimeError:
            break

    print("翻译结束！\n")
    return df


def summarize_df(df, ai_config: AIConfig, apispeed: float, max_words: int = 120):
    if not ai_config:
        raise ValueError("需要提供AI配置才能生成摘要总结。")

    print("正在使用AI总结摘要信息，请稍等...\n")
    for index, row in df.iterrows():
        abstract = row.get('Abstract', '')
        if not abstract:
            continue
        try:
            summary = summarize_with_ai(abstract, ai_config, max_words=max_words)
            df.loc[index, 'AI Summary'] = summary
            rate_limit(1 / apispeed if apispeed > 0 else 0)
        except AIServiceError as exc:
            print(f"AI总结失败: {exc}")
            break
    print("AI总结完成！\n")
    return df

