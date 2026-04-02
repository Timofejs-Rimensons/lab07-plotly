import gradio as gr
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
import pandas as pd
import numpy as np
import plotly.express as px

data = {
    "handData1": {
        "path": "./motor_amplification/data/005774.json",
        "handType": "handData",
        "data": None
    },
    "handData2": {
        "path": "./motor_amplification/data/479379.json",
        "handType": "adaptedHandData",
        "data": None
    },
    "handData3": {
        "path": "./motor_amplification/data/479379.json",
        "handType": "handData",
        "data": None
    },
}

def extract_hand_data(file_path, hand_type):
    with open(file_path, "r") as f:
        data = json.load(f)

    rows = []

    for hand_entry in data[hand_type]:
        hand = hand_entry["hand"]
        
        coordinate_types = {
            "horizontalCoordinates": "horizontal",
            "verticalCoordinates": "vertical"
        }

        for key, direction_label in coordinate_types.items():
            for coord in hand_entry.get(key, []):
                rows.append({
                    "x": coord["x"],
                    "y": coord["y"],
                    "z": coord["z"],
                    "hand": hand,
                    "direction": direction_label,
                })

    return pd.DataFrame(rows)

for key, val in data.items():
    data[key]["data"] = extract_hand_data(val["path"], val["handType"])


color_map = {
    "left_hand": "#a720a4",
    "right_hand": "#18b027"
}

def hand_movement_plot(hand_data_df):
    is_left = hand_data_df["hand"] == "LEFT"
    is_right = hand_data_df["hand"] == "RIGHT"
    is_vertical = hand_data_df["direction"] == "vertical"
    is_horisontal = hand_data_df["direction"] == "horizontal"
    
    fig = go.Figure()
    fig = px.density_heatmap(
        x=hand_data_df["x"][is_left][is_horisontal], 
        y=hand_data_df["z"][is_left][is_horisontal], 
        nbinsx=20, 
        nbinsy=20,
        color_continuous_scale="Viridis"
    )
    # fig.add_trace(go.Scatter3d(
    #     x=hand_data_df["x"][is_left],
    #     y=hand_data_df["y"][is_left],
    #     z=hand_data_df["z"][is_left],
    #     name="Left Hand",
    #     mode="markers",
    #     marker=dict(size=5, color=color_map["left_hand"]),
    # ))
    
    # fig.add_trace(go.Scatter3d(
    #     x=hand_data_df["x"][is_right],
    #     y=hand_data_df["y"][is_right],
    #     z=hand_data_df["z"][is_right],
    #     name="Right Hand",
    #     mode="markers",
    #     marker=dict(size=5, color=color_map["right_hand"]),
    # ))
    return fig

def plot_amplification(actual_df, adapted_df):
    fig = make_subplots(
        rows=2, cols=2, 
        subplot_titles=(
            "Left Horizontal (X)", "Left Vertical (Y)",
            "Right Horizontal (X)", "Right Vertical (Y)"
        )
    )

    def add_hand_data(df, hand, direction, col_idx, row_idx):
        filtered = df[(df['hand'] == hand) & (df['direction'] == direction)]
        val_col = 'x' if direction == 'horizontal' else 'y'
        return filtered[val_col]

    hands = ["LEFT", "RIGHT"]
    directions = ["horizontal", "vertical"]

    showlegend = True
    for row_idx, hand in enumerate(hands, 1):
        for col_idx, direction in enumerate(directions, 1):
            actual_series = add_hand_data(actual_df, hand, direction, col_idx, row_idx)
            adapted_series = add_hand_data(adapted_df, hand, direction, col_idx, row_idx)

            fig.add_trace(go.Scatter(y=actual_series, showlegend=showlegend, name=f'Actual', line=dict(color='blue')), row=row_idx, col=col_idx)
            fig.add_trace(go.Scatter(y=adapted_series, showlegend=showlegend, name=f'Adapted', line=dict(color='red', dash='dash')), row=row_idx, col=col_idx)
            showlegend = False
    fig.update_layout(title_text="Motor Amplification Analysis: Actual vs Target", height=800, showlegend=True)
    return fig

with gr.Blocks() as app:
        with gr.Row():
            with gr.Column():
                gr.Markdown("# Real vs Amplified movement")
                plot = gr.Plot(value=plot_amplification(
                    actual_df=data["handData1"]["data"], 
                    adapted_df=data["handData2"]["data"]), 
                    container=True
                )

app.launch()