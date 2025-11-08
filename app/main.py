import pandas as pd
from pathlib import Path
import os
import json

# TODO: usar o Observer para verificar quando chegar um novo arquivo
# from watchdog.observers import Observer
# from watchdog.events import FileSystemEventHandler


src = Path("./data")
src.mkdir(exist_ok=True)

receivedFiles = Path(src / "received_files")
receivedFiles.mkdir(exist_ok=True)

jsonDataDir = Path(src / "json")
if not jsonDataDir.is_dir():
    os.system("cls")
    print('Não foi possível encontrar a pasta "json".')
    input("Verifique os arquivos e tente novamente.")
    quit()

jsonDataFile = Path(jsonDataDir / "data.json")


def read_excel_file(xlsxFilePath: Path, sheet_name: str) -> pd.DataFrame | None:
    try:
        df = pd.read_excel(xlsxFilePath, sheet_name=sheet_name)
        return df
    except FileNotFoundError as e:
        print(f"Erro: arquivo {e.filename} não encontrado.")
        input("Pressione Enter para encerrar...")
        return None
    except Exception as e:
        print(f"Erro inesperado: {type(e)}\n{e}")
        input("Pressione Enter para encerrar...")
        return None


def get_sheet_names(xlsxfilePath: Path) -> list | None:
    try:
        xlsx = pd.ExcelFile(xlsxfilePath)
        sheet_names = [name for name in xlsx.sheet_names if name in columns_info.keys()]
        return sheet_names
    except FileNotFoundError as e:
        os.system("cls")
        print(f"Erro: arquivo {xlsxfilePath} não encontrado!")
        return None


def formated_col(column_name: str) -> str:
    return column_name.upper().replace("Ã", "A").replace("Ç", "C")


def prepare_dataframe(dataframe: pd.DataFrame) -> pd.DataFrame:
    dataframe.columns = [formated_col(col) for col in dataframe.columns]
    dataframe = dataframe[columns_to_keep].copy()

    for col in dataframe.columns:
        dtype = columns_info[sheet_name][col]
        dataframe[col] = dataframe[col].astype(dtype)

    return dataframe


def readColumnsInfo() -> dict:
    try:
        with open(jsonDataFile, "r", encoding="utf-8") as dataFile:
            return json.load(dataFile)
    except Exception as e:
        print("Erro ao ler o arquivo json:\n\t", e)
        input()
        quit()


columns_info = readColumnsInfo()


for file in receivedFiles.glob("*.xlsx"):
    if file.name.startswith("~"):
        continue  # Ignorar cópia temporária de arquivo

    sheet_names = get_sheet_names(file)

    for sheet_name in sheet_names:
        try:
            columns_to_keep = columns_info[sheet_name].keys()
        except Exception as e:
            print(f"Aba não esperada: {sheet_name}")
            input()
            quit()

        df = read_excel_file(file, sheet_name)
        if df is None:
            os.system("cls")
            quit()

        df = prepare_dataframe(df)

        output_file = Path(jsonDataDir / f"{sheet_name}.json")
        if output_file.exists():
            df_temp = pd.read_json(output_file)
            df = pd.concat([df, df_temp], ignore_index=True)
            df.drop_duplicates(inplace=True)
            del df_temp

        df.to_json(output_file, force_ascii=False, orient='records', indent=4)
        del df
