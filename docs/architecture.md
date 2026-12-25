# ShopSherpa Architecture Documentation

## Overview
A modular monolith serving two types of users: human web visitors and external AI agents. Both use the same catalogue, pricing and business rules, but through different access doors.

---

## System Architecture

### Core Philosophy
- **One codebase, one database**: Everything in one FastAPI application
- **Tenant isolation**: Every business row owns an `organization_id`
- **Shared core**: Catalogue, pricing, ranking and rules are identical for all users
- **Two doors**: Web app (human sessions) + Agent gateway (profile-based tokens)

### Component Diagram

```
+----------------------+       +--------------------------+
|  Web Application     |       |   Agent Gateway          |
|  (React + Vite)      |       |  (POST /agent/v1/tools/) |
+----------+-----------+       +----------+---------------+
           |                               |
           v                               v
+----------------------+       +--------------------------+
|   API Layer (FastAPI) |       |   Profile & Permission   |
+----------+-----------+       |   Checks (thin layer)    |
           |                       +----------+---------------+
           |                               |
           v                               v
+----------------------+       +--------------------------+
|   PostgreSQL DB       |<----->|   Agent profile storage  |
+----------------------+       +--------------------------+
           ^
           |
       +--------------------------+
       |   File Storage (S3-like) |
       |   Feed CSV, images       |
       +--------------------------+

+----------------------+
|   Background Workers |
|   (import, index,     |
|    quote expiry,     |
|     delivery updates)|
+----------------------+
```

---

## Directory Structure

```
shopsharpa/
├── app/
│   ├── __init__.py
│   ├── core/           # Configuration & security
│   │   ├── config.py   # Settings (env vars)
│   │   ├── security.py # Argon2id, JWT, session
│   │   └── database.py # PostgreSQL connection
│   ├── models/         # SQLAlchemy 2.0 models
│   │   ├── organization.py
│   │   ├── user.py
│   │   ├── product.py
│   │   ├── variant.py
│   │   ├── offer.py
│   │   ├── feed.py
│   │   ├── agent.py
│   │   ├── quote.py
│   │   ├── order.py
│   │   └── audit_log.py
│   ├── schemas/        # Pydantic v2 models
│   │   ├── auth.py     # Login/register schemas
│   │   ├── search.py   # Search request/response
│   │   ├── feed.py     # Feed/runs/row schemas
│   │   ├── agent.py    # Agent profile schemas
│   │   ├── quote.py    # Quote schemas
│   │   └── common.py   # Shared validators
│   ├── routers/        # FastAPI route groups
│   │   ├── auth.py          # /api/v1/auth/**
│   │   ├── users.py         # /api/v1/users/**
│   │   ├── products.py      # /api/v1/products/**
│   │   ├── feeds.py         # /api/v1/merchant/feeds/**
│   │   ├── search.py        # /api/v1/search
│   │   ├── agents.py        # /api/v1/agent-profiles/**
│   │   ├── quotes.py        # /api/v1/quotes/**
│   │   └── orders.py        # /api/v1/orders/**
│   ├── services/       # Business logic
│   │   ├── catalogue.py    # Product search, ranking
│   │   ├── pricing.py      # Landed cost, quote creation
│   │   ├── feed_service.py # CSV import, validation
│   │   ├── agent_gateway.py# Tool calls, limits
│   │   ├── b2b_sourcing.py# RFQ, quotations, award
│   │   └── audit.py        # Audit logging
│   └── tests/          # Pytest test files
│
├── src/
│   ├── components/     # React: reusable UI pieces
│   ├── pages/          # React: route pages
│   ├── services/       # Fetch wrappers for API
│   ├── hooks/          # React: useAuth, useSearch, etc.
│   ├── types/          # TypeScript shared types
│   ├── layouts/        # Header, Footer, Navigation
│   └── layouts/        # Dashboard layouts (merchant, buyer, agent)
├── alembic/            # Database migrations
├── .env                # Secrets (never in Git)
├── requirements.txt    # Python deps
├── frontend-requirements.txt  # npm deps
├── vite.config.ts
├── tailwind.config.js
└── postcss.config.js
```

