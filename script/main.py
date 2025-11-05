# Author: Long Xinyang
# Date: 2023-07-10

# 安装所需要的包 pip install -r requirement.txt
import argparse
import random
import re
from pathlib import Path
from typing import Optional

import pandas as pd

try:  # pragma: no cover - used to support both frozen and source execution
    from .ai_services import AIConfig
    from .pdf_download import pmc_get
    from .prepare import J_Med_download
    from .pubmed_get import extract_articles, merge_dataframes
    from .resource_utils import (
        ensure_runtime_data_dir,
        get_output_root,
        resolve_output_directory,
    )
    from .translator import summarize_df, translate_df
except ImportError:  # pragma: no cover
    from ai_services import AIConfig
    from pdf_download import pmc_get
    from prepare import J_Med_download
    from pubmed_get import extract_articles, merge_dataframes
    from resource_utils import (
        ensure_runtime_data_dir,
        get_output_root,
        resolve_output_directory,
    )
    from translator import summarize_df, translate_df


def build_ai_config(
    ai_api_key: Optional[str],
    ai_model: Optional[str],
    ai_base_url: Optional[str],
    ai_temperature: float,
) -> Optional[AIConfig]:
    if not ai_api_key or not ai_model:
        return None
    base_url = ai_base_url or "https://api.openai.com/v1"
    return AIConfig(api_key=ai_api_key, model=ai_model, base_url=base_url, temperature=ai_temperature)


def main(
    url,
    translate,
    appid,
    appkey,
    apispeed,
    download,
    output,
    ai_api_key,
    ai_model,
    ai_base_url,
    ai_temperature,
    summarize,
    summary_max_words,
):
    ensure_runtime_data_dir()
    ai_config = build_ai_config(ai_api_key, ai_model, ai_base_url, ai_temperature)
    if url:
        if "format=abstract" not in url:
            print("URL format is incorrect. Please switch to abstract URL format.")
            return
        if not output:
            rd=random.randint(1000,9999)
            output=f'project_{rd}'
        out_dir_path = resolve_output_directory(output)
        out_dir = str(out_dir_path)
        print(f"结果将存放在文件夹{out_dir}")

        # 检查下载J_Medline文件
        J_Med_download()

        keywords = re.search(r"term=(.*)", url).group(1)
        keywords = re.sub(r"\d+", "", keywords)
        keywords = re.sub(r"[^\w\s]", "", keywords).replace(" ", "_")

        xlsx_name = f"PubMed_{keywords}.xlsx"
        xlsx_path = out_dir_path / xlsx_name

        # 提取文献信息
        df = extract_articles(url)

        # 期刊信息匹配
        df = merge_dataframes(df)

        if 'Needs Manual Download' in df.columns:
            df['Manual Download Index'] = df['Record Number'].where(df['Needs Manual Download'], '')

        # 翻译
        if translate:
            df = translate_df(df, appid, appkey, apispeed, ai_config=ai_config)

        if summarize:
            if not ai_config:
                raise ValueError("需要提供AI API密钥和模型才能生成AI总结。")
            df = summarize_df(df, ai_config, apispeed, max_words=summary_max_words)

        # 输出合并后的DataFrame
        df.to_excel(xlsx_path, index=False)


    # 从PMC下载文件
    if download:
        download_path = Path(download)
        if not download_path.exists() and not download_path.is_absolute():
            potential = get_output_root() / download_path
            if potential.exists():
                download_path = potential
        download_path = download_path.resolve()
        out_dir_path = download_path.parent
        df = pd.read_excel(download_path)

        print("从PMC数据库下载文献。。。。")
        pmc_get(df, str(out_dir_path))

        # 有点问题，后面补
        #print("剩余文献需要从scihub中下载，由于下载速度过慢，此处不进行")
        #print("此处只提取下载链接，到df的PMC列中")
        #scihub_get(df, download)
        
    
    
    print("程序结束!")
    
    

    
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Process some integers.')
    parser.add_argument('-u', '--url', type=str, help='The web URL to be processed.')
    parser.add_argument('-t', '--translate', action='store_true', help='Whether to translate the text.')
    parser.add_argument('--appid', type=str, help='The appid for translation.')
    parser.add_argument('--appkey', type=str, help='The appkey for translation.')
    parser.add_argument('--apispeed', type=float, default=1, help='api call frequency, the default value is 1 (once call per second). If you are a senior user, set it to 10.')
    parser.add_argument('-o','--output', type=str, help='which floder you want to save the result.')
    parser.add_argument('-d' ,'--download', type=str, help='which file you want to download.')
    parser.add_argument('--ai-api-key', type=str, help='API key for AI translation/summarization services.')
    parser.add_argument('--ai-base-url', type=str, help='Custom base URL for AI services (compatible with OpenAI API).')
    parser.add_argument('--ai-model', type=str, help='Model name for AI services (e.g., gpt-4o-mini).')
    parser.add_argument('--ai-temperature', type=float, default=0.2, help='Temperature for AI responses.')
    parser.add_argument('--summarize', action='store_true', help='Use AI to summarize abstracts into concise Chinese overviews.')
    parser.add_argument('--summary-max-words', type=int, default=120, help='Maximum words for AI generated summaries.')

    args = parser.parse_args()
    main(
        args.url,
        args.translate,
        args.appid,
        args.appkey,
        args.apispeed,
        args.download,
        args.output,
        args.ai_api_key,
        args.ai_model,
        args.ai_base_url,
        args.ai_temperature,
        args.summarize,
        args.summary_max_words,
    )
