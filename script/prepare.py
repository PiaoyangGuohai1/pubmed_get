import csv

import requests

try:  # pragma: no cover - keep compatibility for PyInstaller bundle
    from .resource_utils import ensure_runtime_data_dir
except ImportError:  # pragma: no cover
    from resource_utils import ensure_runtime_data_dir


def J_Med_download():
    data_dir = ensure_runtime_data_dir()
    path = data_dir / "J_Medline.csv"
    if path.exists():
        print("J_Medline文件已经准备好。")
        return

    txt_path = data_dir / "J_Medline.txt"
    if not txt_path.exists():
        print("正在下载J_Medline.txt，请稍候……")
        response = requests.get(
            "https://ftp.ncbi.nih.gov/pubmed/J_Medline.txt", timeout=300
        )
        response.raise_for_status()
        txt_path.write_bytes(response.content)

    with open(txt_path, "r", encoding="utf-8") as file:
        lines = [line.strip() for line in file.readlines() if line.strip()]

    with open(path, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["JrId", "JournalTitle", "MedAbbr", "ISSN (Print)", "ISSN (Online)", "IsoAbbr", "NlmId"])

        record = {}
        for line in lines:
            if not line:
                continue
            key, _, value = line.partition(": ")
            record[key] = value
            if key == "NlmId":
                writer.writerow([
                    record.get("JrId", ""),
                    record.get("JournalTitle", ""),
                    record.get("MedAbbr", ""),
                    record.get("ISSN (Print)", ""),
                    record.get("ISSN (Online)", ""),
                    record.get("IsoAbbr", ""),
                    record.get("NlmId", ""),
                ])
                record = {}

    print("J_Medline文件已经准备好。")

