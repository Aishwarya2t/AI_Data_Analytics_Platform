import streamlit as st
import pandas as pd
import io
import plotly.express as px

st.set_page_config(
    page_title="AI Advanced Excel Assistant",
    page_icon="📗",
    layout="wide"
)

st.title("📗 AI Advanced Excel Assistant")
st.write("Upload, Clean, Analyze and Visualize your Data.")

# USE HOME DASHBOARD DATASET

if "cleaned_df" in st.session_state:
    st.session_state["excel_assistant_df"] = st.session_state["cleaned_df"].copy()

else:
    uploaded_file = st.file_uploader(
        "Upload CSV or Excel File",
        type=["csv", "xlsx"]
    )

    if uploaded_file is not None:
        try:
            if uploaded_file.name.endswith(".csv"):
                df = pd.read_csv(uploaded_file)
            else:
                df = pd.read_excel(uploaded_file)

            st.session_state["excel_assistant_df"] = df.copy()

        except Exception as e:
            st.error(f"File reading error: {e}")
            st.stop()



if "excel_assistant_df" not in st.session_state:
    st.info("Please upload a CSV or Excel file to start.")
    st.stop()

df = st.session_state["excel_assistant_df"].copy()

# 2. DATASET OVERVIEW

st.header("📊 1. Dataset Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Rows", len(df))
col2.metric("Total Columns", len(df.columns))
col3.metric("Duplicates", int(df.duplicated().sum()))
col4.metric("Missing Values", int(df.isnull().sum().sum()))

st.subheader("Dataset Preview")
st.dataframe(df, use_container_width=True)

st.divider()

# 3. DATA CLEANING

st.header("🧹 2. Data Cleaning")

cleaning_option = st.selectbox(
    "Select Cleaning Operation",
    [
        "Remove Duplicates",
        "Remove Missing Rows",
        "Fill Missing with Mean",
        "Fill Missing with Median",
        "Fill Missing with Mode"
    ]
)

if st.button("Apply Data Cleaning"):

    result = df.copy()

    if cleaning_option == "Remove Duplicates":
        result = result.drop_duplicates()

    elif cleaning_option == "Remove Missing Rows":
        result = result.dropna()

    elif cleaning_option == "Fill Missing with Mean":
        for col in result.select_dtypes(include="number").columns:
            result[col] = result[col].fillna(result[col].mean())

    elif cleaning_option == "Fill Missing with Median":
        for col in result.select_dtypes(include="number").columns:
            result[col] = result[col].fillna(result[col].median())

    elif cleaning_option == "Fill Missing with Mode":
        for col in result.columns:
            if not result[col].mode().empty:
                result[col] = result[col].fillna(result[col].mode()[0])

    st.session_state["excel_assistant_df"] = result
    st.success("Data Cleaning Completed!")
    st.dataframe(result, use_container_width=True)

st.divider()

# 4. SORTING

st.header("🔃 3. Sorting")

sort_column = st.selectbox(
    "Select Sorting Column",
    df.columns,
    key="sort_column"
)

sort_order = st.radio(
    "Sorting Order",
    ["Ascending", "Descending"],
    horizontal=True
)

if st.button("Apply Sorting"):

    result = df.sort_values(
        by=sort_column,
        ascending=(sort_order == "Ascending")
    )

    st.session_state["excel_assistant_df"] = result
    st.dataframe(result, use_container_width=True)

st.divider()

# 5. FILTERING

st.header("🔎 4. Filtering")

filter_column = st.selectbox(
    "Select Filter Column",
    df.columns,
    key="filter_column"
)

filter_value = st.text_input("Enter Filter Value")

if st.button("Apply Filter"):

    result = df[
        df[filter_column].astype(str).str.contains(
            filter_value,
            case=False,
            na=False
        )
    ]

    st.write("Filtered Records:", len(result))
    st.dataframe(result, use_container_width=True)

st.divider()

# 6. DATA VALIDATION

st.header("✅ 5. Data Validation")

validation_column = st.selectbox(
    "Select Validation Column",
    df.columns,
    key="validation_column"
)

validation_type = st.selectbox(
    "Select Validation Type",
    [
        "Check Empty Values",
        "Check Duplicate Values",
        "Check Negative Numbers",
        "Check Unique Values"
    ]
)

