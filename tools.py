from database import get_connection
import re
def search_products(query):



    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    q = query.lower()

    

    # ---------- Brand ----------
    brands = [
        "nike",
        "adidas",
        "puma",
        "zara",
        "gucci"
    ]

    brand = None

    

    for b in brands:
        if b in q:
            brand = b.title()
            break

    # ---------- Product ----------

    products = [
        "shoes",
        "t-shirt",
        "jeans",
        "dress",
        "sweater"
    ]

    product = None

    for p in products:
        if p in q:
            product = p.title()
            break

    # ---------- Max Price ----------

    max_price = None

    m = re.search(r"under\s+(\d+)", q)

    if m:
        max_price = int(m.group(1))


    if brand is None and product is None and max_price is None:
       return None, "GENERAL_QUERY"


    # ---------- SQL ----------

    sql = """
    SELECT *
    FROM products
    WHERE 1=1
    """

    values = []

    if brand:

        sql += " AND brand=%s"

        values.append(brand)

    if product:

        sql += " AND product_name=%s"

        values.append(product)

    if max_price:

        sql += " AND selling_price<=%s"

        values.append(max_price)

    sql += " LIMIT 10"

    cursor.execute(sql, values)

    rows = cursor.fetchall()

    cursor.close()
    conn.close()

    

    if not rows:

        return None, "No products found."

    ans = ""

    for i, p in enumerate(rows, 1):

        ans += f"""
{i}.

Product ID : {p['product_id']}
Product    : {p['product_name']}
Brand      : {p['brand']}
Price      : ${p['selling_price']}
Rating     : {p['rating']}
Stock      : {p['stock']}

"""

    return rows, ans


def place_order(user_id, product_id, quantity):

    

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    print("Received User ID:", user_id)

    # ---------- Check User ----------
    cursor.execute(
        "SELECT * FROM users WHERE user_id=%s",
        (user_id,)
    )

    user = cursor.fetchone()
    print("User from DB:", user)

    if not user:
        cursor.close()
        conn.close()
        return "User not found."

    # ---------- Check Product ----------
    cursor.execute(
        """
        SELECT *
        FROM products
        WHERE product_id=%s
        """,
        (product_id,)
    )

    product = cursor.fetchone()

    if not product:
        cursor.close()
        conn.close()
        return "Product not found."

    # ---------- Check Stock ----------
    if product["stock"] < quantity:
        cursor.close()
        conn.close()
        return "Insufficient stock."

    total = float(product["selling_price"]) * quantity

    # ---------- Create Order ----------
    cursor.execute(
        """
        INSERT INTO orders
        (user_id,total_amount,order_status,payment_method)

        VALUES
        (%s,%s,'Placed','COD')
        """,
        (
            user_id,
            total
        )
    )

    order_id = cursor.lastrowid

    # ---------- Order Items ----------
    cursor.execute(
        """
        INSERT INTO order_items
        (order_id,product_id,quantity,price)

        VALUES
        (%s,%s,%s,%s)
        """,
        (
            order_id,
            product_id,
            quantity,
            product["selling_price"]
        )
    )

    # ---------- Update Stock ----------
    cursor.execute(
        """
        UPDATE products
        SET stock=stock-%s
        WHERE product_id=%s
        """,
        (
            quantity,
            product_id
        )
    )

    conn.commit()

    cursor.close()
    conn.close()

    return order_id

def track_order(order_id):

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT *
        FROM orders
        WHERE order_id=%s
    """, (order_id,))

    order = cursor.fetchone()

    cursor.close()
    conn.close()

    if not order:
        return "Order not found."

    return f"""
Order ID      : {order['order_id']}
Status        : {order['order_status']}
Total Amount  : ${order['total_amount']}
Payment Method: {order['payment_method']}
"""

def cancel_order(order_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE orders
        SET order_status='Cancelled'
        WHERE order_id=%s
        """,
        (order_id,)
    )

    conn.commit()

    cursor.close()
    conn.close()

    return f"Order #{order_id} cancelled successfully."

def get_product_details(product_id):

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT *
        FROM products
        WHERE product_id=%s
    """, (product_id,))

    product = cursor.fetchone()

    cursor.close()
    conn.close()

    if not product:
        return "Product not found."

    return f"""
Product ID      : {product['product_id']}
Product Name    : {product['product_name']}
Brand           : {product['brand']}
Description     : {product['description']}
Price           : ${product['selling_price']}
Original Price  : ${product['original_price']}
Discount        : {product['discount_percent']}%
Rating          : {product['rating']}
Stock           : {product['stock']}
Color           : {product['color']}
Size            : {product['size']}
Material        : {product['material']}
Gender          : {product['gender']}
Warranty        : {product['warranty']}
Return Policy   : {product['return_policy']}
Shipping Time   : {product['shipping_time']}
Availability    : {product['availability']}
"""

def place_order_tool(text):

    try:

        values = [x.strip() for x in text.split(",")]

        if len(values) != 3:
            return """
Please provide:

user_id,product_id,quantity

Example:

1,83,2
"""

        user_id = int(values[0])
        product_id = int(values[1])
        quantity = int(values[2])

        result = place_order(user_id, product_id, quantity)

        if isinstance(result, str):
            return result

        return f"✅ Order placed successfully.\nOrder ID : {result}"

    except Exception as e:
        return str(e)
