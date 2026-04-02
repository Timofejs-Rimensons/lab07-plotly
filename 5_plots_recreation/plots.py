import gradio as gr
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import plotly.colors as pc
import numpy as np

df = pd.DataFrame(
    data={
    "year": [2004, 2022],
    "Norway": [5, 8],
    "Denmark": [4, 10],
    "Sweden": [13, 15]
})

color_map = {
    "Norway":  {"base": "#1e2a4a", "fill": "rgba(30, 42, 74, 0.85)"},
    "Denmark": {"base": "#e8513a", "fill": "rgba(232, 81, 58, 0.85)"},
    "Sweden":  {"base": "#4a74c9", "fill": "rgba(74, 116, 201, 0.65)"},
}

countries  = ["Sweden", "Denmark", "Norway"]


def area_chart():
    years = df["year"].tolist()

    countries = [col for col in df.columns if col != "year"]
    draw_order = df[countries].max().sort_values(ascending=False).index.tolist()

    
    fig = go.Figure()
    
    for country in draw_order:
        values = df[country].tolist()
        val_2022 = df.loc[df["year"] == 2022, country].iloc[0]

        fig.add_trace(go.Scatter(
            x=years,
            y=values,
            name=country,
            fill="tozeroy",
            mode="none",
            fillcolor=color_map[country]["fill"],
        ))

        fig.add_annotation(
            x=2022,
            y=val_2022,
            text=f"<b>{country}</b>",
            showarrow=False,
            xanchor="left",
            yanchor="middle",
            xshift=12,
            font=dict(
                family="Arial, sans-serif",
                color=color_map[country]["base"],
                size=16,
            ),
            borderpad=4,
        )

    fig.update_layout(
        xaxis=dict(
            tickvals=[2004, 2022],
            tickfont=dict(family="Arial", size=14, color="#666"),
            showgrid=False,
            zeroline=False,
        ),
        yaxis=dict(
            range=[0, 16],
            tickvals=[0, 5, 10, 15],
            tickfont=dict(family="Arial", size=14, color="#666"),
            showgrid=True,
            gridcolor="rgba(200,200,200,0.3)",
            zeroline=False,
        ),
        paper_bgcolor="white",
        plot_bgcolor="white",
        showlegend=False,
        margin=dict(l=40, r=100, t=20, b=40),
    )
    
    fig.update_layout(
        title="Changes per Country (2004-2022)"
    )

    return fig

def change_scatter_chart():    
    fig = go.Figure()

    for country in countries:
        absolute = df.loc[df["year"] == 2022, country].iloc[0] - df.loc[df["year"] == 2004, country].iloc[0]
        percent = df.loc[df["year"] == 2022, country].iloc[0] / df.loc[df["year"] == 2004, country].iloc[0] * 100

        fig.add_trace(go.Scatter(
            x=[absolute],
            y=[percent],
            mode="markers+text",
            name=country,
            marker=dict(
                size=16,
                color=color_map[country]["base"],
                line=dict(width=1, color="black"),
            ),
            text=[country],
            textfont=dict(
                family="Arial, sans-serif",
                color=color_map[country]["base"],
                size=16,
            ),
            textposition="middle right",
        ))

    fig.update_layout(
        title="Changes per Country (2004-2022)",
        xaxis_title="Absolute Change",
        yaxis_title="Percent Change",
    )
    
    fig.update_layout(
        legend=dict(
            x=1.05,
            y=1,
            xanchor="left",
            yanchor="top",
            font=dict(family="Arial, sans-serif", size=16),
            itemwidth=30,
        ),
    )
    
    fig.update_layout(
        yaxis=dict(
            ticksuffix="%",
        ),
    )

    return fig