if st.button("Check Validation"):

    if validation_type == "Check Empty Values":
        result = df[df[validation_column].isnull()]

    elif validation_type == "Check Duplicate Values":
        result = df[
            df.duplicated(
                subset=[validation_column],
                keep=False
            )
        ]

    elif validation_type == "Check Negative Numbers":

        if pd.api.types.is_numeric_dtype(df[validation_column]):
            result = df[df[validation_column] < 0]
        else:
            result = None
            st.warning("Selected column is not numeric.")

    else:
        st.success(
            f"Unique Values: {df[validation_column].nunique()}"
        )
        result = None

    if result is not None:
        if result.empty:
            st.success("No invalid records found!")
        else:
            st.dataframe(result, use_container_width=True)

st.divider()

# 7. FIND AND REPLACE

st.header("🔍 6. Find and Replace")

find_column = st.selectbox(
    "Select Column",
    df.columns,
    key="find_column"
)

find_value = st.text_input("Find Value")
replace_value = st.text_input("Replace With")

if st.button("Find and Replace"):

    result = df.copy()

    result[find_column] = result[find_column].replace(
        find_value,
        replace_value
    )

    st.session_state["excel_assistant_df"] = result
    st.success("Replacement Completed!")
    st.dataframe(result, use_container_width=True)

st.divider()

# 8. TRIM EXTRA SPACES

st.header("✂️ 7. Remove Extra Spaces")

if st.button("Apply TRIM to Text Columns"):

    result = df.copy()

    text_columns = result.select_dtypes(
        include=["object", "string"]
    ).columns

    for col in text_columns:
        result[col] = result[col].apply(
            lambda x: x.strip() if isinstance(x, str) else x
        )

    st.session_state["excel_assistant_df"] = result
    st.success("Extra Spaces Removed!")
    st.dataframe(result, use_container_width=True)

st.divider()

# 9. EXCEL FORMULA ASSISTANT

st.header("🧮 8. Excel Formula Assistant")

formula_options = {
    "SUM": "=SUM(B2:B10)",
    "AVERAGE": "=AVERAGE(B2:B10)",
    "COUNT": "=COUNT(B2:B10)",
    "COUNTA": "=COUNTA(A2:A10)",
    "MAX": "=MAX(B2:B10)",
    "MIN": "=MIN(B2:B10)",
    "IF": '=IF(B2>5000,"High","Low")',
    "SUMIF": '=SUMIF(A2:A10,"Food",B2:B10)',
    "COUNTIF": '=COUNTIF(A2:A10,"Food")',
    "AVERAGEIF": '=AVERAGEIF(A2:A10,"Food",B2:B10)',
    "VLOOKUP": "=VLOOKUP(E2,A2:C10,3,FALSE)",
    "INDEX MATCH": "=INDEX(C2:C10,MATCH(E2,A2:A10,0))",
    "XLOOKUP": "=XLOOKUP(E2,A2:A10,C2:C10)",
    "TRIM": "=TRIM(A2)",
    "LEFT": "=LEFT(A2,3)",
    "RIGHT": "=RIGHT(A2,3)",
    "CONCAT": "=CONCAT(A2,B2)",
    "TODAY": "=TODAY()"
}

selected_formula = st.selectbox(
    "Select Excel Formula",
    list(formula_options.keys())
)

st.code(formula_options[selected_formula], language="excel")

st.write("Formula Description:")

descriptions = {
    "SUM": "Adds numbers.",
    "AVERAGE": "Calculates average.",
    "COUNT": "Counts numeric cells.",
    "COUNTA": "Counts non-empty cells.",
    "MAX": "Finds maximum value.",
    "MIN": "Finds minimum value.",
    "IF": "Checks a condition.",
    "SUMIF": "Adds values based on a condition.",
    "COUNTIF": "Counts values based on a condition.",
    "AVERAGEIF": "Calculates average based on a condition.",
    "VLOOKUP": "Searches vertically in a table.",
    "INDEX MATCH": "Looks up values using INDEX and MATCH.",
    "XLOOKUP": "Searches for a value and returns a matching result.",
    "TRIM": "Removes extra spaces.",
    "LEFT": "Extracts characters from the left.",
    "RIGHT": "Extracts characters from the right.",
    "CONCAT": "Combines text.",
    "TODAY": "Returns the current date."
}

st.info(descriptions[selected_formula])

st.divider()

# 10. PIVOT TABLE

st.header("📊 9. Pivot Table")

pivot_rows = st.selectbox(
    "Select Row Column",
    df.columns,
    key="pivot_rows"
)

pivot_values = st.selectbox(
    "Select Value Column",
    df.columns,
    key="pivot_values"
)

pivot_function = st.selectbox(
    "Select Calculation",
    ["sum", "mean", "count", "min", "max"]
)

