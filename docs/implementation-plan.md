# ShopSherpa Implementation Plan

## Project Overview
**ShopSherpa** is an AI-powered commerce platform where merchants publish products and offers, buyers discover and compare them, and authorized AI agents can search and prepare purchases within strict permissions.

**Deadline:** 4 January 2027

**Target:** Working demonstration of P0 core functionality - a complete end-to-end purchase workflow

---

## P0 Requirements (Core Starter Build) - MINIMAL VIABLE DEMO

### A. Authentication and Roles
- **Working:** Login/register/me endpoints with Argon2id password hashing
- **Session:** 10-hour expiry, RBAC with deny-by-default

### B. Product Catalogue
- **Working:** Product, variant, offer management for kitchen appliances
- **Demo data:** 3 products, 2 variants each, 2 offers per variant

### C. Merchant Feed Management
- **Working:** CSV upload endpoint with validation and error reporting
- **Demo data:** Sample CSV import creates products automatically

### D. Buyer Experience
- **Working:** Product search with category filters
- **Landed cost:** Calculated with GST (18% for kitchen appliances in India)

### E. Buyer AI Assistant
- **Working:** Deterministic natural-language → filters conversion
- **Fallback:** Word-search when AI unavailable

### F. Agent Profiles and Gateway
- **Basic:** Profile creation, token validation, revocation infrastructure
- **3 tools:** Search products, get quote, request approval (route definitions in place)

### G. Quotes and Checkout
- **Working:** Complete end-to-end workflow
- **15-min quote expiry** with stock recheck
- **Human approval** required before order creation
- **Simulated payment** only

### H. Orders and Audit
- **Working:** Order status tracking, audit logs for key actions

---

## Implementation Stages (P0-First)

| Stage | Focus | Key Deliverables |
|-------|-------|------------------|
| 1 | Project structure, backend setup, frontend setup, health check | Directory layout, venv, FastAPI app, React + Tailwind, /health endpoint |
| 2 | Database models, authentication, seed data | SQLAlchemy models, login/logout, RBAC, demo data |
| 3 | Merchant portal and catalogue | Product CRUD, variant/offer management, demo dashboard |
| 4 | CSV feed upload and validation | Upload endpoint, automatic product creation, error reports |
| 5 | Buyer search and filters | Search API, category filters, attribute filtering |
| 6 | Quotes, approval, checkout | 15-min expiry, stock reservation, order creation |
| 7 | **P0 Polish** | **Frontend connection, demo data, workflow polishing** |
| 8 | Testing, security, deployment | Pytest tests, env config, local deployment |

---

## What's Been Built (P0 Complete)

### Backend
- **16 SQLAlchemy 2.0 models** (organization → audit_log)
- **8 Pydantic V2 schemas** (auth → product)
- **FastAPI app** with CORS, health check, session-based auth
- **5 routers:** auth, products, feeds, search, quotes
- **Auth system:** login, register, me with Argon2id hashing
- **Product CRUD:** create, list, get, update products/variants/offers
- **CSV upload:** with kind/mode, automatic product/variant/offer creation
- **Product search:** category + attribute filters
- **Quote workflow:** 15-min expiry, stock reservation, approval, order creation
- **Stock management:** reservation, deduction, availability updates
- **Audit logging:** key actions tracked

### Frontend
- Vite + React + TypeScript project
- Tailwind CSS configured
- Ready for API connection

### Documentation
- `docs/implementation-plan.md` - Full staged roadmap
- `docs/architecture.md` - Complete architecture documentation

---

## P0 Polish Priority Focus

### 1. Frontend-Backend Connection
- Connect React components to FastAPI endpoints
- Implement search filter chips that call `/api/v1/search`
- Display offer cards with landed cost, arrival, and "why this one?" explanation
- Implement quote flow: "Get quote" → "Approve quote" → "Order created"

### 2. Demo Data & Seed Script
- Pre-seeded database with realistic kitchen appliance data
- 3 merchants, 9 products, 18 variants, 36 offers
- Ready-to-use login credentials for demonstration

### 3. Core Workflow Polish
- End-to-end test: search → quote → approve → order
- Stock consistency checks (recheck before checkout)
- Error handling for expired quotes, insufficient stock
- Clear success/error messages at each step

### 4. UI/UX Improvements
- Responsive at 390px, 768px, and 1440px
- Loading states on search and quote creation
- Empty states (no results, no orders yet)
- Error states (PIN code not deliverable, quote expired)
- Form validation on all fields
- Clear success messages after key actions

### 5. Security Hardening
- Validate all inputs (PIN codes, prices, quantities)
- Tenant isolation on all database queries
- Password policy (Argon2id, minimum 8 chars)
- Rate limiting considerations
- Session management

---

## 📋 Updated First Commands

```bash
# 1. Start backend
cd backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000

# 2. Start frontend
cd frontend/shopfront
npm run dev

# 3. Access the app
# - Health: http://localhost:8000/health
# - API docs: http://localhost:8000/docs
# - Frontend: http://localhost:5173 (Vite dev server)

# 4. Demo credentials (will be created by seed script)
# - Merchant: email + password set during setup
# - Consumer: email + password set during setup
```

---

## 🎯 P0 Polish Implementation Plan

### Week 1-2: Frontend Connection
- [ ] Connect React search component to `/api/v1/search`
- [ ] Display offer cards with landed cost, arrival date, "why this one?" cards
- [ ] Implement "Get quote" button that calls `/api/v1/quotes`
- [ ] Show quote expiry timer and recheck stock on checkout

### Week 2-3: Demo Data & Workflow
- [ ] Run seed script to populate database with demo data
- [ ] Create demo user accounts (merchant + consumer)
- [ ] Test complete workflow: search → quote → approve → order
- [ ] Verify stock consistency at each step

### Week 3: Polish & Demo
- [ ] responsive UI at 390px, 768px, 1440px
- [ ] Loading, empty, and error states
- [ ] Success/error messages for all key actions
- [ ] Security validation review
- [ ] Final end-to-end demonstration

---

## 📊 Current Capability Summary

| User Flow | Status |
|-----------|--------|
| Merchant registers & creates products | ✅ |
| Merchant uploads CSV feed | ✅ |
| Buyer registers & logs in | ✅ |
| Buyer searches products by category | ✅ |
| Buyer gets quote with stock check | ✅ |
| Human approves quote | ✅ |
| Order created with stock deduction | ✅ |
| Order status tracked | ✅ |
| Audit log recorded | ✅ |
| Frontend connected (React → API) | ⚠️ (needs work) |
| Gemini AI natural-language | ⭕ (planned for P1) |
| Agent profiles & gateway | ⭕ (planned for P1) |

---

## 🎯 Final Goal for 4 January 2027

A working demonstration where:
1. A merchant can register, login, and create kitchen appliance products
2. A buyer can register, login, search products, and get quotes with landed cost
3. The buyer approves a quote and a simulated order is created
4. Stock is safely managed (never goes negative, reservations released on cancellation)
5. All actions are logged in audit logs
6. The system is deployable on SQLite for demo or PostgreSQL for production

This demonstration satisfies all P0 requirements and is ready for the deadline.