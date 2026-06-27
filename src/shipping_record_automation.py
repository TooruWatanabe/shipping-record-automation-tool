from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from pathlib import Path
import pandas as pd
import time
import shutil
import re
import sys

URL = "http://********"
download_dir = Path.home() / "Downloads"

if getattr(sys, "frozen", False):
    base_dir = Path(sys.executable).parent
else:
    base_dir = Path(__file__).parent

save_dir = base_dir / "****_OUTPUT"
save_dir.mkdir(exist_ok=True)

output_csv = base_dir / "model_summary.csv"


country_master = {
    "***": "Oman", "***": "Israel", "***": "Jordan", "***": "Lebanon",
    "***": "UAE", "***": "Qatar", "***": "Morocco", "***": "Algeria", "***": "Tunisia",
    "***": "Egypt", "***": "Ethiopia", "***": "Djibouti", "***": "Kenya", "***": "South Africa", 
}



def safe_filename(text):
    text = text.replace(" ", "_")
    return re.sub(r'[\\/:*?"<>|.]', "", text)

def wait_new_xlsx(before_files, timeout=300):
    start = time.time()

    while time.time() - start < timeout:
        xlsx_files = set(download_dir.glob("*.xlsx"))
        new_files = list(xlsx_files - before_files)

        if new_files:
            latest = max(new_files, key=lambda p: p.stat().st_mtime)

            size1 = latest.stat().st_size
            time.sleep(2)
            size2 = latest.stat().st_size

            if size1 == size2 and size2 > 0:
                return latest

        time.sleep(1)

    raise TimeoutError("ダウンロード完了待ちでタイムアウトしました。")

def create_model_summary():
    all_data = []

    for file in sorted(save_dir.glob("*.xlsx")):
        if file.name.startswith("~$"):
            continue
        if file.stat().st_size == 0:
            continue

        print(f"集計読み込み中: {file.name}")

        parts = file.stem.split("_")

        year = parts[0]
        country_code = parts[1]
        customer_code = ""

        if parts[-1].startswith("CUST"):
            customer_code = parts[-1].replace("CUST", "")
            country_name = "_".join(parts[2:-1])
        else:
            country_name = "_".join(parts[2:])

        df = pd.read_excel(file, dtype=str)

        required_cols = ["車型名称", "車型コード", "EZSPECコード"]
        missing = [col for col in required_cols if col not in df.columns]

        if missing:
            print(f"スキップ: 必要列なし {missing} -> {file.name}")
            continue

        df["国名_検索条件"] = country_name
        df["国コード_検索条件"] = country_code
        df["出荷年_検索条件"] = year
        df["顧客コード_検索条件"] = customer_code if customer_code else "指定なし"
        df["Model"] = df["車型名称"].fillna("").astype(str).str[:5]

        all_data.append(df[[
            "国名_検索条件",
            "国コード_検索条件",
            "出荷年_検索条件",
            "顧客コード_検索条件",
            "Model",
            "車型コード",
            "****コード"
        ]])

    if not all_data:
        print("集計対象データがありません。")
        return

    merged = pd.concat(all_data, ignore_index=True)

    summary = (
        merged
        .groupby([
            "国名_検索条件",
            "国コード_検索条件",
            "出荷年_検索条件",
            "顧客コード_検索条件",
            "Model",
            "車型コード",
            "****コード"
        ])
        .size()
        .reset_index(name="台数")
        .sort_values([
            "国名_検索条件",
            "出荷年_検索条件",
            "顧客コード_検索条件",
            "Model",
            "車型コード",
            "*****コード"
        ])
    )

    summary.to_csv(output_csv, index=False, encoding="utf-8-sig")
    print(f"model_summary.csv 出力完了: {output_csv}")

print("=" * 50)
print("EZSPEC 出荷実績抽出・Model詳細集計ツール")
print("=" * 50)

start_year = int(input("開始年を入力してください: "))
end_year = int(input("終了年を入力してください: "))
country_code = input("仕向国コード3桁を入力してください: ").strip()
customer_code = input("顧客コードを入力してください（空欄なら指定なし）: ").strip()

country_name = country_master.get(country_code, f"Country{country_code}")
country_name_file = safe_filename(country_name)

print()
print(f"対象年度   : {start_year} ～ {end_year}")
print(f"国コード   : {country_code}")
print(f"国名       : {country_name}")
print(f"顧客コード : {customer_code if customer_code else '指定なし'}")
print(f"保存先     : {save_dir}")
print(f"集計CSV    : {output_csv}")
print()

confirm = input("続行しますか？ (Y/N): ")
if confirm.upper() != "Y":
    print("処理を中止しました。")
    input("Enterキーで終了します...")
    exit()

options = webdriver.EdgeOptions()
options.add_experimental_option("prefs", {
    "download.default_directory": str(download_dir),
    "download.prompt_for_download": False,
    "download.directory_upgrade": True,
})

driver = webdriver.Edge(options=options)

try:
    for year in range(start_year, end_year + 1):
        print(f"\n{year}_{country_code}_{country_name}: 開始")

        driver.get(URL)
        time.sleep(1)

        driver.find_element(By.ID, "txtSHIP_YR").send_keys(str(year))
        driver.find_element(By.ID, "txtSIMUKE").send_keys(country_code)

        if customer_code:
            driver.find_element(By.ID, "txtCUST_C").send_keys(customer_code)

        driver.find_element(By.ID, "btnExecute").click()

        try:
            WebDriverWait(driver, 3).until(
                EC.presence_of_element_located((By.ID, "lblRecordCount"))
            )

            count = driver.find_element(By.ID, "lblRecordCount").text.strip()
            print(f"{year}: {count}件")

        except Exception:
            err = ""

            try:
                err = driver.find_element(By.ID, "lblErrMessage").text.strip()
            except Exception:
                pass

            print(f"{year}: 該当データなし、または検索結果画面に進めませんでした。")
            if err:
                print(f"メッセージ: {err}")

            print("この年はスキップします。")
            continue

        if count == "0":
            print("0件のためスキップ")
            continue

        before_files = set(download_dir.glob("*.xlsx"))

        driver.find_element(By.ID, "btnCreateExcel").click()

        src = wait_new_xlsx(before_files)

        if customer_code:
            dst = save_dir / f"{year}_{country_code}_{country_name_file}_CUST{customer_code}.xlsx"
        else:
            dst = save_dir / f"{year}_{country_code}_{country_name_file}.xlsx"

        if dst.exists():
            dst.unlink()

        shutil.move(str(src), str(dst))
        print(f"保存完了: {dst.name}")

finally:
    driver.quit()

print()
print("年度別xlsxの抽出が完了しました。")
print("Model詳細集計を開始します。")

create_model_summary()

print()
print("すべての処理が完了しました。")
input("Enterキーで終了します...")