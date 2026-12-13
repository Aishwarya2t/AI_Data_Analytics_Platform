import streamlit as st
import pandas as pd
import plotly.express as px
import io
import os

# --------------------------------
# 1. PAGE SETTINGS
# --------------------------------

st.set_page_config(
    page_title="AI Smart Data Analyst",
    page_icon="📊",
    layout="wide"
)

st.title("📊 AI Smart Data Analytics Platform")
st.write("Welcome to your Smart Data Analytics Platform!")

# AUTO SAVE DATASET FOLDER

os.makedirs("saved_data", exist_ok=True)

SAVED_FILE = "saved_data/last_uploaded_file.csv"

# Sample Sales Chart

data = {
    "Category": ["Electronics", "Clothing", "Food", "Furniture"],
    "Sales": [25000, 15000, 10000, 20000]
}

df = pd.DataFrame(data)

st.subheader("Sales by Category")

fig = px.bar(
    df,
    x="Category",
    y="Sales",
    title="Category-wise Sales"
)

st.plotly_chart(fig, use_container_width=True)

# --------------------------------
# 2. DATASET UPLOAD
# --------------------------------

if "upload_version" not in st.session_state:
    st.session_state.upload_version = 0


def clear_dataset():
    st.session_state.upload_version += 1
    st.session_state.pop("source_file", None)
    st.session_state.pop("cleaned_df", None)


st.button(
    "🔄 Clear / Change Dataset",
    on_click=clear_dataset
)

st.subheader("📂 Upload Your Dataset")

uploaded_file = st.file_uploader(
    "Choose an Excel or CSV file",
    type=["csv", "xlsx"],
    key=f"dataset_uploader_{st.session_state.upload_version}"
)

# --------------------------------
# 3. DATASET PROCESSING
# --------------------------------