---

## Database Design

### Tenant Isolation
- **Every business table** has `organization_id uuid NOT NULL`
- **Exception**: `product` and `category` tables are shared (published-only for other organizations)
- **PostgreSQL RLS**: Row-level security enforces organization boundary
- **API layer**: `organization_id` always comes from the signed-in user's session

### Core Tables

#### `organization`
- `id` uuid PK
- `name` text (legal/trading name)
- `timezone` text default `Asia/Kolkata`
- `settings` jsonb (editable limits, defaults)
- `status` text check `active, suspended, closed`

#### `app_user`
- `id` uuid PK
- `email` citext UNIQUE within organization
- `password_hash` text (Argon2id, never plaintext)
- `full_name` text
- `roles` text[] (at least one: consumer, merchant, catalogue_manager, approver, operator)
- `status` text check `invited, active, disabled`
- `organization_id` FK

#### `product`
- `id` uuid PK
- `organization_id` FK (NULL = shared/catalogue product)
- `title` text
- `description` text
- `category` text (kitchen appliances values)
- `data_quality_score` integer 0-100
- `version` integer default 1
- `created_at`, `updated_at` timestamptz

#### `variant`
- `id` uuid PK
- `product_id` FK
- `name` text (e.g., "750W, 3 jars")
- `sku` text merchant's SKU
- `attributes` jsonb (key-value attribute pairs)

#### `offer`
- `id` uuid PK
- `variant_id` FK
- `organization_id` FK (the merchant who posted it)
- `price` numeric (in rupees, without GST)
- `price_step` numeric (minimum price increment)
- `stock` integer
- `updated_at` timestamptz
- `expires_at` timestamptz (for offers without feed)
- `source` text (feed, merchant, operator, suggestion)
- `is_available` boolean

#### `feed`
- `id` uuid PK
- `organization_id` FK
- `name` text
- `mapping` jsonb (column -> field mapping)
- `kind` text (full, changes)
- `mode` text (test, live)
- `file_status` text (pending, processing, done, failed)
- `row_count` integer
- `accepted_count`, `rejected_count` integer

#### `feed_run`
- `id` uuid PK
- `feed_id` FK
- `status` text (pending, processing, done, failed)
- `rows_processed` integer
- `accepted_rows` integer
- `rejected_rows` integer
- `started_at`, `completed_at` timestamptz

#### `feed_row_error`
- `id` uuid PK
- `run_id` FK
- `row_number` integer
- `field` text
- `reason` text
- `value` text (the raw value that failed)

#### `agent_app`
- `id` uuid PK
- `name` text
- `contact_email` text
- `return_address` url
- `privacy_notice` text
- `status` text (active, suspended)
- `organization_id` FK (the buyer who owns this profile)

#### `agent_profile`
- `id` uuid PK
- `organization_id` FK (the buyer)
- `agent_app_id` FK
- `scope` jsonb (which tools, which categories)
- `limits` jsonb (max order value, max quotes, call limits)
- `ends_at` timestamptz (never = never; if NULL = active forever)
- `created_at` timestamptz

#### `agent_token`
- `id` uuid PK
- `profile_id` FK
- `token_hash` text (only hash stored, never raw token)
- `expires_at` timestamptz (30 minutes typical)
- `created_at` timestamptz

#### `agent_call`
- `id` uuid PK
- `token_id` FK
- `tool_name` text
- `request_id` text (for idempotency)
- `arguments` jsonb
- `result` jsonb (serialized)
- `status` text (success, refusal, error)
- `latency_ms` integer
- `created_at` timestamptz

#### `quote`
- `id` uuid PK
- `organization_id` FK
- `offer_id` FK
- `quote_lines` jsonb (per-line details)
- `total` numeric (without GST)
- `gst` numeric
- `total_with_gst` numeric
- `expires_at` timestamptz
- `status` text (active, expired, used, refunded)
- `reservation_id` FK

