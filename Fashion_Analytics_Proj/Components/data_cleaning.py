import pandas as pd


def load_and_clean_data(filepath: str = "Fashion_Retail_Sales.csv") -> pd.DataFrame:
    df = pd.read_csv(filepath)
    df = add_categories(df)
    df = clean_dates(df)
    return df


def add_categories(Retail_sales: pd.DataFrame) -> pd.DataFrame:
    # Complete classification covering all 50 unique items in Fashion_Retail_Sales.csv
    categories = {
        "Tops": [
            "T-shirt", "Blouse", "Hoodie", "Tank Top", "Sweater",
            "Polo Shirt", "Cardigan", "Camisole", "Flannel Shirt",
            "Tunic", "Vest"
        ],
        "Bottoms": [
            "Pants", "Jeans", "Shorts", "Skirt", "Leggings", "Trousers"
        ],
        "Outerwear": [
            "Jacket", "Coat", "Trench Coat", "Blazer", "Raincoat",
            "Poncho", "Kimono"
        ],
        "Footwear": [
            "Boots", "Sneakers", "Sandals", "Loafers", "Flip-Flops",
            "Slippers", "Socks"
        ],
        "Accessories": [
            "Belt", "Handbag", "Backpack", "Hat", "Sun Hat", "Scarf",
            "Sunglasses", "Gloves", "Tie", "Bowtie", "Umbrella", "Wallet"
        ],
        "One-piece Clothing": [
            "Dress", "Romper", "Jumpsuit", "Overalls", "Swimsuit"
        ],
        "Sleepwear": [
            "Pajamas", "Onesie"
        ]
    }

    item_to_category = {
        item: category
        for category, items in categories.items()
        for item in items
    }

    Retail_sales["Category"] = Retail_sales["Item Purchased"].map(item_to_category)
    return Retail_sales


def clean_dates(Retail_sales: pd.DataFrame) -> pd.DataFrame:
    # Normalize slashes to hyphens first so DD-MM-YYYY and DD/MM/YYYY both parse cleanly
    raw_dates = Retail_sales["Date Purchase"].astype(str).str.strip().str.replace("/", "-", regex=False)
    Retail_sales["Date Purchase"] = pd.to_datetime(raw_dates, format="%d-%m-%Y", errors="coerce")

    # Add helper columns for monthly and seasonal analysis
    Retail_sales["Year_Month"] = Retail_sales["Date Purchase"].dt.to_period("M").astype(str)
    Retail_sales["Month_Num"] = Retail_sales["Date Purchase"].dt.month

    season_map = {
        12: "Winter", 1: "Winter", 2: "Winter",
        3: "Spring", 4: "Spring", 5: "Spring",
        6: "Summer", 7: "Summer", 8: "Summer",
        9: "Fall", 10: "Fall", 11: "Fall"
    }
    Retail_sales["Season"] = Retail_sales["Month_Num"].map(season_map)
    return Retail_sales