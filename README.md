# Graphiti Context Graph Prototype Boilerplate

This repository contains a prototype boilerplate for building and querying a **temporal context graph** (long-term agent memory) using the `graphiti-core` framework.

It sets up a local **Neo4j** graph database using Docker Compose, ingests a series of time-stamped events (episodes) about a software developer's career progression, and demonstrates temporal query retrieval.

---

## Prerequisites

Before running the boilerplate, ensure you have the following installed:
1. **Python 3.10+**
2. **Docker & Docker Compose**
3. **OpenAI API Key** (Graphiti defaults to OpenAI for LLM-based entity and relationship extraction)

---

## Getting Started

### 1. Spin up Neo4j Graph Database
We use Docker Compose to start a local Neo4j 5.26 instance with the **APOC plugin** enabled (required by Graphiti):

```bash
docker compose up -d
```

This will run Neo4j in the background:
- **Bolt protocol:** `bolt://localhost:7687` (used by the python script)
- **Neo4j Browser:** `http://localhost:7474` (web UI where you can explore the graph visually; default credentials are `neo4j` / `graphiti_password`)

### 2. Set Up the Python Environment
Create a virtual environment (requires **Python 3.10+**) and install the required dependencies:

```bash
# Create virtual environment using Python 3.10 or higher
python3.10 -m venv venv  # or python3.11 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure Environment Variables
Copy the template `.env.example` file to `.env`:

```bash
cp .env.example .env
```

Open the newly created `.env` file and set your OpenAI API key:

```env
OPENAI_API_KEY=sk-proj-YOUR_ACTUAL_KEY
```

---

## Running the Boilerplate

Execute the Python script to build the graph, ingest the episodes, and run temporal search queries:

```bash
python context_graph.py
```

### What Happens Under the Hood
1. **Database Schema Setup:** The script calls `build_indices_and_constraints()` to prepare the Neo4j schema with indices for entities, edges, and episodes.
2. **Episode Ingestion:** The script simulates three temporal milestones for a developer, Alice:
   - **T-180 days:** Alice hired as a Junior Python Developer on the backend team. Her manager is **Bob**.
   - **T-90 days:** Alice promoted to Senior Developer, assigned to a **Graphiti** project.
   - **T-0 days (Today):** Alice transferred to the AI Platform team. Her new manager is **Charlie**.
3. **LLM Extraction:** Graphiti sends the episode text chunks to the LLM to dynamically extract entity nodes (Alice, Bob, Charlie, Acme Corp, Backend Team, AI Platform Team, Graphiti) and temporal relationship edges.
4. **Hybrid Search Queries:** The script queries the graph for Alice's current job role, manager, and tech stack. The output shows facts tracked over time (e.g. historical and current manager relationship).