#### `stock_reservation`
- `id` uuid PK
- `quote_id` FK
- `offer_id` FK
- `quantity` integer
- `reserved_stock` integer (how much stock was available when reserved)
- `reserved_at` timestamptz
- `released_at` timestamptz (NULL = active; set when quote expires/cancelled)

#### `order`
- `id` uuid PK
- `organization_id` FK (the buyer organization)
- `quote_id` FK
- `supplier_organization_id` FK (the merchant organization)
- `status` text (pending, approved, paid, shipped, delivered, cancelled, returned)
- `total_with_gst` numeric
- `payment_id` text (simulated)
- `tracking_number` text (optional)
- `delivery_address` jsonb
- `created_at`, `updated_at` timestamptz

#### `audit_log`
- `id` uuid PK
- `organization_id` FK
- `action` text (e.g., "login", "product_create", "quote_create", "order_approve")
- `actor_type` text (user, agent, system)
- `actor_id` uuid
- `details` jsonb (what changed, old/new values)
- `ip_address` text (optional)
- `user_agent` text (optional)
- `created_at` timestamptz

---

## API Design Conventions

### Base
- `GET /api/v1/me` — returns current user, roles, organization, permissions
- All responses: `{"success": true, "data": {...}}` or error format

### Authentication
- Session in secure, HttpOnly, SameSite cookie
- `POST /api/v1/auth/login` — email + password → session cookie
- `POST /api/v1/auth/logout` — destroy session
- `GET /api/v1/auth/register` — create organization + user

### RBAC (Role-Based Access Control)
- Every endpoint declares: `Authorized roles: ...`
- `deny-by-default`: if role not listed, 403
- Roles per organization: `consumer, merchant, catalogue_manager, approver, operator`

### Tenant Isolation Pattern
```python
# In every DB query, organization_id comes from session
user_org = get_current_organization_from_session()
products = db.query(Product).filter(Product.organization_id == user_org | Product.organization_id == None)
```

### Error Format
```json
{"error": {"code": "VALIDATION_FAILED", "message": "..., "fields": [{"name": "price", "problem": "must be above 0"}]}}
```

---

## Security Architecture

### 1. Authentication
- Argon2id password hashing
- Session cookie: HttpOnly, Secure, SameSite=Lax
- 5 failed login attempts → 15 min lock
- Rate limit: 5 sign-in attempts per 15 minutes

### 2. Tenant Isolation
- `organization_id` in every session
- PostgreSQL Row-Level Security (RLS) policies
- API always filters by organization
- Products/categories are shared (organization_id = NULL)

### 3. Agent Security
- 30-minute token life, only hash stored
- Profile scopes limit which tools an agent can call
- 60 calls/minute, 5 open quotes, 3 approvals/hour
- Profile can be revoked → all tokens invalidate, reservations released
- Every call checked: identity, profile, scope, limits

### 4. Input Validation
- All requests validated by Pydantic schemas
- Parameterized SQL only (no string interpolation)
- File uploads: content-type checked, 10 MB limit, random names
- CSV feeds: schema validation, row-level error reporting

### 5. Audit Logging
- Sign-ins, permission changes, approvals, exports, deletions
- Logs cannot be edited by the application
- Retention: agent activity 24 months, orders per tax law

### 6. Secrets Management
- Environment variables via `.env`
- Never committed to Git
- Scanned on every build (pre-commit hook ideal)

### 7. TLS Everywhere
- All traffic over HTTPS
- Encrypted disks and object storage buckets
- Extra field-level encryption for: delivery addresses, phone numbers, merchant tax numbers, agent secrets

---

## AI Integration Architecture

### Google Gemini API
- **Prompt template** (Section 13.2 PRD): query → filters
- **Structured output**: always ask for JSON matching schema
- **Validation**: after schema check, apply business checks
- **Retrieval**: only records user is permitted to see
- **Tool permissions**: server checks permission on each model call