def sankey_chart():
    year_start = df["year"].iloc[0]
    year_end = df["year"].iloc[-1]

    values_start = {c: df.loc[df["year"] == year_start, c].iloc[0] for c in countries}
    values_end = {c: df.loc[df["year"] == year_end, c].iloc[0] for c in countries}

    gap = 1.0

    left_order = sorted(countries, key=lambda c: values_start[c], reverse=True)
    right_order = sorted(countries, key=lambda c: values_end[c], reverse=True)

    left_positions = {}
    y = 0
    for c in left_order:
        left_positions[c] = {"top": y, "bottom": y + values_start[c]}
        y += values_start[c] + gap

    right_positions = {}
    y = 0
    for c in right_order:
        right_positions[c] = {"top": y, "bottom": y + values_end[c]}
        y += values_end[c] + gap

    fig = go.Figure()

    draw_order = sorted(countries, key=lambda c: values_start[c])

    for c in draw_order:
        lt = left_positions[c]["top"]
        lb = left_positions[c]["bottom"]
        rt = right_positions[c]["top"]
        rb = right_positions[c]["bottom"]

        x = np.linspace(0, 1, 300)
        t = (1 - np.cos(x * np.pi)) / 2

        y_top = lt + (rt - lt) * t
        y_bottom = lb + (rb - lb) * t

        fig.add_trace(go.Scatter(
            x=np.concatenate([x, x[::-1]]),
            y=np.concatenate([y_top, y_bottom[::-1]]),
            fill="toself",
            fillcolor=color_map[c]["fill"],
            line=dict(width=0, color="rgba(0,0,0,0)"),
            mode="lines",
            name=c,
            showlegend=False,
            hoverinfo="skip",
        ))

        mid_y = (rt + rb) / 2
        fig.add_annotation(
            x=0.8, y=mid_y,
            text=f"<b>{c}</b>",
            showarrow=False,
            font=dict(size=20, color="white"),
        )

        fig.add_annotation(
            x=-0.08, y=(lt + lb) / 2,
            text=f"<b>{values_start[c]}</b>",
            showarrow=False,
            font=dict(size=16, color="gray"),
            xanchor="right",
        )

        fig.add_annotation(
            x=1.08, y=(rt + rb) / 2,
            text=f"<b>{values_end[c]}</b>",
            showarrow=False,
            font=dict(size=16, color="gray"),
            xanchor="left",
        )

    y_max = max(
        max(p["bottom"] for p in left_positions.values()),
        max(p["bottom"] for p in right_positions.values()),
    )

    for xval in [0, 1]:
        fig.add_shape(
            type="line",
            x0=xval, x1=xval,
            y0=-1.5, y1=y_max + 1,
            line=dict(color="lightgray", width=1),
        )

    fig.add_annotation(x=0, y=-2.5, text=f"<b>{year_start}</b>", showarrow=False, font=dict(size=22, color="gray"))
    fig.add_annotation(x=1, y=-2.5, text=f"<b>{year_end}</b>", showarrow=False, font=dict(size=22, color="gray"))

    fig.update_layout(
        width=500,
        height=700,
        plot_bgcolor="white",
        paper_bgcolor="white",
        xaxis=dict(visible=False, range=[-0.2, 1.2]),
        yaxis=dict(visible=False, autorange="reversed"),
        margin=dict(l=60, r=60, t=30, b=60),
    )
    
    fig.update_layout(
        title="Changes per Country (2004-2022)"
    )

    return fig

def dumbell_chart():
    year_colors = {
        2004: "#1e2a4a",
        2022: "#e8513a",
    }
    
    year_start = df["year"].iloc[0]
    year_end = df["year"].iloc[-1]

    values_start = {c: df.loc[df["year"] == year_start, c].iloc[0] for c in countries}
    values_end = {c: df.loc[df["year"] == year_end, c].iloc[0] for c in countries}

    fig = go.Figure()
    
    for country in countries:
        fig.add_trace(go.Scatter(
            y=[values_start[country], values_end[country]],
            x=[country, country],
            mode="lines",
            line=dict(color="gray", width=3),
            showlegend=False
        ))
        
        fig.add_trace(go.Scatter(
            y=[values_start[country]],
            x=[country],
            mode="markers",
            marker=dict(
                size=16,
                color=year_colors[2004],
                line=dict(width=1, color="white")
            ),
            showlegend=False
        ))
        
        fig.add_trace(go.Scatter(
            y=[values_end[country]],
            x=[country],
            mode="markers",
            marker=dict(
                size=16,
                color=year_colors[2022],
                line=dict(width=1, color="white")
            ),
            showlegend=False
        ))

    for year, color in year_colors.items():
        fig.add_trace(go.Scatter(
            x=[None],
            y=[None],
            mode="markers",
            marker=dict(size=10, color=color),
            name=str(year),
            showlegend=True,
        ))
    
    fig.update_layout(
        title="Changes per Country (2004-2022)"
    )
        
    return fig

def slope_chart():
    
    year_start = df["year"].iloc[0]
    year_end = df["year"].iloc[-1]

    values_start = {c: df.loc[df["year"] == year_start, c].iloc[0] for c in countries}
    values_end = {c: df.loc[df["year"] == year_end, c].iloc[0] for c in countries}

    fig = go.Figure()
    
    for country in countries:
        fig.add_trace(go.Scatter(
            y=[values_start[country], values_end[country]],
            x=[year_start, year_end],
            mode="lines+markers",
            line=dict(color=color_map[country]["base"], width=3),
            marker=dict(
                size=16,
                color=color_map[country]["base"],
                line=dict(width=1, color="white")
            ),
            name=country,
            showlegend=True,
        ))
    
    fig.update_layout(
        title="Changes per Country (2004-2022)"
    )
        
    return fig
        
CHARTS = {
    "Area Chart": area_chart,
    "Change Scatter Chart": change_scatter_chart,
    "Sankey Chart": sankey_chart,
    "Dumbell Chart": dumbell_chart,
    "Slope Chart": slope_chart
}

def update_plot(chart_name):
    return CHARTS[chart_name]()

with gr.Blocks() as app:
    gr.Markdown("# 5 Plots Recreation")
    tabs = gr.Radio(
        choices=list(CHARTS.keys()),
        value="Area Chart",
        label="Select Chart",
        interactive=True,
    )
    plot = gr.Plot(value=area_chart(), container=True)

    tabs.change(fn=update_plot, inputs=tabs, outputs=plot)

app.launch()