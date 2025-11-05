import csv
import os


def J_Med_download():
    path = "../data/J_Medline.csv"
    if os.path.exists(path):
        print("J_Medline文件已经准备好。")
        return

    txt_path = "../data/J_Medline.txt"
    if not os.path.exists(txt_path):
        os.system("wget https://ftp.ncbi.nih.gov/pubmed/J_Medline.txt -O ../data/J_Medline.txt")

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

