from pathlib import Path
from logging import Logger
import pandas as pd
import tabula

logger = Logger("mylogger")

def convert_data_pdf(filename):
    dfs = tabula.read_pdf(f"data/raw/{filename}.pdf", pages="all")
    df = pd.concat(dfs)
    df.to_parquet(f"data/converted/{filename}.pq")

def convert_data_csv(filename):
    dfs = pd.read_csv(f"data/raw/{filename}.csv")
    df = pd.concat(dfs)
    df.to_parquet(f"data/converted/{filename}.pq")

def clean_data(filename):
    df = pd.read_parquet(f"data/converted/{filename}.pq")
    df.rename(
        columns={
            "Dato": "date",
            "Posteringstekst": "text",
            "Overførsel": "source",
            "Beløb": "amount",
            "Saldo": "balance",
            "Valuta": "currency",
        },
        inplace=True,
    )
    df["date"] = pd.to_datetime(df["date"], format=r"%d/%m/%Y")

    df["amount"] = pd.to_numeric(
        df["amount"].str.replace(".", "").str.replace(",", ".")
    )
    df["balance"] = pd.to_numeric(
        df["balance"].str.replace(".", "").str.replace(",", ".")
    )
    df.reset_index(inplace=True, drop=True)
    df.to_parquet(f"data/clean/{filename}.pq")


def attach_categories(df_in, meta_rules):
    df = df_in.copy()
    # each new column, or one common dictionary column ?
    df["formål"] = None
    df["kategori"] = None
    df["location"] = None
    df["store"] = None
    df["payment_method"] = None
    if meta_rules is None:
        meta_rules = [
            #Locations:
            {
                "column_transformer": str.lower,
                "match_text": "valby",  
                "tags": [
                    ("location", "valby")
                ]
            },
            {
                "column_transformer": str.lower,
                "match_text": "kobenha",
                "tags": [
                    ("location", "copenhagen")
                ]
            },
            {
                "column_transformer": str.lower,
                "match_text": "koebenhavn",
                "tags": [
                    ("location", "copenhagen")
                ]
            },
            {
                "column_transformer": str.lower,
                "match_text": "copenhagen",
                "tags": [
                    ("location", "copenhagen")
                ]
            },
            {
                "column_transformer": str.lower,
                "match_text": "odense",
                "tags": [
                    ("location", "odense")
                ]
            },
            # Food & groceries:
            {
                "match_text": "REMA 1000",
                "tags": [
                    ("category", "groceries"),
                    ("store", "rema 1000")
                ]
            },
            {
                "match_text": "Netto",
                "tags": [
                    ("category", "groceries"),
                    ("store", "netto")
                ]
            },
            {
                "match_text": "Thai Supermarket",
                "tags": [
                    ("category", "groceries"),
                    ("store", "thai supermarket")
                ]
            },
            {
                "match_text": "Vaca",
                "tags": [
                    ("category", "fastfood"),
                    ("store", "vaca")
                ]
            },
            {
                "match_text": "PICO",
                "tags": [
                    ("category", "fastfood"),
                    ("store", "pico")
                ]
            },
            {
                "match_text": "Wolt",
                "tags": [
                    ("category", "fastfood"),
                    ("store", "wolt")
                ]
            },
            {
                "match_text": "Wild Kiwi Pies",
                "tags": [
                    ("category", "fastfood"),
                    ("store", "wild kiwi pies")
                ]
            },
            {
                "match_text": "Max Burgers",
                "tags": [
                    ("category", "fastfood"),
                    ("store", "max burgers")
                ]
            },
            {
                "match_text": "Namnam, Valby",
                "tags": [
                    ("category", "fastfood"),
                    ("store", "namnam")
                ]
            },
            {
                "match_text": "Visa/Dankort IZ *NAM NAM",
                "tags": [
                    ("category", "fastfood"),
                    ("store", "namnam")
                ]
            },
            {
                "match_text": "Visa/Dankort ZTL*nam nam",
                "tags": [
                    ("category", "fastfood"),
                    ("store", "namnam")
                ]
            },
            {
                "match_text": "iZ *nam nam",
                "tags": [
                    ("category", "fastfood"),
                    ("store", "namnam")
                ]
            },
            
            # Travel
            {
                "match_text": "DSB",
                "tags": [
                    ("category", "travel"),
                    ("store", "DSB")
                ]
            },
            {
                "match_text": "SAXO.COM",
                "tags": [
                    ("category", "books"),
                    ("store", "saxo")
                ]
            },
            # Health
            {
                "match_text": "Firma Lars Vinderød",
                "tags": [
                    ("category", "health"),
                    ("store", "lars vinderød")
                ]
            },
            {
                "match_text": "GODT SMIL TANDLÆGE",
                "tags": [
                    ("category", "health"),
                    ("store", "godt smil")
                ]
            },
            {
                "match_text": "APOTEK",
                "tags": [
                    ("category", "health"),
                    ("store", "apotek")
                ]
            },
            {
                "match_text": "apotek Spinderiet",
                "tags": [
                    ("category", "health"),
                    ("store", "apotek")
                ]
            },
            # Events
            {
                "match_text": "Comedy Zoo",
                "tags": [
                    ("category", "entertainment"),
                    ("store", "comedy zoo")
                ]
            },
            {
                "match_text": "Noho - Work/Stay/P",
                "tags": [
                    ("category", "entertainment"),
                    ("store", "noho")
                ]
            },
            {
                "match_text": "Cafe",
                "tags": [
                    ("category", "entertainment"),
                ]
            },
            {
                "match_text": "Stâuan",
                "tags": [
                    ("category", "entertainment"),
                    ("store", "stauan")
                ]
            },
            {
                "match_text": "Tryk Bar",
                "tags": [
                    ("category", "entertainment"),
                    ("store", "tryk bar")
                ]
            },
            {
                "match_text": "ZETTLE_*ABEN SHG BAR",
                "tags": [
                    ("category", "entertainment"),
                    ("store", "åben")
                ]
            },
            {
                "match_text": "ZETTLE_*GAO DUMPLING B",
                "tags": [
                    ("category", "entertainment"),
                    ("store", "gao dumpling bar")
                ]
            },
            
            # Digital purchase
            {
                "match_text": "STEAM PURCHASE",
                "tags": [
                    ("category", "entertainment"),
                    ("store", "steam")
                ]
            },
            # Recurring
            {
                "match_text": "Lønoverførsel",
                "tags": [
                    ("category", "salary"),
                    ("payment_method", "bank_transaction")
                ]
            },
            {
                "match_text": "leje",
                "tags": [
                    ("category", "rent"),
                ]
            },
            {
                "match_text": "GIVEWELL DONATION",
                "tags": [
                    ("category", "donation"),
                    ("store", "givewell")
                ]
            },
            {
                "match_text": "Wikimedia",
                "tags": [
                    ("category", "donation"),
                    ("store", "wikimedia")
                ]
            },
            {
                "match_text": "greentel",
                "tags": [
                    ("category", "phone_plan"),
                    ("store", "greentel")
                ]
            },
            {
                "match_text": "NETFLIX",
                "tags": [
                    ("category", "entertainment"),
                    ("store", "netflix")
                ]
            },
            {
                "match_text": "Spotify",
                "tags": [
                    ("category", "entertainment"),
                    ("store", "spotify")
                ]
            },
            {
                "match_text": "*Google Play Ap",
                "tags": [
                    ("category", "entertainment"),
                    ("store", "google")
                ]
            }
            ,
            {
                "match_text": "TV2 DK * ID ",
                "tags": [
                    ("category", "entertainment"),
                    ("store", "tv2")
                ]
            }
        ]


    
    rules = expand_meta_rules(meta_rules=meta_rules)
    rules.append(
        {
            "match_text": "Dankort",
            "column": "payment_method",
            "value": "dankort"
        }
    )
    rules.append(
        {
            "match_text": "MobilePay",
            "column": "payment_method",
            "value": "mobilepay"
        }
    )
    for index, row in df.iterrows():
        for rule in rules:
            apply_rule(rule, df, index, row)

    return df

