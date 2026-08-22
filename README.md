# AI Store Manager — Clothing Store Prototype

An AI-powered store management and sales platform. The store owner manages a
clothing catalog (categories → subcategories → products → variants),
customers, and orders, while an AI sales agent — running on **OpenRouter**,
called only from the backend — chats with customers, searches the real
catalog through backend tools, and can place real orders.

## Stack

- **Backend:** Python, Flask, Flask-SQLAlchemy, Flask-CORS, python-dotenv, SQLite
- **Frontend:** React, Vite, Tailwind CSS v4, React Router, Axios
- **AI:** OpenRouter (provider/model fully configurable via env vars, never hardcoded, key never sent to the frontend)

## Project status

All phases complete and verified:

- [x] **Phase 1** — Project setup (Flask factory, SQLAlchemy/CORS, env config, Vite + React + Tailwind v4, dev proxy)
- [x] **Phase 2** — All 12 database models (Store, User, Category, Subcategory, Product, ProductVariant, Customer, Order, OrderItem, Sale, Conversation, Message), with order-item snapshots for historical accuracy
- [x] **Phase 3** — Full REST API (auth, stores, categories, products/variants, customers, orders, sales, dashboard/analytics)
- [x] **Phase 4** — Full React dashboard (Dashboard, Products, Categories, Orders, Customers, Sales, Analytics, Agent, Settings)
- [x] **Phase 5** — `AIService`/`OpenRouterService` abstraction, provider/model fully driven by env vars, key never reaches the frontend
- [x] **Phase 6** — All 8 AI tools (`search_products`, `get_product`, `get_categories`, `check_inventory`, `recommend_products`, `calculate_order`, `create_order`, `get_order_status`), executed only against the real database
- [x] **Phase 7** — Full agent loop wired to `POST /api/agent/chat`, with conversation persistence and a debug tool-trace toggle in the chat UI
- [x] **Phase 8** — Order workflow: AI/owner-created orders → status transitions → sale recorded only on `delivered`
- [x] **Phase 9** — Error handling, loading/empty states, toasts, confirmation dialogs throughout

### Verification performed

- `pytest` — **25/25 tests passing** (product/variant creation, search, inventory checks, order calculation, order creation, insufficient-stock handling, inventory reduction, sale-on-delivered-only logic, AI tool executor determinism)
- Full agent tool-calling loop simulated end-to-end with a mocked LLM: multi-turn conversation → `search_products` → `create_order` → real inventory decrement → real `Order` row with `created_by_ai=True` — all confirmed against the database
- Both servers booted together; all core endpoints (`/dashboard`, `/dashboard/analytics`, `/products`, `/categories`, `/customers`, `/orders`, `/sales`, `/stores`) verified returning `200` through the Vite dev proxy exactly as the frontend calls them
- Production frontend build (`npm run build`) succeeds cleanly
- Confirmed the AI chat endpoint fails gracefully with a clean JSON `400` (not a stack trace) when `OPENROUTER_API_KEY` is unset

### Try it yourself

Once both servers are running (see below) and you've added a real `OPENROUTER_API_KEY` + `AI_MODEL` to `backend/.env`, log in with the seeded demo account and open **AI Agent** in the sidebar:

- Login: `owner@urbanstyledz.com` / `password123`
- Ask: *"What oversized T-shirts do you have?"* → agent calls `search_products`
- Ask: *"Do you have the black Nike one in L?"* → agent calls `search_products`/`check_inventory`
- Say: *"I'll take two"* → agent calls `calculate_order` and asks you to confirm
- Say: *"Yes"* → agent calls `create_order`, a real order appears in **Orders**, and stock decrements in **Products**
- Move the order through **Orders** → mark **Delivered** → it appears in **Sales** and **Analytics**

Toggle **Debug** in the Agent page to see exactly which tools the AI called for each reply.

## Running locally

### Backend

```bash
cd backend
python3 -m venv venv
. venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill in OPENROUTER_API_KEY / AI_MODEL when ready
python run.py           # http://localhost:5000
```

### Frontend

```bash
cd frontend
npm install
npm run dev              # http://localhost:5173
```

The Vite dev server proxies `/api/*` to `http://localhost:5000`, so the
frontend never needs to know the backend's real address, and the
OpenRouter API key never leaves the backend.

### Environment variables (backend/.env)

```env
FLASK_ENV=development
SECRET_KEY=change-me
JWT_SECRET_KEY=change-me-too

DATABASE_URL=sqlite:///sales_agent.db
FRONTEND_ORIGIN=http://localhost:5173

AI_PROVIDER=openrouter
OPENROUTER_API_KEY=
AI_MODEL=
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
```

`AI_PROVIDER` and `AI_MODEL` are read from the environment; nothing about
the model is hardcoded in application code, so the provider/model can be
swapped later without touching the agent logic.
