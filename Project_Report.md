# Project Report: Smart Traffic Navigator (Bangalore)
**Course:** Big Data Analytics (BDA)  
**Project Title:** Smart Traffic Navigator using Graph Theory and Distributed Computing

---

## 1. Table of Contents
1. Abstract (Pg 3)
2. Introduction (Pg 3)
3. Literature Review (Pg 4)
4. Methodology (Pg 5)
5. Results and Discussion (Pg 6)
6. Conclusions (Pg 7)
7. References (Pg 7)
8. Appendices (Pg 8)

---

## 2. Abstract
**Page no: 3**

The **Smart Traffic Navigator** is a data-driven system designed to optimize urban route selection in Bangalore, one of the most congested cities globally. This project leverages Big Data Analytics (BDA) techniques to process large-scale traffic datasets. Using **PySpark** for distributed data processing and **Pandas** for local analysis, the system calculates traffic "costs" based on average speeds and distances. It constructs a complex spatial graph using **NetworkX**, where nodes represent major areas (e.g., Indiranagar, Whitefield) and edges represent connecting roads. By applying **Dijkstra’s Shortest Path Algorithm**, the navigator identifies the most efficient route between any two points, minimizing travel time rather than just physical distance. The result is a scalable, visual tool for traffic management and personal navigation.

---

## 3. Introduction
**Page no: 3**

Bangalore's rapid urbanization has led to an exponential increase in vehicle density, resulting in severe traffic congestion and increased travel times. Traditional navigation systems often rely on static maps or proprietary real-time data that may not be accessible for academic or municipal analysis.

The objective of this project is to develop an open-source framework for traffic analysis that can:
1.  Ingest large-scale traffic datasets containing metrics like congestion levels and average speeds.
2.  Pre-process and clean data to identify meaningful road segments.
3.  Model the city's traffic network as a weighted graph.
4.  Provide a user-friendly interface to find optimal paths based on dynamic traffic costs.

By utilizing Big Data tools like Apache Spark, the system is designed to scale with growing datasets, making it suitable for city-wide traffic simulation and planning.

---

## 4. Literature Review
**Page no: 4**

### 4.1 Graph Theory in Urban Planning
Graph theory serves as the mathematical foundation for modern navigation. In an urban context, the city is modeled as $G = (V, E)$, where $V$ are intersections/areas and $E$ are road segments. Each edge $e \in E$ is assigned a weight $w$ representing travel time or impedance.

### 4.2 Dijkstra’s Algorithm
Dijkstra’s algorithm is the gold standard for finding the shortest path between nodes in a graph with non-negative weights. It works by iteratively exploring the neighbor nodes with the lowest cumulative cost, ensuring that once a destination is reached, the path taken is optimal.

### 4.3 Big Data Frameworks: Spark vs. Pandas
While Pandas is excellent for exploratory data analysis on small to medium datasets (up to a few GBs), **Apache Spark** is essential for "Big Data." Spark's resilient distributed datasets (RDDs) and DataFrames allow for parallel processing across clusters, which is vital when processing years of traffic logs or high-frequency sensor data.

---

## 5. Methodology
**Page no: 5**

The implementation follows a modular pipeline:

### 5.1 Data Ingestion
The system reads from the `Banglore_traffic_Dataset.csv`, which includes:
- **Area Name:** The source node.
- **Road/Intersection Name:** The destination node.
- **Average Speed:** Used to calculate the weight (cost) of the edge.

### 5.2 Preprocessing & Cost Calculation
Data is cleaned to remove null values and zero-speed entries (which imply total gridlock). A "Traffic Cost" is calculated using the formula:
$$\text{Cost} = \frac{\text{Distance}}{\text{Average Speed}}$$
*Note: Distance is estimated based on speed heuristics where not explicitly provided.*

### 5.3 Graph Construction
Using the `NetworkX` library, a weighted graph is built.
- Nodes are added for every unique "Area Name".
- Edges are created between "Area Name" and "Road/Intersection Name".
- Weights are assigned based on the calculated Traffic Cost.

### 5.4 Pathfinding Logic
The system prompts the user for a source and destination. It then executes the `nx.shortest_path` function using the 'weight' attribute to find the path with the minimum cumulative traffic cost.

---

## 6. Results and Discussion
**Page no: 6**

### 6.1 Optimal Route Analysis
The system successfully identifies routes. For example, a journey from **Indiranagar** to **Hebbal** might bypass high-congestion zones like MG Road if the average speed on the Ring Road is significantly higher, even if the distance is longer.

### 6.2 Visualization
The project generates a visual subgraph showing the recommended path in **orange** and the surrounding network in **blue**. This allows users to see the "density" of the network around their chosen route.

### 6.3 Performance
- **Pandas Engine:** Near-instant execution for the provided dataset (~1.5 MB).
- **Spark Engine:** Successfully initialized and ready for horizontal scaling on larger clusters.

---

## 7. Conclusions
**Page no: 7**

The Smart Traffic Navigator demonstrates that combining Big Data processing with Graph Theory provides a robust solution for urban navigation challenges. The project effectively uses Python's data science ecosystem to transform raw traffic logs into actionable navigation intelligence. 

**Future Scope:**
- Integration of real-time API data (e.g., Google Maps Traffic API).
- Implementation of A* Search for faster heuristic-based pathfinding.
- Predictive modeling using Machine Learning to forecast traffic costs based on time of day (Rush hour vs. Midnight).

---

## 8. References
**Page no: 7**

1.  **NetworkX Documentation:** Graph algorithms and visualization in Python.
2.  **Apache Spark SQL Guide:** Distributed DataFrame processing.
3.  **Dijkstra, E. W. (1959):** "A note on two problems in connexion with graphs." *Numerische Mathematik*.
4.  **Pandas Documentation:** Data structures for data analysis.

---

## 9. Appendices
**Page no: 8**

### Appendix A: Core Pathfinding Code Snippet
```python
# Build Graph
G = nx.Graph()
for item in data:
    G.add_edge(str(item['source']), str(item['destination']), weight=item['cost'])

# Find Path
path = nx.shortest_path(G, source=src, target=dest, weight='weight')
cost = nx.shortest_path_length(G, source=src, target=dest, weight='weight')
```

### Appendix B: Dataset Structure
The dataset contains columns: `Date`, `Area Name`, `Road/Intersection Name`, `Traffic Volume`, `Average Speed`, `Congestion Level`, etc.
