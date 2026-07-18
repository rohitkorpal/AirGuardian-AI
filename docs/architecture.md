# System Architecture

AirGuardian AI uses a decoupled system architecture designed for low-latency recommendations and hybrid retrieval.

---

## 1. Component Topology

- **Next.js 15 Frontend**: Responsible for map interactions (using Leaflet), reactive data state management (using React Query), and real-time visualization of risks.
- **FastAPI Backend Router**: High-throughput asyncio server that routes user prompts to agents, handles model predictions, and coordinates authentication.
- **Elasticsearch Engine**:
  - **Vector DB**: Stores chunks of governmental publications (like Delhi's Graded Response Action Plan - GRAP) and clinical literature mapped to dense vectors.
  - **Relational / Profile Store**: Stashes user details and logs.
  - **Geospatial Indexes**: Indexes hospitals and medical facilities in Delhi with latitude/longitude coordinates (`geo_point`), allowing fast radial searches.
- **LangGraph Agent Mesh**: A state machine that utilizes Gemini/OpenAI tool calling to invoke dedicated nodes depending on the query context.

---

## 2. Agent Workflow

```
[User Request]
       │
       ▼
┌──────────────┐
│ Input Router │
└──────┬───────┘
       ├─────────────────────────────────┐
       ▼ (AQI/Health Request)            ▼ (General Search/Guideline Request)
┌──────────────┐                  ┌──────────────┐
│  AQI Agent   │                  │ Search Agent │
└──────┬───────┘                  └──────┬───────┘
       ▼                                 │
┌──────────────┐                         │
│ Health Agent │                         │
└──────┬───────┘                         │
       ▼                                 │
┌───────────────────┐                    │
│  Emergency Check  │                    │
└──────┬────────────┘                    │
       ├─────────────────┐               │
       ▼ (Emergency)     ▼ (Safe)        │
┌──────────────┐         │               │
│  Emergency   │         │               │
│    Agent     │         │               │
└──────┬───────┘         │               │
       │                 ▼               ▼
       └──────────────┬──────────────────┘
                      ▼
            ┌──────────────────┐
            │  Recommendation  │
            │      Agent       │
            └─────────┬────────┘
                      ▼
               [Final Response]
```

---

## 3. Data Schema & Ingestion

### Elasticsearch Mappings

#### guidelines_index
- `title` (keyword)
- `content` (text)
- `content_vector` (dense_vector, 768 dimensions for Gemini, 1536 for OpenAI)
- `source_type` (keyword)

#### hospital_index
- `name` (keyword)
- `location` (geo_point)
- `address` (text)
- `contact_number` (keyword)
- `facilities` (keyword, array)