if st.button("Create Pivot Table"):

    if pd.api.types.is_numeric_dtype(df[pivot_values]) or pivot_function == "count":

        pivot = pd.pivot_table(
            df,
            index=pivot_rows,
            values=pivot_values,
            aggfunc=pivot_function
        )

        st.dataframe(pivot, use_container_width=True)

    else:
        st.warning("Choose a numeric value column for this calculation.")

st.divider()

# 11. CHARTS

st.header("📈 10. Data Visualization")

chart_type = st.selectbox(
    "Select Chart Type",
    ["Bar Chart", "Line Chart", "Pie Chart", "Histogram"]
)

numeric_columns = df.select_dtypes(
    include="number"
).columns.tolist()

if not numeric_columns:
    st.warning("No numeric columns available for charts.")

else:

    chart_column = st.selectbox(
        "Select Numeric Column",
        numeric_columns,
        key="chart_column"
    )

    if chart_type == "Bar Chart":
        category_columns = df.select_dtypes(
            exclude="number"
        ).columns.tolist()

        if category_columns:
            category_column = st.selectbox(
                "Select Category Column",
                category_columns
            )

            fig = px.bar(
                df,
                x=category_column,
                y=chart_column,
                title="Bar Chart"
            )

            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("A category column is required for a bar chart.")

    elif chart_type == "Line Chart":
        fig = px.line(
            df,
            y=chart_column,
            title="Line Chart"
        )
        st.plotly_chart(fig, use_container_width=True)

    elif chart_type == "Pie Chart":

        category_columns = df.select_dtypes(
            exclude="number"
        ).columns.tolist()

        if category_columns:
            category_column = st.selectbox(
                "Select Category for Pie Chart",
                category_columns
            )

            pie_data = df.groupby(category_column)[chart_column].sum().reset_index()

            fig = px.pie(
                pie_data,
                names=category_column,
                values=chart_column,
                title="Pie Chart"
            )

            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("A category column is required for a pie chart.")

    elif chart_type == "Histogram":
        fig = px.histogram(
            df,
            x=chart_column,
            title="Histogram"
        )
        st.plotly_chart(fig, use_container_width=True)

st.divider()

# 12. DOWNLOAD CLEANED DATA

st.header("📥 11. Download Excel or CSV")

final_df = st.session_state["excel_assistant_df"]

st.write("Final Dataset Preview")
st.dataframe(final_df, use_container_width=True)

csv_data = final_df.to_csv(index=False).encode("utf-8")

st.download_button(
    "Download CSV",
    data=csv_data,
    file_name="cleaned_excel_data.csv",
    mime="text/csv"
)

excel_buffer = io.BytesIO()

try:
    with pd.ExcelWriter(
        excel_buffer,
        engine="openpyxl"
    ) as writer:
        final_df.to_excel(
            writer,
            index=False,
            sheet_name="Cleaned Data"
        )

    st.download_button(
        "Download Excel",
        data=excel_buffer.getvalue(),
        file_name="cleaned_excel_data.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

except Exception as e:
    st.warning(f"Excel download is unavailable: {e}")

st.divider()

# 13. EXCEL PRACTICE QUESTIONS

st.header("📝 12. Excel Interview Practice")

questions = {
    "Which formula adds numbers?": {
        "options": ["COUNT", "SUM", "MAX", "IF"],
        "answer": "SUM"
    },
    "Which function searches vertically?": {
        "options": ["SUMIF", "VLOOKUP", "COUNT", "TRIM"],
        "answer": "VLOOKUP"
    },
    "Which function removes extra spaces?": {
        "options": ["LEFT", "RIGHT", "TRIM", "MAX"],
        "answer": "TRIM"
    },
    "Which feature summarizes large datasets?": {
        "options": ["Pivot Table", "Find", "Replace", "Sort"],
        "answer": "Pivot Table"
    },
    "Which function checks a condition?": {
        "options": ["SUM", "IF", "COUNT", "MIN"],
        "answer": "IF"
    }
}

selected_question = st.selectbox(
    "Choose a Question",
    list(questions.keys())
)

answer = st.radio(
    "Select Your Answer",
    questions[selected_question]["options"]
)

if st.button("Check Excel Answer"):
    if answer == questions[selected_question]["answer"]:
        st.success("Correct Answer! 🎉")
    else:
        st.error(
            "Incorrect! Correct Answer: "
            + questions[selected_question]["answer"]
        )

st.divider()

st.success("AI Advanced Excel Assistant Ready!")