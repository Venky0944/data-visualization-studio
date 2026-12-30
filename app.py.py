import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np
@st.cache_data
def load_data(uploaded_file):
    return pd.read_csv(uploaded_file)

st.set_page_config(
    page_title="Data Visualization Studio",
    page_icon="📊",
    layout="wide"
)
st.markdown("""
<style>
[data-testid="stColorPicker"] button {
    width: 24px !important;
    height: 24px !important;
    min-width: 24px !important;
    min-height: 24px !important;
    padding: 0 !important;
}
[data-testid="stColorPicker"] label p {
    font-size: 12px !important;
}
[data-testid="stColorPicker"] {
    gap: 2px !important;
}
</style>
""", unsafe_allow_html=True)
st.markdown("""
<style>

/* Dashboard background */
.stApp {
    background: #f0f5fa;
    color: #172554;
}

/* Main heading */
.stApp h1 {
    background: linear-gradient(90deg, #2563eb, #0d9488);
    color: white !important;
    padding: 24px;
    border-radius: 15px;
    text-align: center;
}

/* Section headings */
.stApp h2, .stApp h3 {
    color: #1d4ed8;
    font-weight: 700;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #dbeafe;
    border-right: 2px solid #93c5fd;
}

/* KPI cards */
[data-testid="stMetric"] {
    background: white;
    padding: 20px;
    border-radius: 15px;
    border-left: 5px solid #0d9488;
    box-shadow: 0 4px 12px rgba(0,0,0,0.08);
}

/* KPI values */
[data-testid="stMetricValue"] {
    color: #2563eb;
    font-weight: 700;
}

/* Buttons */
.stButton button,
.stDownloadButton button {
    background: linear-gradient(90deg, #2563eb, #0d9488);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 600;
}

/* Charts */
[data-testid="stPlotlyChart"] {
    background: white;
    padding: 15px;
    border-radius: 15px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.08);
}

</style>
""", unsafe_allow_html=True)

st.title("📊 Data Visualization Studio")
st.markdown("Transform your data into interactive visual insights.")

st.sidebar.header("Dashboard Controls")

uploaded_file = st.sidebar.file_uploader(
    "Upload Cleaned CSV Dataset",
    type=["csv"]
)
def generate_pdf(fig, df, chart_type=None, x_axis=None, y_axis=None):
    from io import BytesIO
    from datetime import datetime
    from reportlab.pdfgen import canvas
    from reportlab.lib.utils import ImageReader

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer)

    pdf.setFont("Helvetica-Bold", 20)
    pdf.drawString(40, 800, "Data Visualization Report")

    pdf.setFont("Helvetica", 12)
    pdf.drawString(40, 770, f"Date: {datetime.now():%d-%m-%Y}")
    pdf.drawString(40, 755, f"Chart Type: {chart_type}")
    pdf.drawString(40, 745, f"X-Axis: {x_axis}")
    pdf.drawString(40, 735, f"Y-Axis: {y_axis}")
    fig.update_layout(template="plotly_white")
    chart = BytesIO(fig.to_image(format="png"))
    pdf.drawImage(ImageReader(chart), 40, 350,
                  width=510, height=380,
                  preserveAspectRatio=True)

    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(40, 310, "Data Summary")

    pdf.setFont("Helvetica", 12)
    pdf.drawString(40, 280, f"Total Records: {len(df)}")
    pdf.drawString(40, 255, f"Total Columns: {len(df.columns)}")
    pdf.drawString(40, 230, f"Missing Values: {df.isna().sum().sum()}")
    pdf.drawString(40, 205, f"Duplicate Records: {df.duplicated().sum()}")

    pdf.save()
    return buffer.getvalue()
