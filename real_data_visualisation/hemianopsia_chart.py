import gradio as gr
import plotly.graph_objects as go
import json
import pandas as pd
import numpy as np

with open(file="real_data_visualisation/visual_stimula_reaction_time_data.json", mode='r') as file:
    data = json.load(file)

unSeenPoints_df = pd.DataFrame(data["unSeenPoints"])
seenPoints_df = pd.DataFrame(data["seenPoints"])

# unSeenPoints_df["z"] = np.log(unSeenPoints_df["z"])
# seenPoints_df["z"] = np.log(seenPoints_df["z"])

# print(seenPoints_df.head())

color_map = {
    "seenPoints": "#1abac9",
    "unSeenPoints": "#d21b1b"
}

def scatter_chart():
    fig = go.Figure()
    fig.add_trace(go.Scatter3d(
        x=unSeenPoints_df["x"],
        y=unSeenPoints_df["y"],
        z=unSeenPoints_df["z"],
        name="unSeenPoints",
        mode="markers",
        marker=dict(size=5, color=color_map["unSeenPoints"]),
    ))
    
    fig.add_trace(go.Scatter3d(
        x=seenPoints_df["x"],
        y=seenPoints_df["y"],
        z=seenPoints_df["z"],
        name="seenPoints",
        mode="markers",
        marker=dict(size=5, color=color_map["seenPoints"]),
    ))
    
    fig.update_layout(
        title="3d Scatterplot of Seen and Unseen Points",
        scene=dict(
            aspectmode="data",
            xaxis=dict(title="X (left/right)"),
            yaxis=dict(title="Y (up/down)"),
            zaxis=dict(title="Z (further/closer)"),
        ),
    )
    return fig

with gr.Blocks() as app:
    gr.Markdown("# 3d Scatterplot of Seen and Unseen Points")
    plot = gr.Plot(value=scatter_chart(), container=True)

app.launch()