import os
import re
from dotenv import load_dotenv

from langchain_groq import ChatGroq

from tools import (
    search_products,
    place_order,
    track_order,
    cancel_order,
    get_product_details
)

load_dotenv()


class EcommerceAgent:

    def __init__(self):

        self.llm = ChatGroq(
            groq_api_key=os.getenv("GROQ_API_KEY"),
            model_name="llama-3.3-70b-versatile",
            temperature=0
        )

    def answer(self, query, session):

      q = query.lower().strip()

    # ---------------- Session Memory ----------------

      if "cart" not in session:
        session["cart"] = {
            "product_id": None,
            "quantity": None,
            "user_id": None
        }

      cart = session["cart"]

    # ---------------- Greetings ----------------

      greetings = [
        "hi",
        "hello",
        "hey",
        "good morning",
        "good evening",
        "help",
        "what can you do"
    ]

      if q in greetings:

        return """
👋 Welcome!

I can help you with:

• Search Products
• Product Details
• Place Orders
• Track Orders
• Cancel Orders

Examples:

- Show Nike shoes
- Dresses under 50
- Product details of product 93
- Buy product 93
"""

    # ---------------- Waiting for Quantity ----------------

      if cart["product_id"] is not None and cart["quantity"] is None:

        nums = re.findall(r"\d+", q)

        if nums:

            cart["quantity"] = int(nums[0])
            session.modified = True

            return "Great! 😊 Now please enter your User ID."

    # ---------------- Waiting for User ID ----------------

      if (
        cart["product_id"] is not None
        and cart["quantity"] is not None
        and cart["user_id"] is None
    ):

        nums = re.findall(r"\d+", q)

        if nums:

            cart["user_id"] = int(nums[0])

            result = place_order(
                cart["user_id"],
                cart["product_id"],
                cart["quantity"]
            )

            session.pop("cart")

            if isinstance(result, str):
                return result

            return f"""
✅ Order placed successfully!

Order ID : {result}
"""

    # ---------------- Buy Intent ----------------

      if any(word in q for word in ["buy", "purchase"]):

        nums = re.findall(r"\d+", q)

        if not nums:
          return "Please tell me the Product ID."

        product_id = int(nums[0])

        cart["product_id"] = product_id
        cart["quantity"] = None
        cart["user_id"] = None

        session.modified = True

        return f"""
Product ID {product_id} selected.

How many pieces would you like to buy?
"""

    # ---------------- Product Details ----------------

      if any(x in q for x in ["detail", "details", "description", "about"]):

        nums = re.findall(r"\d+", q)

        if not nums:
            return "Please provide the Product ID."

        return get_product_details(int(nums[0]))

    # ---------------- Track Order ----------------

      # ---------------- Waiting for Track Order ID ----------------

      if session.get("waiting_for_track"):

        nums = re.findall(r"\d+", q)

        if nums:

          session.pop("waiting_for_track", None)

          return track_order(int(nums[0]))

# ---------------- Track Order ----------------

      if "track" in q:

        nums = re.findall(r"\d+", q)

        if nums:
          return track_order(int(nums[0]))

        session["waiting_for_track"] = True

        return "Please enter your Order ID."

      # ---------------- Waiting for Cancel Order ID ----------------

      if session.get("waiting_for_cancel"):

         nums = re.findall(r"\d+", q)

         if nums:

          session.pop("waiting_for_cancel", None)

          return cancel_order(int(nums[0]))

    # ---------------- Cancel Order ----------------

      # ---------------- Cancel Order ----------------

      if "cancel" in q:

        nums = re.findall(r"\d+", q)

        if nums:
          return cancel_order(int(nums[0]))

        session["waiting_for_cancel"] = True

        return "Please provide the Order ID."

    # ---------------- Product Search ----------------

      rows, products = search_products(query)

      if rows:
       session["last_products"] = rows

      if products == "GENERAL_QUERY":

        prompt = f"""
User asked:

{query}

Reply as a helpful shopping assistant.
Keep the reply short.
"""

        return self.llm.invoke(prompt).content

      if products == "No products found.":
        return products

      prompt = f"""
You are an AI Shopping Assistant.

Products:

{products}

Recommend the products naturally.

Do NOT place orders.

Keep your answer short.
"""

      return self.llm.invoke(prompt).content