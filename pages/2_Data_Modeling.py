import streamlit as st
import pandas as pd
import plotly.graph_objects as go

# PAGE TITLE

st.title("🧩 AI Data Modeling Dashboard")
st.write("Analyze columns and create a Star Schema from your dataset.")

# CHECK DATASET

if "cleaned_df" not in st.session_state:

    st.warning("Please upload a dataset from the Home Dashboard first.")

    st.stop()

df = st.session_state.cleaned_df

# DATASET PREVIEW

st.header("📋 Dataset Preview")
st.dataframe(df.head(), use_container_width=True)

# COLUMN ANALYSIS

st.header("🔍 Fact and Dimension Analysis")

fact_columns = df.select_dtypes(include="number").columns.tolist()

dimension_columns = [
    col for col in df.columns
    if col not in fact_columns
]

col1, col2 = st.columns(2)

with col1:
    st.subheader("🔢 Possible Fact Columns")
    st.write(fact_columns)

with col2:
    st.subheader("📂 Possible Dimension Columns")
    st.write(dimension_columns)

# STAR SCHEMA GENERATOR

st.header("⭐ AI Star Schema Generator")

selected_facts = st.multiselect(
    "Select Fact Table Columns",
    fact_columns
)

selected_dimensions = st.multiselect(
    "Select Dimension Table Columns",
    df.columns.tolist()
)

if st.button("Generate Star Schema"):

    if selected_facts and selected_dimensions:

        st.success("Star Schema Generated Successfully!")

        st.subheader("⭐ Fact Table")
        st.write(selected_facts)

        st.subheader("📂 Dimension Tables")
        st.write(selected_dimensions)

        # STAR SCHEMA DIAGRAM

        fig = go.Figure()

        dimension_count = len(selected_dimensions)

        for i, column in enumerate(selected_dimensions):

            x_position = i - (dimension_count - 1) / 2

            fig.add_shape(
                type="line",
                x0=0, y0=0,
                x1=x_position, y1=2,
                line=dict(color="blue", width=2)
            )

            fig.add_annotation(
                x=x_position,
                y=2,
                text=f"{column}<br>Dimension",
                showarrow=False,
                bgcolor="lightblue",
                bordercolor="blue",
                borderwidth=2,
                borderpad=10
            )

        fig.add_annotation(
            x=0,
            y=0,
            text="FACT TABLE<br>" + "<br>".join(selected_facts),
            showarrow=False,
            bgcolor="lightgreen",
            bordercolor="green",
            borderwidth=3,
            borderpad=15
        )

        fig.update_layout(
            title="Star Schema Relationship Diagram",
            showlegend=False,
            xaxis=dict(visible=False),
            yaxis=dict(visible=False),
            height=450
        )

        st.plotly_chart(fig, use_container_width=True)

    else:
        st.warning("Please select Fact and Dimension columns.")

# PRIMARY KEY DETECTION

st.header("🔑 Primary Key Detection")

primary_key_candidates = []

for column in df.columns:

    if df[column].is_unique and df[column].notna().all():
        primary_key_candidates.append(column)

if primary_key_candidates:

    st.success("Possible Primary Key Columns Found!")
    st.write(primary_key_candidates)

else:

    st.warning("No unique Primary Key column found.")

key_analysis = pd.DataFrame({
    "Column Name": df.columns,
    "Unique Values": [df[col].nunique() for col in df.columns],
    "Duplicate Values": [df[col].duplicated().sum() for col in df.columns],
    "Missing Values": [df[col].isnull().sum() for col in df.columns]
})

st.subheader("📊 Column-wise Key Analysis")
st.dataframe(key_analysis, use_container_width=True)

# FOREIGN KEY DETECTION

st.header("🔗 Foreign Key Detection")

st.write(
    "Connect your Child Table with a Parent Table "
    "and check their key relationship."
)

parent_file = st.file_uploader(
    "Upload Parent Table (CSV or Excel)",
    type=["csv", "xlsx"],
    key="parent_table_upload"
)

if parent_file is not None:

    try:
        if parent_file.name.endswith(".csv"):
            parent_df = pd.read_csv(parent_file)
        else:
            parent_df = pd.read_excel(parent_file)

        st.subheader("📋 Parent Table Preview")
        st.dataframe(parent_df.head(), use_container_width=True)

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Child Table")
            st.write("Current Dashboard Dataset")
            st.dataframe(df.head(), use_container_width=True)

        with col2:
            st.subheader("Parent Table")
            st.write(parent_file.name)

        child_column = st.selectbox(
            "Select Child Table Foreign Key Column",
            df.columns.tolist(),
            key="child_fk_column"
        )

        parent_column = st.selectbox(
            "Select Parent Table Primary Key Column",
            parent_df.columns.tolist(),
            key="parent_pk_column"
        )

        if st.button("🔍 Check Foreign Key Relationship"):

            child_values = df[child_column].dropna()
            parent_values = parent_df[parent_column].dropna()

            # Check parent key uniqueness
            parent_is_unique = parent_values.is_unique

            # Normalize values for comparison
            child_normalized = child_values.astype(str).str.strip()
            parent_normalized = parent_values.astype(str).str.strip()

            parent_set = set(parent_normalized)

            matched_values = child_normalized[
                child_normalized.isin(parent_set)
            ]

            unmatched_values = child_normalized[
                ~child_normalized.isin(parent_set)
            ]

            total_values = len(child_values)
            matched_count = len(matched_values)
            unmatched_count = len(unmatched_values)

            match_percentage = (
                (matched_count / total_values) * 100
                if total_values > 0 else 0
            )

            st.divider()
            st.subheader("📊 Relationship Analysis")

            m1, m2, m3 = st.columns(3)

            m1.metric("Total Child Values", total_values)
            m2.metric("Matched Values", matched_count)
            m3.metric("Unmatched Values", unmatched_count)

            st.metric(
                "Matching Percentage",
                f"{match_percentage:.2f}%"
            )

            st.write("Child Column:", child_column)
            st.write("Parent Column:", parent_column)

            if not parent_is_unique:
                st.warning(
                    "Parent column contains duplicate values. "
                    "It cannot be confirmed as a Primary Key."
                )

            elif unmatched_count == 0 and total_values > 0:

                st.success(
                    "Valid Foreign Key Relationship Found! "
                    "All child values match the parent table."
                )

            else:

                st.warning(
                    "Relationship needs attention. "
                    "Some child values do not match the parent table."
                )

            if unmatched_count > 0:

                st.subheader("⚠️ Unmatched Values")

                unmatched_df = pd.DataFrame({
                    child_column: unmatched_values.unique()
                })

                st.dataframe(
                    unmatched_df,
                    use_container_width=True
                )

            st.subheader("🔗 Relationship Summary")

            relationship_df = pd.DataFrame({
                "Child Table": ["Current Dataset"],
                "Child Column (FK)": [child_column],
                "Parent Table": [parent_file.name],
                "Parent Column (PK)": [parent_column],
                "Parent Key Unique": [parent_is_unique],
                "Matched Values": [matched_count],
                "Unmatched Values": [unmatched_count],
                "Match Percentage": [f"{match_percentage:.2f}%"]
            })

            st.dataframe(
                relationship_df,
                use_container_width=True
            )

    except Exception as e:
        st.error(f"Unable to read or compare tables: {e}")

else:
    st.info(
        "Please upload a Parent Table to check the relationship."
    )