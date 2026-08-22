"""
Tool schemas exposed to the LLM (OpenAI-compatible "function calling" format,
which OpenRouter passes through to most underlying models).

These are declarations only — actual execution happens in tool_executor.py,
which is the only code allowed to touch the database on the AI's behalf.
"""

TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "search_products",
            "description": (
                "Search the store's real product catalog. Use this whenever "
                "the customer asks about products, categories, colors, "
                "sizes, prices, or availability. Never guess — always call "
                "this first."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Free-text search, e.g. product name or brand"},
                    "category": {"type": "string", "description": "Category name, e.g. 'T-Shirts'"},
                    "subcategory": {"type": "string", "description": "Subcategory name, e.g. 'Oversized'"},
                    "brand": {"type": "string"},
                    "color": {"type": "string"},
                    "size": {"type": "string"},
                    "min_price": {"type": "number"},
                    "max_price": {"type": "number"},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_product",
            "description": "Get full details (all variants, sizes, colors, stock) for one specific product by id.",
            "parameters": {
                "type": "object",
                "properties": {"product_id": {"type": "integer"}},
                "required": ["product_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_categories",
            "description": "List all categories and subcategories the store carries.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_inventory",
            "description": "Check the real stock quantity for a specific product variant, by variant_id or sku.",
            "parameters": {
                "type": "object",
                "properties": {
                    "variant_id": {"type": "integer"},
                    "sku": {"type": "string"},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "recommend_products",
            "description": "Get ranked product recommendations based on category/subcategory/budget.",
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {"type": "string"},
                    "subcategory": {"type": "string"},
                    "max_price": {"type": "number"},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_order",
            "description": (
                "Calculate the real price/total for a set of variant+quantity "
                "line items, using current database prices and stock. Call "
                "this before asking the customer to confirm an order."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "items": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "variant_id": {"type": "integer"},
                                "quantity": {"type": "integer"},
                            },
                            "required": ["variant_id", "quantity"],
                        },
                    }
                },
                "required": ["items"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "create_order",
            "description": (
                "Create a real order in the database. ONLY call this after "
                "the customer has explicitly confirmed (e.g. said 'yes', "
                "'confirm', 'go ahead') to the exact items and total you "
                "already showed them via calculate_order. This will validate "
                "stock, recompute the total server-side, and decrease "
                "inventory."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "items": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "variant_id": {"type": "integer"},
                                "quantity": {"type": "integer"},
                            },
                            "required": ["variant_id", "quantity"],
                        },
                    },
                    "delivery_address": {"type": "string"},
                    "notes": {"type": "string"},
                },
                "required": ["items"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_order_status",
            "description": "Look up the status of an existing order by order_id.",
            "parameters": {
                "type": "object",
                "properties": {"order_id": {"type": "integer"}},
                "required": ["order_id"],
            },
        },
    },
]
