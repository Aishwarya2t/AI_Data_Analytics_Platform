import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="AI Smart Data Assistant",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 AI Smart Data Assistant")
st.write("Ask questions about your uploaded dataset.")

# USE HOME DASHBOARD DATASET

if "cleaned_df" in st.session_state:
    st.session_state["assistant_df"] = st.session_state["cleaned_df"]

else:
    uploaded_file = st.file_uploader(
        "Upload CSV or Excel File",
        type=["csv", "xlsx"]
    )

    if uploaded_file is not None:
        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)

        st.session_state["assistant_df"] = df

# USE EXISTING DATASET IF AVAILABLE

if "assistant_df" in st.session_state:

    df = st.session_state["assistant_df"]

    st.success("Dataset loaded successfully!")

    st.subheader("📋 Dataset Preview")
    st.dataframe(df.head(), use_container_width=True)

    st.write("Total Rows:", len(df))
    st.write("Total Columns:", len(df.columns))

    # QUESTION INPUT

    st.subheader("💬 Ask Your Data Question")

    question = st.text_input(
        "Enter your question",
        placeholder="Example: What is the total sales?"
    )

    if st.button("Get Answer"):

        if question.strip() == "":
            st.warning("Please enter a question.")

        else:

            q = question.lower()

            numeric_columns = df.select_dtypes(
                include="number"
            ).columns.tolist()

            text_columns = df.select_dtypes(
                include=["object", "category"]
            ).columns.tolist()

            matched_column = None

            for column in df.columns:
                if column.lower() in q:
                    matched_column = column
                    break

            # TOTAL

            if "total" in q or "sum" in q:

                if matched_column in numeric_columns:
                    result = df[matched_column].sum()
                    st.success(
                        f"Total {matched_column}: {result:,.2f}"
                    )

                elif len(numeric_columns) == 1:
                    col = numeric_columns[0]
                    result = df[col].sum()
                    st.success(f"Total {col}: {result:,.2f}")

                else:
                    st.info(
                        "Please mention a numeric column name "
                        "in your question."
                    )

            # AVERAGE

            elif "average" in q or "mean" in q:

                if matched_column in numeric_columns:
                    result = df[matched_column].mean()
                    st.success(
                        f"Average {matched_column}: {result:,.2f}"
                    )

                elif len(numeric_columns) == 1:
                    col = numeric_columns[0]
                    result = df[col].mean()
                    st.success(f"Average {col}: {result:,.2f}")

                else:
                    st.info("Please mention a numeric column name.")

            # MAXIMUM

            elif "maximum" in q or "highest" in q or "maximum value" in q:

                if matched_column in numeric_columns:
                    result = df[matched_column].max()
                    st.success(
                        f"Maximum {matched_column}: {result:,.2f}"
                    )

                elif len(numeric_columns) == 1:
                    col = numeric_columns[0]
                    result = df[col].max()
                    st.success(f"Maximum {col}: {result:,.2f}")

                else:
                    st.info("Please mention a numeric column name.")

            # MINIMUM

            elif "minimum" in q or "lowest" in q:

                if matched_column in numeric_columns:
                    result = df[matched_column].min()
                    st.success(
                        f"Minimum {matched_column}: {result:,.2f}"
                    )

                elif len(numeric_columns) == 1:
                    col = numeric_columns[0]
                    result = df[col].min()
                    st.success(f"Minimum {col}: {result:,.2f}")

                else:
                    st.info("Please mention a numeric column name.")

            # ROW COUNT

            elif "row" in q or "records" in q:
                st.success(f"Total Records: {len(df)}")

            # COLUMN COUNT

            elif "column" in q:
                st.success(f"Total Columns: {len(df.columns)}")

            # DUPLICATES

            elif "duplicate" in q:
                count = df.duplicated().sum()
                st.success(f"Duplicate Rows: {count}")

            # MISSING VALUES

            elif "missing" in q or "null" in q:
                missing = df.isnull().sum()
                st.write("Missing Values:")
                st.dataframe(missing)

            # UNIQUE VALUES

            elif "unique" in q or "distinct" in q:

                if matched_column:
                    count = df[matched_column].nunique()
                    st.success(
                        f"Unique values in {matched_column}: {count}"
                    )
                else:
                    st.info("Please mention a column name.")

            # TOP CATEGORY

            elif "most" in q or "top" in q:

                if matched_column in text_columns:
                    st.write(
                        df[matched_column].value_counts().head(5)
                    )

                elif text_columns:
                    col = text_columns[0]
                    st.write(
                        f"Top values in {col}:"
                    )
                    st.write(df[col].value_counts().head(5))

                else:
                    st.info("No category column found.")

            # CHART

            elif "chart" in q or "graph" in q:

                if len(numeric_columns) > 0:

                    col = (
                        matched_column
                        if matched_column in numeric_columns
                        else numeric_columns[0]
                    )

                    fig = px.histogram(
                        df,
                        x=col,
                        title=f"Analysis of {col}"
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True
                    )

                else:
                    st.warning("No numeric columns available.")

            else:
                st.warning(
                    "Sorry! I could not understand this question. "
                    "Try asking about total, average, maximum, "
                    "minimum, duplicates or missing values."
                )

else:

    st.info("Please upload a CSV or Excel dataset to start.")