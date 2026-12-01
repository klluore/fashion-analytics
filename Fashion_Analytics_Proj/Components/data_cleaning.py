import pandas as pd

def add_categories(Retail_sales):

    # sorting clothing items into categories for better analysis
    categories = {
        'Tops': [
            'T-shirt', 'Blouse', 'Hoodie', 'Tank Top', 'Sweater',
            'Shirt', 'Polo Shirt', 'Cardigan'
        ],

        'Bottoms': [
            'Pants', 'Jeans', 'Shorts', 'Skirt', 'Leggings',
            'Joggers', 'Cargo Pants', 'Sweatpants'
        ],

        'Outerwear': [
            'Jacket', 'Coat', 'Trench Coat', 'Blazer',
            'Puffer Jacket', 'Denim Jacket'
        ],

        'Footwear': [
            'Boots', 'Sneakers', 'Sandals', 'Loafers',
            'Heels', 'Flats'
        ],

        'Accessories': [
            'Belt', 'Bag', 'Handbag', 'Backpack', 'Hat',
            'Scarf', 'Sunglasses', 'Watch', 'Jewelry'
        ],

        'One-piece Clothing': [
            'Dress', 'Romper', 'Jumpsuit'
        ],

        'Sleepwear': [
            'Pajamas', 'Onesie'
        ]
    }

    # Add the new Category column
    Retail_sales['Category'] = Retail_sales['Item Purchased'].map(
        {item: category for category, items in categories.items() for item in items}
    )

    return Retail_sales

print(sorted(Retail_sales['Item Purchased'].dropna().unique()))