def apply_rule(rule, df, index, row):
    if "column_transformer" in rule:
        if rule["match_text"] in rule["column_transformer"](row["text"]):
            df.loc[index, rule["column"]] = rule["value"]
    else:
        if rule["match_text"] in row["text"]:
            df.loc[index, rule["column"]] = rule["value"]

def expand_meta_rules(meta_rules):
    rules = []
    for m_rule in meta_rules:
        if "column_transformer" in m_rule:
            for tag in m_rule["tags"]:
                rules.append(
                    {
                        "column_transformer": m_rule["column_transformer"],
                        "match_text": m_rule["match_text"],
                        "column": tag[0],
                        "value": tag[1]
                    }
                )
        else:
            for tag in m_rule["tags"]:
                rules.append(
                    {
                        "match_text": m_rule["match_text"],
                        "column": tag[0],
                        "value": tag[1]
                    }
                )
    return rules

def update_df(df,index, column, value):
    df.loc[index, column] = value

def add_tag(row, tag_name, tag_value):
    if row["tags"] is None:
        row["tags"] = {tag_name: tag_value}
    else:
        row["tags"][tag_name] = tag_value

def process_data(filename, filetype):
    if filetype == "pdf":
        convert_data_pdf(filename)
    elif filetype == "csv":
        convert_data_csv(filename)
    else:
        logger.exception(f"Cannot recognize filetype {filetype}")
        return None
    
    clean_data(filename)


def read_clean(filename):
    full_path = f"data/clean/{filename}.pq"
    file = Path(filename)
    if not file.is_file():
        process_data(filename)
    df = pd.read_parquet(full_path)
    return df