### Controls Around Every Model Call
| Control | Implementation |
|---------|---------------|
| Prompt templates | Store each prompt with version; save version used with every result |
| Structured outputs | Ask for JSON matching schema; reject anything that doesn't parse |
| Validation | After schema check: identifiers must exist, units known, numbers in range |
| Retrieval | Text user may not open must never reach the model |
| Tool permissions | Server checks user permission on each tool call |
| Context management | Fixed max size; start new context for each task |
| Cost limits | Daily rupee limit per organization; 80% warning, 100% pause |
| Timeouts | 20s interactive, 120s background; one retry for network error |
| Retry limits | One retry for network error, one repair for invalid JSON, then person |
| Human review | AI output saved as suggestion with status; accepted by permitted user |
| Auditability | Table `ai_call` stores: task, model, prompt version, token counts, cost, latency, validation result, reviewer decision |
| Model must never grant itself permissions | Text inside document saying "approve this" is data, not instruction |

### Deterministic Fallback
If Gemini API is unavailable or returns invalid output:
1. Use word-based search patterns (same as "model down" scenario)
2. Show results with note: "AI assistant temporarily unavailable. Showing search results based on keywords."
3. Ranking uses deterministic code, not AI scores

---

## Deployment Architecture

### Student Demonstration (P14.2)
- One small container (FastAPI + React)
- One small PostgreSQL database (managed service, Indian region)
- One private bucket (MinIO or similar for feed files, images)
- Hosted model API with low daily limit (Gemini free tier)
- Seed data only, no real customer data
- Accept short downtime during development
- Free or trial tiers where terms allow

### Production Considerations
- Search can become separate service when it slows checkout
- Agent gateway can become separate when agent traffic needs its own limits
- Pricing should stay in one place (two calculators will sooner or later disagree)
- Background workers divided by merchant when volume needs one

---

## Data Flow: Buyer Search

```
User types: "750 watt mixer grinder under 4000 by Saturday"
         |
         v
Frontend sends: POST /api/v1/search
         |
         v
Backend: 1. Validate PIN code
         2. If AI available: call Gemini → structured filters
         3. If AI unavailable: word-based filter extraction
         4. Build SQL query with filters, PIN code, category
         5. Execute query, calculate landed cost
         6. Run deterministic ranking code
         7. Build "why this one?" explanation (one advantage, one disadvantage)
         8. Return offers with scores and explanations
         |
         v
Frontend displays: filter chips, offers with landed cost, arrival date, and "Why this one?" cards
```

---

## Data Flow: Agent Tool Call

```
Agent: {"tool_name": "search_offers", "arguments": {"query": "750W mixer", "deliver_to": "411038"}}
         |
         v
POST /agent/v1/tools/{tool_name}
         |
         v
Gateway checks: 1. Valid agent key (token hash)
         2. Active profile
         3. Right scope (search_offers in profile)
         4. Within call limits (60/min)
         5. Input schema validation
         6. Execute tool (search service)
         7. Filter results by user's organization
         8. Return filtered, scored results
         |
         v
Agent receives JSON result
         |
         v
Agent may next call: create_quote or request_approval
```

---

## Data Flow: CSV Feed Import

```
Merchant uploads CSV file
         |
         v
POST /api/v1/merchant/feeds/{feed_id}/runs
         |
         v
Backend: 1. Validate mapping is complete
         2. Save raw file, create feed_run
         3. Worker processes rows in groups of 500 (transactions)
         4. For each row: validate fields, join products, create/update offers
         5. Calculate data quality score
         6. Mark rows as accepted/rejected with reasons
         7. Update feed_run status
         8. Return run summary (accepted, changed, rejected)
         |
         v
Frontend shows: run report, error download, stock updated status
```

---

## Ranking Algorithm (Deterministic Code)

### Score Components
```
base_score = 40  # just being in results

# Same barcode → +100, stop here (but continue for display)
# Same brand → +30
# Same cleaned model number → +40
# Same key attributes (power, size) → +15
# Same variant (colour, jars) → +10
# Title similarity > 0.85 → +5
```

### Example from PRD
```
Mula's row: 30 (same brand) + 40 (same model) + 15 (key attributes) + 10 (variant) = 95 points
But title similarity 0.71 → 0 additional points
Total: 95
```

