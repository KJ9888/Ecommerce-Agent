import pandas as pd
from database import get_connection

# Read CSV
df = pd.read_csv("products.csv")

# Remove empty unnamed columns
df = df.loc[:, ~df.columns.str.contains("^Unnamed")]

# Connect MySQL
conn = get_connection()
cursor = conn.cursor()

query = """
INSERT INTO products (

    product_id,
    sku,
    product_name,
    brand,
    description,
    selling_price,
    original_price,
    discount_percent,
    currency,
    availability,
    stock,
    rating,
    reviews,
    color,
    size,
    material,
    gender,
    weight,
    tags,
    warranty,
    return_policy,
    shipping_time,
    cod

)

VALUES (

    %s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s

)
"""

for _, row in df.iterrows():

    cursor.execute(
        query,
        (
            row["Product_ID"],
            row["SKU"],
            row["Product_Name"],
            row["Brand"],
            row["Description"],
            row["Selling_Price"],
            row["Original_Price"],
            row["Discount_%"],
            row["Currency"],
            row["Availability"],
            row["Stock"],
            row["Rating"],
            row["Review_Count"],
            row["Color"],
            row["Size"],
            row["Material"],
            row["Gender"],
            row["Weight_Kg"],
            row["Tags"],
            row["Warranty"],
            row["Return_Days"],
            row["Shipping_Time"],
            row["COD"]
        )
    )

conn.commit()

print(f"✅ {cursor.rowcount} Products Imported Successfully!")

cursor.close()
conn.close()