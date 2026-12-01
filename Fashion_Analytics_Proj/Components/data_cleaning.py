import pandas as pd


# Define a main function that loads the CSV and runs both cleaning steps in order
def load_and_clean_data(filepath: str = "Fashion_Retail_Sales.csv") -> pd.DataFrame:
    df = pd.read_csv(filepath)
    # Add the new 'Category' column 
    df = add_categories(df)
    # Fix the date format and add 'Year_Month', 'Month_Num', and 'Season' columns
    df = clean_dates(df)
    return df


# Define a function to group all 50 individual clothing items into 7 broad categories
def add_categories(Retail_sales: pd.DataFrame) -> pd.DataFrame:
    # Create a dictionary where each key is a broad Category and each value is a list of matching items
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

    # flip dictionary so every item points directly to its category 
    item_to_category = {
        item: category
        for category, items in categories.items()
        for item in items
    }

    # find the 'Item Purchased' in flipped dictionary and save the result in a new 'Category' column
    Retail_sales["Category"] = Retail_sales["Item Purchased"].map(item_to_category)
    return Retail_sales


# Define a function to standardize purchase dates and extract month and season info
def clean_dates(Retail_sales: pd.DataFrame) -> pd.DataFrame:
    # Convert dates to strings and convert
    raw_dates = Retail_sales["Date Purchase"].astype(str).str.strip().str.replace("/", "-", regex=False)
    # Convert the text dates into real datetime objects using Day-Month-Year format (invalid dates become NaT)
    Retail_sales["Date Purchase"] = pd.to_datetime(raw_dates, format="%d-%m-%Y", errors="coerce")

    # Extract the Year and Month (like '2023-05') as text so we can group purchases by month on a line chart
    Retail_sales["Year_Month"] = Retail_sales["Date Purchase"].dt.to_period("M").astype(str)
    # Extract just the month number (1 = Jan, 12 = Dec) so we can assign seasons
    Retail_sales["Month_Num"] = Retail_sales["Date Purchase"].dt.month

    # Create a lookup dictionary mapping each month number (1-12) to its meteorological season
    season_map = {
        12: "Winter", 1: "Winter", 2: "Winter",
        3: "Spring", 4: "Spring", 5: "Spring",
        6: "Summer", 7: "Summer", 8: "Summer",
        9: "Fall", 10: "Fall", 11: "Fall"
    }
    # Map the month numbers to season names and store them in a new 'Season' column
    Retail_sales["Season"] = Retail_sales["Month_Num"].map(season_map)
    # Return the DataFrame with the cleaned dates and new time columns
    return Retail_sales