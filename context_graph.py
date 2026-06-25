import os
import sys
import asyncio
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Verify that OpenAI API key is configured
if not os.getenv("OPENAI_API_KEY"):
    print("WARNING: 'OPENAI_API_KEY' is not set in the environment.")
    print("Please create a '.env' file based on '.env.example' and provide a valid key.")
    print("Example: OPENAI_API_KEY=sk-proj-...")
    print("Aborting script execution.")
    sys.exit(1)

# Import Graphiti modules with robust try-except fallbacks
try:
    from graphiti_core import Graphiti
except ImportError:
    print("Error: Could not import Graphiti. Please install it using 'pip install graphiti-core'.")
    sys.exit(1)

try:
    from graphiti_core.driver.neo4j_driver import Neo4jDriver
except ImportError:
    print("Error: Could not import Neo4jDriver from graphiti_core.driver.neo4j_driver.")
    sys.exit(1)

try:
    from graphiti_core import EpisodeType
except ImportError:
    try:
        from graphiti_core.nodes import EpisodeType
    except ImportError:
        # Fallback helper if the enum import path varies in future versions
        class EpisodeType:
            text = "text"
            json = "json"
            message = "message"

async def run_boilerplate():
    # 1. Configuration
    neo4j_uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    neo4j_user = os.getenv("NEO4J_USER", "neo4j")
    neo4j_password = os.getenv("NEO4J_PASSWORD", "graphiti_password")

    print("Initializing Neo4j Driver...")
    print(f"URI: {neo4j_uri}")
    print(f"User: {neo4j_user}")

    # 2. Initialize the Neo4j Graph Driver
    driver = Neo4jDriver(
        uri=neo4j_uri,
        user=neo4j_user,
        password=neo4j_password,
        database="neo4j"
    )

    # 3. Instantiate the Graphiti Client
    print("\nInstantiating Graphiti client...")
    graphiti = Graphiti(graph_driver=driver)

    # 4. Build necessary indices and constraints in Neo4j
    # This must be run once to ensure constraints exist before inserting data
    print("Building database indices and constraints (if not already built)...")
    await graphiti.build_indices_and_constraints()
    print("Schema initialized successfully.")

    # 5. Ingest temporal episodes
    # We will simulate a developer's changing job role, manager, and tech stack over time.
    now = datetime.now(timezone.utc)
    
    episodes = [
        {
            "name": "hiring_event",
            "body": "Alice was hired as a Junior Python Developer at Acme Corp. Her manager is Bob. She works in the Backend engineering team.",
            "time": now - timedelta(days=180),
            "description": "Initial HR hire announcement"
        },
        {
            "name": "promotion_event",
            "body": "Alice has been promoted to Senior Developer at Acme Corp. She has started working on the company's new Graphiti implementation to build AI memory features.",
            "time": now - timedelta(days=90),
            "description": "Promotion and project assignment log"
        },
        {
            "name": "team_transfer_event",
            "body": "Alice transferred to the AI Platform team today. Her new manager is Charlie. She is leading the temporal knowledge graph integrations.",
            "time": now,
            "description": "Team transfer update"
        }
    ]

    print("\nIngesting temporal episodes...")
    for ep in episodes:
        print(f"-> Adding Episode: '{ep['name']}' (Simulated Date: {ep['time'].strftime('%Y-%m-%d')})")
        
        await graphiti.add_episode(
            name=ep["name"],
            episode_body=ep["body"],
            source=EpisodeType.text,
            source_description=ep["description"],
            reference_time=ep["time"]
        )
    print("All episodes ingested successfully!")

    # 6. Query the graph to demonstrate temporal search & context retrieval
    queries = [
        "Who is Alice's manager?",
        "What is Alice's job title and role?",
        "What technologies or projects does Alice work on?"
    ]

    print("\nRunning context graph queries...")
    for query in queries:
        print(f"\n==========================================")
        print(f"QUERY: '{query}'")
        print(f"==========================================")
        
        results = await graphiti.search(query=query, num_results=5)
        
        if not results:
            print("No results returned.")
            continue

        print(f"Found {len(results)} matching facts:")
        for idx, result in enumerate(results):
            print(f"\n[{idx + 1}] Result details:")
            
            # Print standard edge attributes if they exist
            if hasattr(result, "fact"):
                print(f"  Fact: {result.fact}")
            if hasattr(result, "uuid"):
                print(f"  UUID: {result.uuid}")
            if hasattr(result, "source_node_uuid"):
                print(f"  Source Node: {result.source_node_uuid}")
            if hasattr(result, "target_node_uuid"):
                print(f"  Target Node: {result.target_node_uuid}")
            
            # Dynamically dump any additional attributes to expose the model structure
            attrs = {k: v for k, v in vars(result).items() if not k.startswith('_')} if hasattr(result, '__dict__') else {}
            skip_attrs = {"fact", "uuid", "source_node_uuid", "target_node_uuid"}
            remaining_attrs = {k: v for k, v in attrs.items() if k not in skip_attrs}
            if remaining_attrs:
                print("  Metadata:")
                for k, v in remaining_attrs.items():
                    print(f"    {k}: {v}")

    # Close the driver connection
    await driver.close()
    print("\nDriver connection closed. Boilerplate execution complete!")

if __name__ == "__main__":
    # Run the async boilerplate function
    asyncio.run(run_boilerplate())
