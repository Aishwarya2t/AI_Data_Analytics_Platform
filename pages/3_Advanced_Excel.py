import streamlit as st
import pandas as pd
import plotly.express as px
import os
import io

# SAVE FOLDER
os.makedirs("saved_data", exist_ok=True)

st.title("📗 Advanced Excel Dashboard")
st.write("Upload your file and perform Excel operations.")

# FILE UPLOAD
uploaded_file = st.file_uploader(
    "Upload your Excel or CSV file",
    type=["xlsx", "csv"]
)

# SAVE AND RESTORE FILE
saved_file_path = "saved_data/last_uploaded_file"
saved_name_path = "saved_data/last_uploaded_file_name.txt"

if uploaded_file is not None:
    file_bytes = uploaded_file.getvalue()
    file_name = uploaded_file.name

    with open(saved_file_path, "wb") as f:
        f.write(file_bytes)

    with open(saved_name_path, "w") as f:
        f.write(file_name)

elif os.path.exists(saved_file_path) and os.path.exists(saved_name_path):
    with open(saved_file_path, "rb") as f:
        file_bytes = f.read()

    with open(saved_name_path, "r") as f:
        file_name = f.read()
else:
    file_bytes = None
    file_name = None


# MAIN DASHBOARD
if file_bytes is not None:

    # READ FILE
    if file_name.lower().endswith(".csv"):
        original_df = pd.read_csv(io.BytesIO(file_bytes))
    else:
        original_df = pd.read_excel(io.BytesIO(file_bytes))

    working_df = original_df.copy()

    # MISSING VALUE HANDLING
    if "Sales" in working_df.columns:
        if pd.api.types.is_numeric_dtype(working_df["Sales"]):
            working_df["Sales"] = working_df["Sales"].fillna(
                working_df["Sales"].mean()
            )

    st.success("File uploaded successfully!")

    st.subheader("Dataset After Missing Value Treatment")
    st.dataframe(working_df, use_container_width=True)

    st.subheader("📋 Original Dataset")
    st.dataframe(original_df, use_container_width=True)

    st.subheader("📊 Dataset Information")
    col1, col2 = st.columns(2)
    col1.metric("Total Rows", len(original_df))
    col2.metric("Total Columns", len(original_df.columns))

    # DATASET CHECK & ANALYSIS
    st.header("🔍 Dataset Check & Analysis")

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Rows", len(original_df))
    col2.metric("Total Columns", len(original_df.columns))
    col3.metric("Duplicate Rows", original_df.duplicated().sum())

    # MISSING VALUES
    st.subheader("Missing Values Check")

    missing_data = pd.DataFrame({
        "Column": original_df.columns,
        "Missing Values": original_df.isnull().sum().values,
        "Missing Percentage": (
            original_df.isnull().mean().values * 100
        ).round(2)
    })
    st.dataframe(missing_data, use_container_width=True)

    # DATA TYPES
    st.subheader("Column Data Types")

    data_types = pd.DataFrame({
        "Column": original_df.columns,
        "Data Type": original_df.dtypes.astype(str).values
    })
    st.dataframe(data_types, use_container_width=True)

    # UNIQUE VALUES
    st.subheader("Unique Values Analysis")

    unique_data = pd.DataFrame({
        "Column": original_df.columns,
        "Unique Values": [
            original_df[col].nunique()
            for col in original_df.columns
        ]
    })
    st.dataframe(unique_data, use_container_width=True)

    # STATISTICAL SUMMARY
    st.subheader("Statistical Summary")

    st.dataframe(
        original_df.describe(include="all").T,
        use_container_width=True
    )

    numeric_columns = working_df.select_dtypes(
        include="number"
    ).columns.tolist()

    # DATA SORTING
    st.header("↕️ Data Sorting")

    sort_column = st.selectbox(
        "Select Column for Sorting",
        working_df.columns,
        key="sort_column"
    )

    sort_order = st.selectbox(
        "Select Sorting Order",
        ["Ascending", "Descending"],
        key="sort_order"
    )

    if st.button("Apply Sorting"):
        sorted_df = working_df.sort_values(
            by=sort_column,
            ascending=(sort_order == "Ascending")
        )
        st.subheader("Sorted Dataset")
        st.dataframe(sorted_df, use_container_width=True)

    # DATA FILTERING
    st.header("🔍 Data Filtering")

    filter_column = st.selectbox(
        "Select Column for Filtering",
        working_df.columns,
        key="filter_column"
    )

    filter_values = working_df[filter_column].dropna().unique()

    if len(filter_values) > 0:
        filter_value = st.selectbox(
            "Select Value",
            filter_values,
            key="filter_value"
        )

        filtered_df = working_df[
            working_df[filter_column] == filter_value
        ]

        st.subheader("Filtered Dataset")
        st.dataframe(filtered_df, use_container_width=True)
    else:
        st.info("No values available for filtering.")

    # DATA VALIDATION
    st.header("✅ Data Validation")

    validation_column = st.selectbox(
        "Select Column for Validation",
        working_df.columns,
        key="validation_column"
    )

    if st.button("Check Data"):
        missing_count = working_df[validation_column].isnull().sum()
        duplicate_count = working_df[validation_column].duplicated().sum()

        st.write("Missing Values:", missing_count)
        st.write("Duplicate Values:", duplicate_count)

        if pd.api.types.is_numeric_dtype(working_df[validation_column]):
            negative_count = (
                working_df[validation_column] < 0
            ).sum()
            st.write("Negative Values:", negative_count)

        st.success("Data Validation Completed!")

    # CONDITIONAL FORMATTING
    st.header("🎨 Conditional Formatting")

    if numeric_columns:
        format_column = st.selectbox(
            "Select Column",
            numeric_columns,
            key="format_column"
        )

        format_type = st.selectbox(
            "Select Highlight Type",
            ["High Values", "Low Values"],
            key="format_type"
        )

        if st.button("Apply Formatting"):
            threshold = working_df[format_column].mean()

            if format_type == "High Values":
                styled_df = working_df.style.highlight_between(
                    subset=[format_column],
                    left=threshold,
                    right=working_df[format_column].max(),
                    color="lightgreen"
                )
            else:
                styled_df = working_df.style.highlight_between(
                    subset=[format_column],
                    left=working_df[format_column].min(),
                    right=threshold,
                    color="salmon"
                )

            st.subheader("Formatted Dataset")
            st.dataframe(styled_df, use_container_width=True)
    else:
        st.info("No numeric columns available for formatting.")

    # PIVOT TABLE
    st.header("📊 Pivot Table")

    if numeric_columns:
        pivot_column = st.selectbox(
            "Select Category Column",
            working_df.columns,
            key="pivot_column"
        )

        value_column = st.selectbox(
            "Select Value Column",
            numeric_columns,
            key="value_column"
        )

        aggregation = st.selectbox(
            "Select Calculation",
            ["Sum", "Average", "Count"],
            key="aggregation"
        )

        if st.button("Generate Pivot Table"):
            agg_function = {
                "Sum": "sum",
                "Average": "mean",
                "Count": "count"
            }[aggregation]

            pivot_df = working_df.pivot_table(
                index=pivot_column,
                values=value_column,
                aggfunc=agg_function
            )

            st.subheader("Pivot Table Result")
            st.dataframe(pivot_df, use_container_width=True)
    else:
        st.info("No numeric columns available for Pivot Table.")

    # EXCEL FORMULA ASSISTANT
    st.header("🧮 Excel Formula Assistant")

    if numeric_columns:
        formula_column = st.selectbox(
            "Select Numeric Column",
            numeric_columns,
            key="formula_column"
        )

        formula_type = st.selectbox(
            "Select Formula",
            ["SUM", "AVERAGE", "MAX", "MIN", "COUNT"],
            key="formula_type"
        )

        if st.button("Calculate Formula"):
            if formula_type == "SUM":
                result = working_df[formula_column].sum()
            elif formula_type == "AVERAGE":
                result = working_df[formula_column].mean()
            elif formula_type == "MAX":
                result = working_df[formula_column].max()
            elif formula_type == "MIN":
                result = working_df[formula_column].min()
            else:
                result = working_df[formula_column].count()

            st.success(f"{formula_type} Result: {result}")
    else:
        st.info("No numeric columns available for formulas.")

    # FIND & REPLACE
    st.header("🔎 Find & Replace")

    replace_column = st.selectbox(
        "Select Column",
        working_df.columns,
        key="replace_column"
    )

    find_value = st.text_input("Find Value")
    replace_value = st.text_input("Replace With")

    if st.button("Apply Replace"):
        working_df[replace_column] = (
            working_df[replace_column].replace(
                find_value,
                replace_value
            )
        )

        st.success("Value replaced successfully!")
        st.subheader("Updated Dataset")
        st.dataframe(working_df, use_container_width=True)

    # EXCEL CHARTS
    st.header("📈 Excel Charts Dashboard")

    if numeric_columns:
        chart_column = st.selectbox(
            "Select Category Column",
            working_df.columns,
            key="chart_column"
        )

        chart_value = st.selectbox(
            "Select Numeric Column",
            numeric_columns,
            key="chart_value"
        )

        chart_data = working_df.groupby(
            chart_column
        )[chart_value].sum().reset_index()

        # CHART DISPLAY OPTIONS
        st.subheader("📊 Chart Display Options")

        chart_option = st.selectbox(
            "Choose Chart View",
            [
                "Show All Charts",
                "Bar Chart Only",
                "Line Chart Only",
                "Pie Chart Only"
            ],
            key="chart_option"
        )

        if chart_option in ["Show All Charts", "Bar Chart Only"]:
            st.subheader("📊 Bar Chart")
            fig1 = px.bar(
                chart_data,
                x=chart_column,
                y=chart_value,
                title="Category-wise Sales"
            )
            st.plotly_chart(fig1, use_container_width=True)

        if chart_option in ["Show All Charts", "Line Chart Only"]:
            st.subheader("📈 Line Chart")
            fig2 = px.line(
                chart_data,
                x=chart_column,
                y=chart_value,
                title="Category-wise Trend",
                markers=True
            )
            st.plotly_chart(fig2, use_container_width=True)

        if chart_option in ["Show All Charts", "Pie Chart Only"]:
            st.subheader("🥧 Pie Chart")
            fig3 = px.pie(
                chart_data,
                names=chart_column,
                values=chart_value,
                title="Category-wise Distribution"
            )
            st.plotly_chart(fig3, use_container_width=True)
    else:
        st.info("No numeric columns available for charts.")

    # DOWNLOAD UPDATED DATASET
    st.header("📥 Download Updated Dataset")

    csv_data = working_df.to_csv(index=False).encode("utf-8")

    excel_buffer = io.BytesIO()

    with pd.ExcelWriter(
        excel_buffer,
        engine="openpyxl"
    ) as writer:
        working_df.to_excel(
            writer,
            index=False,
            sheet_name="Updated Data"
        )

    col1, col2 = st.columns(2)

    col1.download_button(
        label="📄 Download CSV",
        data=csv_data,
        file_name="updated_dataset.csv",
        mime="text/csv"
    )

    col2.download_button(
        label="📊 Download Excel",
        data=excel_buffer.getvalue(),
        file_name="updated_dataset.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

else:
    st.info("Please upload an Excel or CSV file to start.")