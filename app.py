# Smart Traffic Navigator
import os
import sys
import networkx as nx
import matplotlib.pyplot as plt

# --- Environment Fix for Windows Spark ---
if os.name == 'nt':
    java_home = os.environ.get('JAVA_HOME', '')
    if ' ' in java_home and not java_home.startswith('"'):
        os.environ['JAVA_HOME'] = f'"{java_home}"'

os.environ['PYSPARK_PYTHON'] = sys.executable
os.environ['PYSPARK_DRIVER_PYTHON'] = sys.executable

# --- Data Engine Selection ---
use_spark = False
print("Initializing Data Engine...")

if os.environ.get('DISABLE_SPARK') != 'true':
    try:
        from pyspark.sql import SparkSession
        spark = SparkSession.builder \
            .appName("SmartTrafficNavigator") \
            .master("local[1]") \
            .config("spark.driver.host", "localhost") \
            .getOrCreate()
        spark.sparkContext.setLogLevel("ERROR")
        use_spark = True
        print("Spark Session Started Successfully")
    except Exception as e:
        print(f"Spark initialization skipped/failed: {e}")
        use_spark = False

if not use_spark:
    print("Running with Pandas Engine")
    import pandas as pd

# --- 1. Load Data ---
dataset_path = "Banglore_traffic_Dataset.csv"
if not os.path.exists(dataset_path):
    print(f"Error: Dataset {dataset_path} not found!")
    sys.exit(1)

print(f"Loading: {dataset_path}")

if use_spark:
    try:
        df = spark.read.csv(dataset_path, header=True, inferSchema=True)
        mapping = {"Average Speed": "speed", "Area Name": "source", "Road/Intersection Name": "destination"}
        for old, new in mapping.items():
            if old in df.columns: df = df.withColumnRenamed(old, new)
        
        if "distance" not in df.columns:
            from pyspark.sql.functions import col
            df = df.withColumn("distance", col("speed") * 0.1 + 1.0)
        
        df = df.dropna(subset=["source", "destination", "speed"])
        df = df.filter(df.speed > 0)
        df = df.withColumn("cost", df.distance / df.speed)
        
        rows = df.select("source", "destination", "cost").limit(10000).collect()
        data = [{"source": r["source"], "destination": r["destination"], "cost": r["cost"]} for r in rows]
    except Exception as e:
        print(f"Spark read failed: {e}. Switching to Pandas...")
        use_spark = False

if not use_spark:
    pdf = pd.read_csv(dataset_path)
    mapping = {"Average Speed": "speed", "Area Name": "source", "Road/Intersection Name": "destination"}
    pdf = pdf.rename(columns=mapping)
    if "distance" not in pdf.columns:
        pdf["distance"] = pdf["speed"] * 0.1 + 1.0
    pdf = pdf.dropna(subset=["source", "destination", "speed"])
    pdf = pdf[pdf["speed"] > 0]
    pdf["cost"] = pdf["distance"] / pdf["speed"]
    data = pdf[["source", "destination", "cost"]].to_dict('records')

# --- 2. Build Graph ---
G = nx.Graph()
for item in data:
    G.add_edge(str(item['source']), str(item['destination']), weight=item['cost'])

# Ensure connectivity between areas for demo
areas = sorted(list(set([str(item['source']) for item in data])))
for i in range(len(areas)-1):
    G.add_edge(areas[i], areas[i+1], weight=2.0)

print(f"Graph Built: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")

# --- 3. Interaction (User Friendly) ---
nodes = sorted(list(G.nodes))
node_map = {n.lower(): n for n in nodes} # For case-insensitive lookup

print("\n📍 Available Nodes:")
# Print in columns
for i in range(0, len(nodes), 3):
    row = nodes[i:i+3]
    print(" | ".join(f"{n:25}" for n in row))

def get_node_input(prompt, default):
    while True:
        val = input(f"{prompt} (default: {default}): ").strip()
        if not val:
            return default
        if val.lower() in node_map:
            return node_map[val.lower()]
        print(f"❌ '{val}' not found. Please choose from the list above.")

src = get_node_input("\nEnter Source", nodes[0])
dest = get_node_input("Enter Destination", nodes[-1])

try:
    path = nx.shortest_path(G, source=src, target=dest, weight='weight')
    cost = nx.shortest_path_length(G, source=src, target=dest, weight='weight')
    print(f"\n✅ Optimal Route: {' ➔ '.join(path)}")
    print(f"📉 Total Traffic Cost: {round(cost, 3)}")
    
    # 4. Visualization
    print("\n📊 Generating visualization...")
    plt.figure(figsize=(12, 7))
    sub_nodes = set(path)
    for n in path: sub_nodes.update(list(G.neighbors(n)))
    sub_G = G.subgraph(sub_nodes)
    pos = nx.spring_layout(sub_G, seed=42)
    nx.draw(sub_G, pos, with_labels=True, node_color='lightblue', node_size=1200, font_size=8, edge_color='gray')
    path_edges = list(zip(path, path[1:]))
    nx.draw_networkx_nodes(sub_G, pos, nodelist=path, node_color='orange', node_size=1500)
    nx.draw_networkx_edges(sub_G, pos, edgelist=path_edges, edge_color='red', width=3)
    plt.title(f"Smart Traffic Navigator: {src} to {dest}")
    plt.tight_layout()
    plt.show()
except nx.NetworkXNoPath:
    print("❌ No path found between these locations.")
except Exception as e:
    print(f"❌ Error: {e}")

if use_spark: spark.stop()