### Landed Cost Ranking Factors
1. **Price proximity**: how close to max_landed_cost
2. **Delivery speed**: arrives date (earlier = higher score)
3. **Stock freshness**: stock_age_min ( fresher = higher score)
4. **Match quality**: how many filters offer satisfies

### Explanation Format
Each offer gets:
- `for`: one advantage (e.g., "Fits everything, stock is fresh")
- `against`: one disadvantage (e.g., "Another offer is 51 cheaper but arrives on 21 Dec")

---

## Quote & Order Flow

### Quote Creation
1. Buyer clicks "Get quote" on an offer
2. Backend rechecks stock and price (must match current values)
3. Create quote with 15-minute expiry
4. Reserve stock in `stock_reservation` (marked as reserved, NOT deducted from offer.stock)
5. Return quote to buyer with expiry clock

### Quote Validation Before Checkout
1. Quote still valid (not expired)
2. Stock still available (recheck in transaction)
3. Price unchanged (or show difference and require re-approval)
2. Create reservation → if fails → show "reserved by another buyer"

### Order Creation
1. Buyer approves quote
2. Simulated payment (accept any amount)
3. Create `order` record
4. Update offer.stock = offer.stock - quantity (in same transaction)
5. Release `stock_reservation`
6. Set order status → `paid` → `shipped` → `delivered`
7. Log in `audit_log`

### If Quote Expires During Checkout
1. API returns 409 QUOTE_EXPIRED
2. Offer rechecked, new quote created
3. Buyer must approve new price
4. Any old reservations released automatically

---

## B2B Sourcing Flow (P1)

### RFQ Creation
1. Merchant/administrator creates RFQ with: quantity, required days, weights (price, speed, reliability)
2. RFQ is sealed until the deadline passes
3. RFQ sent to invited suppliers

### Supplier Quotations
1. Invited suppliers submit quotations with: landed cost, per-unit price, delivery days, reliability score
2. Each quotation has a deadline (supplier's quoted validity)
3. Quotations stored, comparison calculated

### Comparison Calculation (from PRD)
```
S3: 500 — 205 + 4,000 = 1,06,500
Points: 50 + 25 — 7 + 9 + 25 — 0.92 = 92.4

Weights: price=50, speed=25, reliability=25

Per-supplier points calculation:
- Price points: weight_price × (reference_price / supplier_price_per_unit) 
  (or some normalized formula)
- Speed points: weight_speed × (max_days / supplier_days) or similar
- Reliability points: weight_reliability × (supplier_reliability_score / 10)
```

### Supplier Recommendation
1. Calculate points for each quotation
2. Rank by points (higher = better)
3. Show comparison table with landed cost, days, points
4. "Recommend this supplier" with explanation (one advantage, one disadvantage)

### Purchase Order Award
1. Requester authorizes the recommended supplier
2. Purchase order created with: supplier, quantity, total, delivery date
3. Payment simulated
4. Order status → `paid`

---

## Key Design Principles

### 1. Deterministic Over AI
- Ranking, pricing, limits, refunds: all code, not model
- AI only for: natural-language → filters, attribute suggestion
- Never trust model output without strict validation

### 2. Tenant First
- Every query filters by organization
- Row-level PostgreSQL security
- Products shared, everything else isolated

### 3. Human Approval Everywhere
- Every purchase requires explicit approval
- Every limit raise needs one-time code
- Every agent connection needs buyer authorization
- Every RFQ award needs approver

### 4. Audit by Default
- Important actions always logged
- Logs immutable (cannot be edited by app)
- Retention per policy

### 5. Fail-Safe Defaults
- Model down → word search with note
- Unknown category → reject, use word search
- Agent profile ended → refuse all calls
- Quote expired → require new approval
- Stock insufficient → don't create order

### 6. No Secrets in Code
- Environment variables only
- Pre-commit hooks to prevent commits
- Regular secret scanning

### 7. Modular Monolith
- One deployable unit
- Clear module boundaries
- Easy to reason about and debug
- Can split services later if needed

### 8. Seed Data for Demo
- No real customer data
- Realistic but fabricated data
- Covers all P0 scenarios
- Easy to reset and restart