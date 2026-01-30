from flask import Flask, render_template, request
import matplotlib.pyplot as plt
import matplotlib
import networkx as nx
import itertools
import io
import base64

matplotlib.use("Agg")

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/get_matrix", methods=["POST"])
def get_matrix():
    num_vertices = int(request.form["num_vertices"])
    return render_template("matrix.html", num_vertices=num_vertices)

@app.route("/draw_graph_route", methods=["POST"])
def draw_graph_route():
    num_vertices = int(request.form["num_vertices"])
    matrix = [[int(request.form[f"cell_{i}_{j}"]) for j in range(num_vertices)] for i in range(num_vertices)]

    G = nx.Graph()
    G.add_nodes_from(range(num_vertices))
    for i in range(num_vertices):
        for j in range(num_vertices):
            if matrix[i][j] == 1:
                G.add_edge(i, j)

    pos = nx.circular_layout(G)
    labels = {i: chr(65+i) for i in range(num_vertices)}

    plt.figure(figsize=(5,5))
    nx.draw(G, pos, labels=labels, node_color="skyblue", node_size=800)
    buf = io.BytesIO()
    plt.savefig(buf, format="png")
    buf.seek(0)
    graph_url = base64.b64encode(buf.getvalue()).decode()
    plt.close()

    return render_template("graph.html", graph_url=graph_url,
                           num_vertices=num_vertices, matrix=matrix)

def welsh_powell(G):
    coloring = {}
    for node in sorted(G.nodes(), key=lambda x: G.degree(x), reverse=True):
        used = {coloring.get(n) for n in G.neighbors(node)}
        color = 0
        while color in used:
            color += 1
        coloring[node] = color
    return coloring

@app.route("/find_chromatic_index", methods=["POST"])
def find_chromatic_index():
    num_vertices = int(request.form["num_vertices"])
    matrix = [[int(request.form[f"cell_{i}_{j}"]) for j in range(num_vertices)] for i in range(num_vertices)]

    G = nx.Graph()
    G.add_nodes_from(range(num_vertices))
    for i in range(num_vertices):
        for j in range(num_vertices):
            if matrix[i][j] == 1:
                G.add_edge(i, j)

    coloring = welsh_powell(G)
    chromatic_index = max(coloring.values()) + 1

    colors = ["red","green","blue","yellow","cyan","magenta","orange"]
    pos = nx.circular_layout(G)

    graphs = []
    for perm in itertools.permutations(colors[:chromatic_index]):
        mapping = {i: perm[coloring[i]] for i in G.nodes()}
        plt.figure(figsize=(5,5))
        nx.draw(G, pos, node_color=list(mapping.values()),
                labels={i: chr(65+i) for i in G.nodes()}, node_size=800)
        buf = io.BytesIO()
        plt.savefig(buf, format="png")
        buf.seek(0)
        graphs.append(base64.b64encode(buf.getvalue()).decode())
        plt.close()

    return render_template("chromatic_index.html",
                           chromatic_index=chromatic_index,
                           graphs=graphs)

@app.route("/manual_color", methods=["GET"])
def manual_color():
    num_vertices = int(request.args["num_vertices"])
    matrix = [[int(request.args[f"cell_{i}_{j}"]) for j in range(num_vertices)] for i in range(num_vertices)]
    return render_template("manual_color.html", num_vertices=num_vertices, matrix=matrix)

@app.route("/manual_color_process", methods=["POST"])
def manual_color_process():
    num_vertices = int(request.form["num_vertices"])
    num_colors = int(request.form["num_colors"])
    matrix = [[int(request.form[f"cell_{i}_{j}"]) for j in range(num_vertices)] for i in range(num_vertices)]

    G = nx.Graph()
    G.add_nodes_from(range(num_vertices))
    for i in range(num_vertices):
        for j in range(num_vertices):
            if matrix[i][j] == 1:
                G.add_edge(i, j)

    coloring = welsh_powell(G)
    colors = ["red","green","blue","yellow","cyan","magenta","orange"]
    pos = nx.circular_layout(G)

    graphs = []
    for perm in itertools.permutations(colors[:num_colors]):
        mapping = {i: perm[coloring[i]] for i in G.nodes()}
        plt.figure(figsize=(5,5))
        nx.draw(G, pos, node_color=list(mapping.values()),
                labels={i: chr(65+i) for i in G.nodes()}, node_size=800)
        buf = io.BytesIO()
        plt.savefig(buf, format="png")
        buf.seek(0)
        graphs.append(base64.b64encode(buf.getvalue()).decode())
        plt.close()

    return render_template("manual_color_result.html", graphs=graphs)

if __name__ == "__main__":
    app.run(debug=True)