if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
    st.subheader("Create Calculated Column")

    calc_cols = df.select_dtypes(include="number").columns.tolist()

    if calc_cols:
        with st.expander("Calculated Column Builder"):
            col1 = st.selectbox("First Column", calc_cols)
            operation = st.selectbox(
                "Select Operation",
                ["Addition", "Subtraction",
                 "Multiplication", "Division"]
            )
            col2 = st.selectbox("Second Column", calc_cols)
            new_name = st.text_input("New Column Name")

            if st.checkbox("Enable Calculated Column"):
                if not new_name.strip():
                    st.warning("Enter a column name")
                elif new_name in df.columns:
                    st.warning("Column name already exists")
                else:
                    if operation == "Addition":
                        df[new_name] = df[col1] + df[col2]
                    elif operation == "Subtraction":
                        df[new_name] = df[col1] - df[col2]
                    elif operation == "Multiplication":
                        df[new_name] = df[col1] * df[col2]
                    elif operation == "Division":
                        df[new_name] = df[col1] / df[col2].replace(0, np.nan)

                    st.success(f"{new_name} created successfully!")
    st.sidebar.divider()
    st.sidebar.header("🎛️ Row Selection")

    selection_mode = st.sidebar.radio(
        "Selection Mode",
        ["Select All", "Custom Selection"]
    )

    if selection_mode == "Custom Selection":

        row_input = st.sidebar.text_input(
            "Enter Row Numbers",
            value="1-100",
            placeholder="1-100, 150, 200-250"
        )

        try:
            rows = set()

            for item in row_input.split(","):
                item = item.strip()

                if "-" in item:
                    start, end = map(int, item.split("-"))

                    if not 1 <= start <= end <= len(df):
                        raise ValueError()

                    rows.update(range(start, end + 1))
                else:
                    number = int(item)

                    if not 1 <= number <= len(df):
                        raise ValueError()

                    rows.add(number)

            df = df.iloc[[i - 1 for i in sorted(rows)]]

        except ValueError:
            st.error("Please enter valid row numbers.")
            st.stop()

    st.sidebar.caption(f"Selected Records: {len(df):,}")

    st.success("Dataset uploaded successfully!")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Records", len(df))
    col2.metric("Total Columns", len(df.columns))
    col3.metric("Missing Values", int(df.isnull().sum().sum()))
    col4.metric("Duplicate Rows", int(df.duplicated().sum()))
    st.subheader("KPI Cards")

    kpi_df = df.copy()
    filter_cols = st.multiselect(
        "Select KPI Filter Columns",
        df.columns.tolist()
    )

    for col in filter_cols:
        options = df[col].dropna().unique().tolist()

        mode = st.radio(
            f"Filter Mode - {col}",
            ["All", "Custom"],
            horizontal=True,
            key=f"kpi_mode_{col}"
        )

        if mode == "Custom":
            selected = st.multiselect(
                f"Select {col} Values",
                options,
                key=f"kpi_values_{col}"
            )

            kpi_df = kpi_df[kpi_df[col].isin(selected)]

    st.write(f"Matching Records: {len(kpi_df)}")

    if kpi_df.empty:
        st.warning("No matching records found")
    numeric_cols = df.select_dtypes(
        include="number"
    ).columns.tolist()

    if numeric_cols and not kpi_df.empty:
        kpi_col = st.selectbox(
            "Select KPI Column",
            numeric_cols,
            index=None,
            placeholder="Choose options"
        )

        metrics = st.multiselect(
            "Select KPI Metrics",
            ["Total", "Average", "Maximum", "Minimum",
             "Count", "Median", "Standard Deviation"],
            default=[],
            placeholder="Choose options"
        )

        if kpi_col is not None and metrics:
            values = {
                "Total": kpi_df[kpi_col].sum(),
                "Average": kpi_df[kpi_col].mean(),
                "Maximum": kpi_df[kpi_col].max(),
                "Minimum": kpi_df[kpi_col].min(),
                "Count": kpi_df[kpi_col].count(),
                "Median": kpi_df[kpi_col].median(),
                "Standard Deviation": kpi_df[kpi_col].std()
            }

            for i in range(0, len(metrics), 4):
                cols = st.columns(len(metrics[i:i+4]))

                for card, metric in zip(cols, metrics[i:i+4]):
                    card.metric(metric, f"{values[metric]:,.2f}")
    st.download_button(
        "Download Filtered Data (CSV)",
        kpi_df.to_csv(index=False).encode("utf-8"),
        "filtered_data.csv",
        "text/csv",
        key="kpi_csv_download"
    )
    st.divider()
    st.subheader("Dataset Preview")
    st.dataframe(df, use_container_width=True)
    st.divider()
    st.subheader("📈 Interactive Chart Builder")

    chart_type = st.sidebar.selectbox(
        "Select Chart Type",
        [
            "Bar Chart",
            "Line Chart",
            "Pie Chart",
            "Scatter Plot",
            "Histogram",
            "Box Plot",
            "Horizontal Bar",
            "Area Chart",
            "Donut Chart",
            "Treemap",
            "Heatmap",
            "Violin Plot",
            "Funnel Chart"
        ],
        index=None,
    )

    columns = df.columns.tolist()
    numeric_columns = df.select_dtypes(include="number").columns.tolist()

    x_axis = st.sidebar.selectbox("Select X-Axis", columns)

    fig = None

    if chart_type is None or x_axis is None:
        st.info("Select Chart Type and X-axis")
    elif chart_type == "Histogram":
        fig = px.histogram(df, x=x_axis)

    elif not numeric_columns:
        st.warning("No numeric columns available.")

    else:
        y_axis = st.sidebar.selectbox(
            "Select Y-Axis", numeric_columns,
            index=None
        )

        aggregation = st.sidebar.selectbox(
        "Aggregation",
            [
                "sum",
                "mean",
                "count",
                "median",
                "min",
                "max",
                "nunique",
                "std",
                "var",
                "prod"
            ]
        )
        

        if y_axis is None:
            st.info("Select Y-axis")
        else:
            chart_data = (
                df.groupby(x_axis, as_index=False)[y_axis]
                .agg(aggregation)
            ) if x_axis != y_axis else df

            if chart_type == "Bar Chart":
                fig = px.bar(
                    chart_data, x=x_axis, y=y_axis,
                    color=x_axis
                )

            elif chart_type == "Line Chart":
                fig = px.line(
                    chart_data.sort_values(x_axis),
                    x=x_axis, y=y_axis, markers=True
                )

            elif chart_type == "Pie Chart":
                if (chart_data[y_axis] < 0).any():
                    st.warning("Pie charts require non-negative values.")
                else:
                    fig = px.pie(
                        chart_data, names=x_axis, values=y_axis
                    )

            elif chart_type == "Scatter Plot":
                fig = px.scatter(df, x=x_axis, y=y_axis)

            elif chart_type == "Box Plot":
                fig = px.box(df, x=x_axis, y=y_axis)
            elif chart_type == "Horizontal Bar":
                fig = px.bar(
                    chart_data, x=y_axis, y=x_axis,
                    orientation="h", color=x_axis
                )

            elif chart_type == "Area Chart":
                fig = px.area(
                    chart_data.sort_values(x_axis),
                    x=x_axis, y=y_axis
                )

            elif chart_type == "Donut Chart":
                if (chart_data[y_axis] < 0).any():
                    st.warning("Donut charts require non-negative values.")
                else:
                    fig = px.pie(
                        chart_data, names=x_axis,
                        values=y_axis, hole=0.5
                    )

            elif chart_type == "Treemap":
                if (chart_data[y_axis] < 0).any():
                    st.warning("Treemap requires non-negative values.")
                else:
                    fig = px.treemap(
                        chart_data, path=[x_axis],
                        values=y_axis
                    )

            elif chart_type == "Heatmap":
                fig = px.imshow(
                    df[numeric_columns].corr(),
                    text_auto=True,
                    color_continuous_scale="RdBu_r",
                    zmin=-1, zmax=1
                )

            elif chart_type == "Violin Plot":
                fig = px.violin(
                    df, x=x_axis, y=y_axis,
                    box=True, points="all"
                )

            elif chart_type == "Funnel Chart":
                fig = px.funnel(
                    chart_data, x=y_axis, y=x_axis
                )

    if fig is not None:
        fig.update_layout(
            template="plotly_white",
            height=500,
            title=f"{y_axis} by {x_axis}",
        )

        fig.update_layout(
            colorway=px.colors.qualitative.Plotly
        )
        st.plotly_chart(fig, use_container_width=True)

        if st.button("Generate PDF Report"):
            try:
                pdf_data = generate_pdf(fig, df, chart_type, x_axis, y_axis)

                st.download_button(
                    label="Download PDF Report",
                    data=pdf_data,
                    file_name="chart_report.pdf",
                    mime="application/pdf"
                )
            except Exception as e:
                st.error(str(e))

        st.divider()
        st.subheader("📊 Multiple Charts Dashboard")

    dashboard_mode = st.checkbox(
        "Enable Dashboard Mode"
    )

    if dashboard_mode:

        chart_count = st.number_input(
        "Number of Charts",
            min_value=1,
            value=4,
            step=1
        )

        dashboard_figures = []
        for i in range(0, chart_count, 2):

            dashboard_cols = st.columns(min(2, chart_count - i))

            for j, panel in enumerate(dashboard_cols):

                chart_id = i + j

                with panel:

                    st.markdown(f"### Chart {chart_id + 1}")

                    dash_type = st.selectbox(
                        "Chart Type",
                        [
                            "Bar Chart",
                            "Line Chart",
                            "Pie Chart",
                            "Scatter Plot",
                            "Donut Chart",
                            "Area Chart",
                            "Histogram",
                            "Box Plot"
                        ],
                        index=None,
                        key=f"dashboard_type_v2_{chart_id}"
                    )
                    dash_x = st.selectbox(
                        "X-axis",
                        df.columns.tolist(),
                        index=None,
                        key=f"dash_x_{chart_id}"
                    )

                    dash_y = st.selectbox(
                        "Y-axis",
                        numeric_columns,
                        index=None,
                        key=f"dash_y_{chart_id}"
                    )

                    dash_agg = st.selectbox(
                        "Aggregation",
                        ["Sum", "Average", "Count", "Min", "Max"],
                        key=f"dash_agg_{chart_id}"
                    )
                    with st.expander("Chart Customization"):
                        dash_title = st.text_input(
                            "Chart Title",
                            value=f"Chart {chart_id + 1}",
                            key=f"title_{chart_id}"
                        )

                        dash_color = st.color_picker(
                            "Chart Color",
                            "#3498DB",
                            key=f"color_{chart_id}"
                        )

                        dash_height = st.slider(
                            "Chart Height",
                            250, 800, 400,
                            key=f"height_{chart_id}"
                        )

                        dash_legend = st.checkbox(
                            "Show Legend",
                            value=True,
                            key=f"legend_{chart_id}"
                        )
                    if dash_type is None or dash_x is None or dash_y is None:
                        st.info("Select Chart Type, X-axis and Y-axis")
                        continue
                    agg_map = {
                        "Sum": "sum",
                        "Average": "mean",
                        "Count": "count",
                        "Min": "min",
                        "Max": "max"
                    }

                    dash_data = df.groupby(dash_x)[dash_y].agg(
                        agg_map[dash_agg]
                    ).reset_index(name="Value")

                    dash_fig = None

                    if dash_type == "Bar Chart":
                        dash_fig = px.bar(
                            dash_data, x=dash_x, y="Value"
                        )

                    elif dash_type == "Line Chart":
                        dash_fig = px.line(
                            dash_data, x=dash_x, y="Value",
                            markers=True
                        )

                    elif dash_type == "Pie Chart":
                        dash_fig = px.pie(
                            dash_data, names=dash_x,
                            values="Value"
                        )

                    elif dash_type == "Scatter Plot":
                        dash_fig = px.scatter(
                            df, x=dash_x, y=dash_y
                        )

                    elif dash_type == "Donut Chart":
                        dash_fig = px.pie(
                            dash_data, names=dash_x,
                            values="Value", hole=0.5
                        )

                    elif dash_type == "Area Chart":
                        dash_fig = px.area(
                            dash_data, x=dash_x, y="Value"
                        )

                    elif dash_type == "Histogram":
                        dash_fig = px.histogram(
                            df, x=dash_y
                        )

                    elif dash_type == "Box Plot":
                        dash_fig = px.box(
                            df, x=dash_x, y=dash_y
                        )

                    if dash_fig is not None:
                        dash_fig.update_layout(
                            title=dash_title,
                            height=dash_height,
                            showlegend=dash_legend
                        )

                        if dash_type not in ["Pie Chart", "Donut Chart"]:
                            dash_fig.update_traces(
                                marker_color=dash_color
                            )

                        if dash_type in ["Line Chart", "Area Chart"]:
                            dash_fig.update_traces(
                                line_color=dash_color
                            )

                        dash_fig.update_layout(
                            template="plotly_white",
                            colorway=px.colors.qualitative.Plotly
                        )

                        if dash_type in ["Bar Chart", "Pie Chart", "Donut Chart"]:
                            color_mode = st.selectbox(
                                "Apply to",
                                ["All", "Individual Colors"],
                                key=f"color_mode_{chart_id}"
                            )

                            for t, trace in enumerate(dash_fig.data):
                                if trace.type in ["bar", "pie"]:
                                    items = trace.labels if trace.type == "pie" else (
                                        trace.y if trace.orientation == "h" else trace.x
                                    )

                                    if color_mode == "All":
                                        selected_color = st.color_picker(
                                            "Select Color",
                                            "#636EFA",
                                            key=f"all_color_{chart_id}_{t}"
                                        )
                                        colors = [selected_color] * len(items)
                                    else:
                                        colors = []
                                        palette = px.colors.qualitative.Plotly

                                        for j, item in enumerate(items):
                                            color = st.color_picker(
                                                f"Color - {item}",
                                                palette[j % len(palette)],
                                                key=f"color_{chart_id}_{t}_{j}"
                                            )
                                            colors.append(color)

                                    if trace.type == "pie":
                                        trace.marker.colors = colors
                                    else:
                                        trace.marker.color = colors
                        dashboard_figures.append(dash_fig)
                        st.plotly_chart(
                            dash_fig,
                            use_container_width=True,
                            key=f"dash_fig_{chart_id}"
                        )

        if dashboard_figures:
            if st.button("Generate Dashboard PDF"):
                try:
                    from io import BytesIO
                    from reportlab.pdfgen import canvas
                    from reportlab.lib.utils import ImageReader

                    buffer = BytesIO()
                    pdf = canvas.Canvas(buffer)

                    for i, figure in enumerate(dashboard_figures, 1):
                        pdf.setFont("Helvetica-Bold", 20)
                        pdf.drawString(40, 800, "Dashboard Report")

                        pdf.setFont("Helvetica", 12)
                        pdf.drawString(40, 770, f"Chart {i}")

                        image = BytesIO(figure.to_image(format="png"))
                        pdf.drawImage(
                            ImageReader(image), 40, 330,
                            width=510, height=400,
                            preserveAspectRatio=True
                        )

                        pdf.drawString(40, 290, f"Total Records: {len(df)}")
                        pdf.drawString(40, 265, f"Total Columns: {len(df.columns)}")
                        pdf.showPage()

                    pdf.save()

                    st.download_button(
                        label="Download Dashboard PDF",
                        data=buffer.getvalue(),
                        file_name="dashboard_report.pdf",
                        mime="application/pdf"
                    )
                except Exception as e:
                    st.error(str(e))
else:
    st.info("Upload a cleaned CSV file to get started.")