if uploaded_file is not None or os.path.exists(SAVED_FILE):

    try:

        if uploaded_file is not None:

            if uploaded_file.name.endswith(".csv"):
                df = pd.read_csv(uploaded_file)
            else:
                df = pd.read_excel(uploaded_file)

            df.to_csv(SAVED_FILE, index=False)

            st.success("File uploaded successfully!")

            file_signature = (
                uploaded_file.name,
                uploaded_file.size
            )

        else:

            df = pd.read_csv(SAVED_FILE)

            file_signature = (
                "saved_dataset",
                os.path.getmtime(SAVED_FILE)
            )

        # Initialize Cleaned Dataset

        if st.session_state.get("source_file") != file_signature:

            st.session_state.source_file = file_signature
            st.session_state.cleaned_df = df.copy()

        cleaned_df = st.session_state.cleaned_df

        # Original Dataset Information

        original_rows = len(df)
        original_missing = df.isnull().sum().sum()
        original_duplicates = df.duplicated().sum()

        # --------------------------------
        # 4. ORIGINAL DATASET PREVIEW
        # --------------------------------

        st.subheader("📋 Dataset Preview")

        st.dataframe(
            df.head(),
            use_container_width=True
        )

        # --------------------------------
        # 5. DATA QUALITY CHECK
        # --------------------------------

        st.subheader("🔍 Data Quality Check")

        st.write("Missing Values in Each Column")

        st.dataframe(df.isnull().sum())

        st.subheader("🔎 Duplicate Rows Check")

        st.write(
            "Total Duplicate Rows:",
            original_duplicates
        )

        # Data Types Information

        st.subheader("📋 Data Types Information")

        data_types = pd.DataFrame({
            "Column Name": df.columns,
            "Data Type": df.dtypes.astype(str).values
        })

        st.dataframe(
            data_types,
            use_container_width=True
        )

        # --------------------------------
        # 6. MISSING VALUES CLEANING
        # --------------------------------

        st.subheader("🧹 Missing Values Cleaning")

        cleaning_method = st.selectbox(
            "Choose a method to fill missing values",
            ["Mean", "Median", "Mode"]
        )

        if st.button("Clean Missing Values"):

            for column in cleaned_df.columns:

                if cleaned_df[column].isnull().any():

                    if pd.api.types.is_numeric_dtype(
                        cleaned_df[column]
                    ):

                        if cleaning_method == "Mean":

                            fill_value = cleaned_df[column].mean()

                        elif cleaning_method == "Median":

                            fill_value = cleaned_df[column].median()

                        else:

                            mode_value = cleaned_df[column].mode()
                            fill_value = (
                                mode_value.iloc[0]
                                if not mode_value.empty else None
                            )

                    else:

                        mode_value = cleaned_df[column].mode()

                        fill_value = (
                            mode_value.iloc[0]
                            if not mode_value.empty else None
                        )

                    if fill_value is not None:
                        cleaned_df[column] = (
                            cleaned_df[column].fillna(fill_value)
                        )

            st.session_state.cleaned_df = cleaned_df

            st.success("Missing Values Cleaned Successfully!")

        # --------------------------------
        # 7. REMOVE DUPLICATES
        # --------------------------------

        st.subheader("🧹 Remove Duplicate Rows")

        st.write(
            "Duplicate Rows Found:",
            cleaned_df.duplicated().sum()
        )

        if st.button("Remove Duplicates"):

            cleaned_df = cleaned_df.drop_duplicates()

            st.session_state.cleaned_df = cleaned_df

            st.success("Duplicate Rows Removed Successfully!")

        # --------------------------------
        # 8. DATA TYPE CORRECTION
        # --------------------------------

        st.subheader("🔧 Data Type Correction")

        selected_column = st.selectbox(
            "Select Column",
            cleaned_df.columns,
            key="datatype_column"
        )

        selected_type = st.selectbox(
            "Choose Data Type",
            ["String", "Integer", "Float", "Date"],
            key="datatype_type"
        )

        if st.button("Convert Data Type"):

            try:

                if selected_type == "String":

                    cleaned_df[selected_column] = (
                        cleaned_df[selected_column].astype(str)
                    )

                elif selected_type == "Integer":

                    cleaned_df[selected_column] = pd.to_numeric(
                        cleaned_df[selected_column],
                        errors="coerce"
                    ).astype("Int64")

                elif selected_type == "Float":

                    cleaned_df[selected_column] = pd.to_numeric(
                        cleaned_df[selected_column],
                        errors="coerce"
                    )

                elif selected_type == "Date":

                    cleaned_df[selected_column] = pd.to_datetime(
                        cleaned_df[selected_column],
                        errors="coerce"
                    )

                st.session_state.cleaned_df = cleaned_df

                st.success("Data Type Converted Successfully!")


            except Exception as e:

                st.error(f"Conversion Error: {e}")

        # --------------------------------
        # 9. DATA PROFILING
        # --------------------------------

        st.subheader("📊 Data Profiling")

        total_rows = len(cleaned_df)
        total_columns = len(cleaned_df.columns)

        numerical_columns = cleaned_df.select_dtypes(
            include="number"
        ).columns.tolist()

        text_columns = cleaned_df.select_dtypes(
            include=["object", "string"]
        ).columns.tolist()

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Rows", total_rows)

        col2.metric("Total Columns", total_columns)

        col3.metric(
            "Numerical Columns",
            len(numerical_columns)
        )

        col4, col5 = st.columns(2)

        col4.metric(
            "Text Columns",
            len(text_columns)
        )

        memory_usage = (
            cleaned_df.memory_usage(deep=True).sum() / 1024
        )

        col5.metric(
            "Memory Usage",
            f"{memory_usage:.2f} KB"
        )

        st.write("Numerical Column Names:", numerical_columns)

        st.write("Text Column Names:", text_columns)

        # --------------------------------
        # 10. UNIQUE VALUES ANALYSIS
        # --------------------------------

        st.subheader("🔍 Unique Values Analysis")

        unique_data = pd.DataFrame({
            "Column Name": cleaned_df.columns,
            "Unique Values": [
                cleaned_df[column].nunique()
                for column in cleaned_df.columns
            ]
        })

        st.dataframe(
            unique_data,
            use_container_width=True
        )

        # --------------------------------
        # 11. STATISTICAL SUMMARY
        # --------------------------------

        st.subheader("📈 Statistical Summary")

        if len(numerical_columns) > 0:

            summary = cleaned_df[numerical_columns].describe()

            st.dataframe(
                summary,
                use_container_width=True
            )

        else:

            st.info("No numerical columns available.")

        # --------------------------------
        # 12. MISSING VALUES PERCENTAGE
        # --------------------------------

        st.subheader("📉 Missing Values Percentage")

        missing_data = pd.DataFrame({
            "Column Name": cleaned_df.columns,
            "Missing Values": cleaned_df.isnull().sum().values,
            "Missing Percentage": (
                cleaned_df.isnull().mean().values * 100
            ).round(2)
        })

        st.dataframe(
            missing_data,
            use_container_width=True
        )

        # --------------------------------
        # 13. CORRELATION ANALYSIS
        # --------------------------------

        st.subheader("🔗 Correlation Analysis")

        if len(numerical_columns) >= 2:

            correlation = cleaned_df[
                numerical_columns
            ].corr()

            fig = px.imshow(
                correlation,
                text_auto=True,
                color_continuous_scale="RdBu_r",
                title="Column Correlation Heatmap"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:

            st.info(
                "At least two numerical columns are required."
            )

        # --------------------------------
        # 14. AUTOMATIC DATA VISUALIZATION
        # --------------------------------

        st.subheader("📊 Automatic Data Visualization")

        if len(cleaned_df.columns) > 0 and len(numerical_columns) > 0:

            chart_type = st.selectbox(
                "Select Chart Type",
                [
                    "Bar Chart",
                    "Line Chart",
                    "Pie Chart",
                    "Scatter Plot"
                ]
            )

            all_columns = cleaned_df.columns.tolist()

            x_column = st.selectbox(
                "Select X-Axis Column",
                all_columns,
                key="chart_x"
            )

            y_column = st.selectbox(
                "Select Y-Axis Column",
                numerical_columns,
                key="chart_y"
            )

            if st.button("Generate Chart"):

                if chart_type == "Bar Chart":

                    fig = px.bar(
                        cleaned_df,
                        x=x_column,
                        y=y_column,
                        title=f"{y_column} by {x_column}"
                    )

                elif chart_type == "Line Chart":

                    fig = px.line(
                        cleaned_df,
                        x=x_column,
                        y=y_column,
                        title=f"{y_column} Trend"
                    )

                elif chart_type == "Pie Chart":

                    fig = px.pie(
                        cleaned_df,
                        names=x_column,
                        values=y_column,
                        title=f"{y_column} Distribution"
                    )

                elif chart_type == "Scatter Plot":

                    fig = px.scatter(
                        cleaned_df,
                        x=x_column,
                        y=y_column,
                        title=f"{x_column} vs {y_column}"
                    )

                # Chart Styling

                fig.update_layout(
                    template="plotly_white",
                    title_x=0.5,
                    font=dict(size=14),
                    height=500
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

        else:

            st.info(
                "At least one numerical column is required for charts."
            )

        # --------------------------------
        # 15. FINAL CLEANED DATASET
        # --------------------------------

        st.subheader("✨ Final Cleaned Dataset")

        st.dataframe(
            cleaned_df,
            use_container_width=True
        )

        # --------------------------------
        # 16. DOWNLOAD CLEANED DATASET
        # --------------------------------

        st.subheader("📥 Download Cleaned Dataset")

        csv_file = cleaned_df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="Download CSV",
            data=csv_file,
            file_name="cleaned_data.csv",
            mime="text/csv"
        )

        output = io.BytesIO()

        with pd.ExcelWriter(
            output,
            engine="openpyxl"
        ) as writer:

            cleaned_df.to_excel(
                writer,
                index=False
            )

        st.download_button(
            label="Download Excel",
            data=output.getvalue(),
            file_name="cleaned_data.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

        # --------------------------------
        # 17. DATA CLEANING SUMMARY
        # --------------------------------

        st.subheader("📊 Data Cleaning Summary")

        col1, col2 = st.columns(2)

        col1.metric(
            "Original Rows",
            original_rows
        )

        col2.metric(
            "Cleaned Rows",
            len(cleaned_df)
        )

        col3, col4 = st.columns(2)

        col3.metric(
            "Missing Values Before",
            original_missing
        )

        col4.metric(
            "Missing Values After",
            cleaned_df.isnull().sum().sum()
        )

        st.metric(
            "Original Duplicate Rows",
            original_duplicates
        )

        st.metric(
            "Duplicate Rows Remaining",
            cleaned_df.duplicated().sum()
        )
# SAVE UPDATED DATASET
        st.session_state.cleaned_df.to_csv(
            SAVED_FILE,
            index=False
        )
    except Exception as e:
       

        st.error(f"Error processing file: {e}")

        # DATA MODELING
st.header("🧩 AI Data Modeling")
st.write("Automatically identify Fact and Dimension columns.")

if uploaded_file is not None:

    st.subheader("📊 Column Analysis")

    modeling_df = st.session_state.cleaned_df

    fact_columns = []
    dimension_columns = []

    for column in modeling_df.columns:

        if pd.api.types.is_numeric_dtype(modeling_df[column]):
            fact_columns.append(column)
        else:
            dimension_columns.append(column)

    st.write("🔢 Possible Fact Columns")
    st.write(fact_columns)

    st.write("📂 Possible Dimension Columns")
    st.write(dimension_columns)

    # STAR SCHEMA GENERATOR

st.header("⭐ AI Star Schema Generator")
st.write("Create a Star Schema from your dataset.")

if uploaded_file is not None:

    schema_df = st.session_state.cleaned_df

    st.subheader("📋 Select Fact Table Columns")

    numeric_columns = schema_df.select_dtypes(include="number").columns.tolist()

    fact_columns = st.multiselect(
        "Select numerical columns for Fact Table",
        numeric_columns
    )

    st.subheader("📂 Select Dimension Columns")

    dimension_columns = st.multiselect(
        "Select columns for Dimension Tables",
        schema_df.columns.tolist()
    )

    if st.button("Generate Star Schema"):

        if fact_columns and dimension_columns:

            st.success("Star Schema Generated Successfully!")

            st.write("⭐ Fact Table")
            st.write(fact_columns)

            st.write("📂 Dimension Tables")
            st.write(dimension_columns)

        else:
            st.warning("Please select Fact and Dimension columns.")

            # STAR SCHEMA VISUAL DIAGRAM

st.subheader("⭐ Star Schema Relationship Diagram")

if uploaded_file is not None:

    import plotly.graph_objects as go

    fig = go.Figure()

    # Connecting Lines
    fig.add_shape(type="line", x0=0, y0=0, x1=-2, y1=2,
                  line=dict(color="blue", width=3))

    fig.add_shape(type="line", x0=0, y0=0, x1=2, y1=2,
                  line=dict(color="blue", width=3))

    # Dimension Tables
    fig.add_annotation(x=-2, y=2, text="CATEGORY<br>Dimension Table",
                       showarrow=False, bgcolor="lightblue",
                       bordercolor="blue", borderwidth=2,
                       borderpad=15)

    fig.add_annotation(x=2, y=2, text="CITY<br>Dimension Table",
                       showarrow=False, bgcolor="lightblue",
                       bordercolor="blue", borderwidth=2,
                       borderpad=15)

    # Fact Table
    fig.add_annotation(x=0, y=0, text="FACT SALES<br>Sales<br>Quantity",
                       showarrow=False, bgcolor="lightgreen",
                       bordercolor="green", borderwidth=3,
                       borderpad=20)

    fig.update_layout(
        title="AI Star Schema Model",
        showlegend=False,
        xaxis=dict(visible=False, range=[-3, 3]),
        yaxis=dict(visible=False, range=[-1, 3]),
        height=500
    )

    st.plotly_chart(fig, use_container_width=True)

    # PRIMARY KEY DETECTION

st.header("🔑 Primary Key Detection")
st.write("Identify unique ID columns in your dataset.")

if uploaded_file is not None:

    pk_df = st.session_state.cleaned_df

    st.subheader("🔍 Checking Unique Columns")

    primary_key_candidates = []

    for column in pk_df.columns:

        if pk_df[column].is_unique and pk_df[column].notna().all():
            primary_key_candidates.append(column)

    if primary_key_candidates:
        st.success("Possible Primary Key Columns Found!")
        st.write(primary_key_candidates)
    else:
        st.warning("No unique Primary Key column found.")

    st.subheader("📊 Column-wise Key Analysis")

    key_analysis = pd.DataFrame({
        "Column Name": pk_df.columns,
        "Unique Values": [pk_df[col].nunique() for col in pk_df.columns],
        "Duplicate Values": [pk_df[col].duplicated().sum() for col in pk_df.columns],
        "Missing Values": [pk_df[col].isnull().sum() for col in pk_df.columns]
    })

    st.dataframe(key_analysis, use_container_width=True)

    # FOREIGN KEY DETECTION

st.header("🔗 Foreign Key Detection")
st.write("Identify possible relationships between multiple tables.")

if uploaded_file is not None:

    fk_df = st.session_state.cleaned_df

    st.subheader("🔍 Possible Foreign Key Columns")

    foreign_key_candidates = []

    for column in fk_df.columns:

        if "id" in column.lower():
            foreign_key_candidates.append(column)

    if foreign_key_candidates:
        st.info("Possible ID Columns Found:")
        st.write(foreign_key_candidates)
    else:
        st.warning("No ID columns found.")

    st.write("Foreign Key detection across multiple tables will be added next.")
    