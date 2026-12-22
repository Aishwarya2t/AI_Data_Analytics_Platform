
import streamlit as st
import pandas as pd
import io
import hashlib

st.title("🧹 AI Data Cleaning Dashboard")
st.write("Upload, analyze and clean your dataset easily.")

# DATA SOURCE SELECTION
home_dataset_available = (
    "cleaned_df" in st.session_state
    and isinstance(st.session_state["cleaned_df"], pd.DataFrame)
)

st.header("📂 Select Dataset")

if home_dataset_available:
    source = st.radio(
        "Choose Dataset Source",
        ["Home Dashboard Dataset", "Upload New Dataset"],
        horizontal=True
    )
else:
    st.info("No Home Dashboard dataset found. Please upload a dataset below.")
    source = "Upload New Dataset"

uploaded_file = None

# LOAD HOME DATASET
if source == "Home Dashboard Dataset":

    df = st.session_state["cleaned_df"].copy()
    source_name = "Home Dashboard Dataset"

    st.success("Home Dashboard Dataset Loaded Successfully!")

# LOAD NEW DATASET
else:

    uploaded_file = st.file_uploader(
        "Upload CSV or Excel File",
        type=["csv", "xlsx"]
    )

    if uploaded_file is None:
        st.info("Please upload a CSV or Excel file to start.")
        st.stop()

    try:
        file_bytes = uploaded_file.getvalue()

        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(io.BytesIO(file_bytes))
        else:
            df = pd.read_excel(io.BytesIO(file_bytes))

        source_name = (
            uploaded_file.name + "_" +
            hashlib.md5(file_bytes).hexdigest()
        )

        st.success("New Dataset Uploaded Successfully!")

    except Exception as e:
        st.error(f"File reading error: {e}")
        st.stop()

# INITIALIZE CLEANING DATA
if (
    "data_cleaning_file" not in st.session_state
    or st.session_state.data_cleaning_file != source_name
):
    st.session_state.data_cleaning_file = source_name
    st.session_state.original_cleaning_df = df.copy()
    st.session_state.working_cleaning_df = df.copy()
    st.session_state.cleaning_report = []

original_df = st.session_state.original_cleaning_df
cleaned_df = st.session_state.working_cleaning_df

# CLEAR CURRENT DATASET
st.divider()
st.subheader("🗑️ Clear Dataset")

st.write(
    "Remove the current dataset from Data Cleaning "
    "when you don't want to work on it."
)

if st.button("🗑️ Clear Current Dataset"):

    keys_to_clear = [
        "data_cleaning_file",
        "original_cleaning_df",
        "working_cleaning_df",
        "cleaning_report",
        "unwanted_columns_select"
    ]

    for key in keys_to_clear:
        st.session_state.pop(key, None)

    st.success("Dataset cleared successfully!")

    st.rerun()

# ORIGINAL DATASET
st.divider()
st.header("📋 Original Dataset")
st.dataframe(original_df, use_container_width=True)

# DATASET INFORMATION
st.header("📊 Dataset Information")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Rows", original_df.shape[0])

with col2:
    st.metric("Total Columns", original_df.shape[1])

with col3:
    st.metric("Duplicate Rows", original_df.duplicated().sum())

# MISSING VALUES ANALYSIS
st.header("🔍 Missing Values Analysis")

missing_values = cleaned_df.isnull().sum()
missing_report = missing_values[missing_values > 0]

if not missing_report.empty:
    st.dataframe(missing_report.rename("Missing Values"))
else:
    st.success("No Missing Values Found!")

# DATA TYPES
st.header("🔠 Data Types")
st.dataframe(cleaned_df.dtypes.astype(str).rename("Data Type"))

# DATA TYPE CORRECTION
st.divider()
st.header("🔄 Data Type Correction")

selected_column = st.selectbox(
    "Select Column",
    cleaned_df.columns,
    key="dtype_column"
)

target_type = st.selectbox(
    "Convert Data Type To",
    ["Text", "Integer", "Decimal", "Date"],
    key="dtype_target"
)

if st.button("Apply Data Type Correction"):

    try:
        old_type = str(cleaned_df[selected_column].dtype)

        if target_type == "Text":
            converted_data = cleaned_df[selected_column].astype("string")

        elif target_type == "Integer":
            converted_data = pd.to_numeric(
                cleaned_df[selected_column], errors="raise"
            ).astype("Int64")

        elif target_type == "Decimal":
            converted_data = pd.to_numeric(
                cleaned_df[selected_column], errors="raise"
            )

        elif target_type == "Date":
            converted_data = pd.to_datetime(
                cleaned_df[selected_column], errors="raise"
            )

        st.session_state.working_cleaning_df[selected_column] = converted_data

        new_type = str(converted_data.dtype)

        st.session_state.cleaning_report.append({
            "Operation": "Data Type Correction",
            "Details": f"{selected_column}: {old_type} → {new_type}",
            "Records Changed": len(converted_data)
        })

        st.success(
            f"{selected_column} converted successfully to {new_type}!"
        )

        st.rerun()

    except Exception as e:
        st.error(f"Conversion failed: {e}")
        st.info("Please check whether the selected column contains valid values.")

# DATA STANDARDIZATION
st.divider()
st.header("✨ Data Standardization")

text_columns = cleaned_df.select_dtypes(
    include=["object", "string"]
).columns.tolist()

if text_columns:

    standard_column = st.selectbox(
        "Select Text Column",
        text_columns,
        key="standard_column"
    )

    standard_method = st.selectbox(
        "Choose Standardization Method",
        [
            "Remove Extra Spaces",
            "UPPERCASE",
            "lowercase",
            "Title Case"
        ],
        key="standard_method"
    )

    if st.button("Apply Standardization"):

        series = st.session_state.working_cleaning_df[standard_column]

        if standard_method == "Remove Extra Spaces":
            result = series.astype("string").str.strip().str.replace(
                r"\s+", " ", regex=True
            )
        elif standard_method == "UPPERCASE":
            result = series.astype("string").str.upper()
        elif standard_method == "lowercase":
            result = series.astype("string").str.lower()
        else:
            result = series.astype("string").str.title()

        st.session_state.working_cleaning_df[standard_column] = result

        st.session_state.cleaning_report.append({
            "Operation": "Data Standardization",
            "Details": f"{standard_column}: {standard_method}",
            "Records Changed": len(result)
        })

        st.success("Data Standardization Completed!")
        st.rerun()

else:
    st.info("No text columns available for standardization.")

    # FIND AND REPLACE VALUES
st.divider()
st.header("🔎 Find & Replace Values")

replace_column = st.selectbox(
    "Select Column",
    cleaned_df.columns,
    key="replace_column"
)

find_value = st.text_input("Find Value", key="find_value")
replace_value = st.text_input("Replace With", key="replace_value")

if st.button("Apply Find & Replace"):

    if find_value.strip() == "":
        st.warning("Please enter a value to find.")

    else:
        current_df = st.session_state.working_cleaning_df.copy()

        original_values = current_df[replace_column].astype("string")
        updated_values = original_values.replace(
            find_value, replace_value
        )

        changed_count = int(
            (original_values != updated_values).fillna(False).sum()
        )

        current_df[replace_column] = updated_values

        if changed_count > 0:
            st.session_state.working_cleaning_df = current_df

            st.session_state.cleaning_report.append({
                "Operation": "Find & Replace",
                "Details": f"{find_value} replaced with {replace_value} in {replace_column}",
                "Records Changed": changed_count
            })

            st.success(f"{changed_count} values replaced successfully!")
            st.rerun()

        else:
            st.info("No matching values found.")

            # AUTOMATIC OUTLIER DETECTION
st.divider()
st.header("🤖 Automatic Outlier Detection")

numeric_columns = cleaned_df.select_dtypes(
    include=["number"]
).columns.tolist()

if numeric_columns:

    st.write("System automatically checks all numeric columns using the IQR method.")

    outlier_results = []

    for col in numeric_columns:

        series = cleaned_df[col].dropna()

        if len(series) < 4:
            continue

        Q1 = series.quantile(0.25)
        Q3 = series.quantile(0.75)
        IQR = Q3 - Q1

        lower_limit = Q1 - (1.5 * IQR)
        upper_limit = Q3 + (1.5 * IQR)

        outlier_mask = (
            (cleaned_df[col] < lower_limit) |
            (cleaned_df[col] > upper_limit)
        )

        count = int(outlier_mask.sum())

        outlier_results.append({
            "Column": col,
            "Outliers Found": count,
            "Lower Limit": round(lower_limit, 2),
            "Upper Limit": round(upper_limit, 2)
        })

    if outlier_results:

        outlier_report = pd.DataFrame(outlier_results)

        st.subheader("📊 Automatic Detection Report")
        st.dataframe(outlier_report, use_container_width=True)

        total_outliers = outlier_report["Outliers Found"].sum()

        st.metric("Total Outliers Detected", int(total_outliers))

        if total_outliers > 0:

            st.subheader("🔍 Outlier Rows Preview")

            selected_outlier_column = st.selectbox(
                "View Outliers in Column",
                outlier_report.loc[
                    outlier_report["Outliers Found"] > 0,
                    "Column"
                ].tolist(),
                key="outlier_preview_column"
            )

            col_data = cleaned_df[selected_outlier_column].dropna()
            q1 = col_data.quantile(0.25)
            q3 = col_data.quantile(0.75)
            iqr = q3 - q1

            lower = q1 - (1.5 * iqr)
            upper = q3 + (1.5 * iqr)

            outlier_rows = cleaned_df[
                (cleaned_df[selected_outlier_column] < lower) |
                (cleaned_df[selected_outlier_column] > upper)
            ]

            st.dataframe(outlier_rows, use_container_width=True)

            st.warning(
                "Outliers detected! Values are only identified, "
                "not deleted or changed."
            )

        else:
            st.success("No outliers detected in numeric columns.")

    else:
        st.info("Not enough numeric data to detect outliers.")

else:
    st.info("No numeric columns found in this dataset.")


    # AUTOMATIC DATA QUALITY CHECK
st.divider()
st.header("🛡️ Automatic Data Quality Check")

quality_results = []

# Missing Values
missing_count = int(cleaned_df.isnull().sum().sum())
quality_results.append({
    "Quality Check": "Missing Values",
    "Issues Found": missing_count,
    "Status": "Needs Attention" if missing_count > 0 else "Passed"
})

# Duplicate Rows
duplicate_count = int(cleaned_df.duplicated().sum())
quality_results.append({
    "Quality Check": "Duplicate Rows",
    "Issues Found": duplicate_count,
    "Status": "Needs Attention" if duplicate_count > 0 else "Passed"
})

# Empty Columns
empty_columns = [
    col for col in cleaned_df.columns
    if cleaned_df[col].isnull().all()
]
quality_results.append({
    "Quality Check": "Empty Columns",
    "Issues Found": len(empty_columns),
    "Status": "Needs Attention" if empty_columns else "Passed"
})

# Unnamed Columns
unnamed_columns = [
    col for col in cleaned_df.columns
    if str(col).startswith("Unnamed:")
]
quality_results.append({
    "Quality Check": "Unnamed Columns",
    "Issues Found": len(unnamed_columns),
    "Status": "Needs Attention" if unnamed_columns else "Passed"
})

# Data Types
object_columns = cleaned_df.select_dtypes(
    include=["object"]
).columns.tolist()

quality_results.append({
    "Quality Check": "Text / Object Columns",
    "Issues Found": len(object_columns),
    "Status": "Review" if object_columns else "Passed"
})

# Display Report
quality_df = pd.DataFrame(quality_results)

st.subheader("📊 Dataset Quality Report")
st.dataframe(quality_df, use_container_width=True)

passed = sum(1 for item in quality_results if item["Status"] == "Passed")
attention = sum(1 for item in quality_results if item["Status"] == "Needs Attention")

col1, col2 = st.columns(2)

with col1:
    st.metric("Checks Passed", passed)

with col2:
    st.metric("Checks Needing Attention", attention)

if attention > 0:
    st.warning("Some data quality issues were detected. Please review them.")
else:
    st.success("All automatic data quality checks passed!")

if object_columns:
    st.info(
        "Review these text/object columns for correct data types: "
        + ", ".join(map(str, object_columns))
    )

    # AUTOMATIC DATA CLEANING SUGGESTIONS
st.divider()
st.header("💡 Automatic Data Cleaning Suggestions")

suggestions = []

# Missing Values
missing_total = int(cleaned_df.isnull().sum().sum())

if missing_total > 0:
    suggestions.append({
        "Issue": "Missing Values",
        "Count": missing_total,
        "Suggestion": "Use Mean, Median or Mode to fill missing values."
    })

# Duplicate Rows
duplicate_total = int(cleaned_df.duplicated().sum())

if duplicate_total > 0:
    suggestions.append({
        "Issue": "Duplicate Rows",
        "Count": duplicate_total,
        "Suggestion": "Remove duplicate rows."
    })

# Empty Columns
empty_cols = [
    col for col in cleaned_df.columns
    if cleaned_df[col].isnull().all()
]

if empty_cols:
    suggestions.append({
        "Issue": "Empty Columns",
        "Count": len(empty_cols),
        "Suggestion": "Review and remove empty columns."
    })

# Unnamed Columns
unnamed_cols = [
    col for col in cleaned_df.columns
    if str(col).startswith("Unnamed:")
]

if unnamed_cols:
    suggestions.append({
        "Issue": "Unwanted Columns",
        "Count": len(unnamed_cols),
        "Suggestion": "Review and remove Unnamed columns."
    })

# Outliers
numeric_cols = cleaned_df.select_dtypes(
    include=["number"]
).columns.tolist()

outlier_total = 0

for col in numeric_cols:
    values = cleaned_df[col].dropna()

    if len(values) >= 4:
        q1 = values.quantile(0.25)
        q3 = values.quantile(0.75)
        iqr = q3 - q1

        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr

        outlier_total += int(
            ((values < lower) | (values > upper)).sum()
        )

if outlier_total > 0:
    suggestions.append({
        "Issue": "Outliers",
        "Count": outlier_total,
        "Suggestion": "Review unusual numeric values."
    })

# DISPLAY SUGGESTIONS
if suggestions:
    st.subheader("📋 Recommended Cleaning Actions")

    suggestions_df = pd.DataFrame(suggestions)
    st.dataframe(suggestions_df, use_container_width=True)

    st.info(
        "These suggestions are generated automatically. "
        "Apply cleaning operations only when you approve them."
    )
else:
    st.success("No common data cleaning issues detected!")

# UNWANTED COLUMN DETECTION
st.header("🗑️ Unwanted Column Detection")

unwanted_columns = [
    col for col in cleaned_df.columns
    if str(col).startswith("Unnamed:")
    or cleaned_df[col].isnull().all()
]

if unwanted_columns:

    st.write("Detected columns:")
    st.write(unwanted_columns)

    selected_unwanted = st.multiselect(
        "Select columns you want to remove",
        options=unwanted_columns,
        key="unwanted_columns_select"
    )

    if st.button("Remove Selected Columns"):

        if selected_unwanted:

            before_cols = cleaned_df.shape[1]

            cleaned_df = cleaned_df.drop(
                columns=selected_unwanted
            ).copy()

            removed_count = before_cols - cleaned_df.shape[1]

            st.session_state.working_cleaning_df = cleaned_df

            st.session_state.cleaning_report.append({
                "Operation": "Unwanted Column Removal",
                "Details": f"Removed columns: {', '.join(map(str, selected_unwanted))}",
                "Records Changed": removed_count
            })

            st.success(f"{removed_count} columns removed!")
            st.rerun()

        else:
            st.warning("Please select at least one column.")

else:
    st.success("No empty or Unnamed columns detected.")

# DUPLICATE REMOVAL
st.divider()
st.header("🧹 Data Cleaning Operations")

st.subheader("1. Remove Duplicate Rows")

duplicate_count = cleaned_df.duplicated().sum()

st.write(f"Duplicate rows found: **{duplicate_count}**")

if st.button("Remove Duplicate Rows"):

    if duplicate_count > 0:

        before_rows = cleaned_df.shape[0]

        cleaned_df = cleaned_df.drop_duplicates().copy()

        removed_rows = before_rows - cleaned_df.shape[0]

        st.session_state.working_cleaning_df = cleaned_df

        st.session_state.cleaning_report.append({
            "Operation": "Duplicate Removal",
            "Details": "Removed duplicate rows",
            "Records Changed": removed_rows
        })

        st.success(f"{removed_rows} duplicate rows removed!")
        st.rerun()

    else:
        st.info("No duplicate rows found.")

# MISSING VALUE CLEANING
st.divider()
st.subheader("2. Handle Missing Values")

method = st.selectbox(
    "Select Cleaning Method",
    ["Mean", "Median", "Mode", "Remove Missing Rows"]
)

if st.button("Apply Missing Value Cleaning"):

    # Save original data before first missing value operation
    if st.session_state.get("missing_value_source") != source_name:
        st.session_state.missing_value_base_df = cleaned_df.copy()
        st.session_state.missing_value_source = source_name

    # Always start from the same base dataset
    cleaned_df = st.session_state.missing_value_base_df.copy()

    changed_details = []
    records_changed = 0

    if method == "Remove Missing Rows":

        before_rows = cleaned_df.shape[0]
        cleaned_df = cleaned_df.dropna().copy()
        records_changed = before_rows - cleaned_df.shape[0]

        changed_details.append(
            f"Removed {records_changed} rows containing missing values"
        )

    else:

        for col in cleaned_df.columns:

            missing_count = cleaned_df[col].isnull().sum()

            if missing_count == 0:
                continue

            if pd.api.types.is_numeric_dtype(cleaned_df[col]):

                if method == "Mean":
                    fill_value = cleaned_df[col].mean()

                elif method == "Median":
                    fill_value = cleaned_df[col].median()

                else:
                    mode_values = cleaned_df[col].mode()
                    if mode_values.empty:
                        continue
                    fill_value = mode_values.iloc[0]

            else:

                if method != "Mode":
                    continue

                mode_values = cleaned_df[col].mode()

                if mode_values.empty:
                    continue

                fill_value = mode_values.iloc[0]

            if pd.isna(fill_value):
                continue

            cleaned_df[col] = cleaned_df[col].fillna(fill_value)

            records_changed += missing_count

            changed_details.append(
                f"{col}: Filled {missing_count} missing values using {method} ({fill_value})"
            )

    st.session_state.working_cleaning_df = cleaned_df

    # Replace previous Missing Value Cleaning report
    st.session_state.cleaning_report = [
        item for item in st.session_state.cleaning_report
        if item["Operation"] != "Missing Value Cleaning"
    ]

    if changed_details:

        st.session_state.cleaning_report.append({
            "Operation": "Missing Value Cleaning",
            "Details": "; ".join(changed_details),
            "Records Changed": records_changed
        })

        st.success(f"{method} applied successfully!")

    else:
        st.info("No applicable missing values were found.")

    st.rerun()

# CLEANING REPORT
st.divider()
st.header("📑 Cleaning Report")

if st.session_state.cleaning_report:

    report_df = pd.DataFrame(
        st.session_state.cleaning_report
    )

    st.dataframe(report_df, use_container_width=True)

    total_changes = sum(
        item["Records Changed"]
        for item in st.session_state.cleaning_report  
    )

    st.metric("Total Records / Columns Changed", total_changes)

else:
    st.info(
        "No cleaning operation applied yet. "
        "Apply a cleaning operation to see the report."
    )

# BEFORE AND AFTER
st.divider()
st.header("🔎 Before & After Cleaning")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Before Cleaning")
    st.write(f"Rows: {original_df.shape[0]}")
    st.write(f"Columns: {original_df.shape[1]}")
    st.write(f"Missing Values: {original_df.isnull().sum().sum()}")
    st.write(f"Duplicates: {original_df.duplicated().sum()}")

with col2:
    st.subheader("After Cleaning")
    st.write(f"Rows: {cleaned_df.shape[0]}")
    st.write(f"Columns: {cleaned_df.shape[1]}")
    st.write(f"Missing Values: {cleaned_df.isnull().sum().sum()}")
    st.write(f"Duplicates: {cleaned_df.duplicated().sum()}")

st.subheader("Cleaned Dataset Preview")
st.dataframe(cleaned_df, use_container_width=True)

# UPDATE HOME DASHBOARD DATASET
if source == "Home Dashboard Dataset":

    st.divider()
    st.subheader("🏠 Update Home Dashboard")

    st.write(
        "Click below only when you want to replace "
        "the Home Dashboard dataset with this cleaned data."
    )

    if st.button("Update Home Dataset"):

        st.session_state["cleaned_df"] = cleaned_df.copy()

        st.success("Home Dashboard Dataset Updated Successfully!")

# DOWNLOAD
st.divider()
st.header("⬇️ Download Cleaned Dataset")

csv_data = cleaned_df.to_csv(index=False).encode("utf-8")

st.download_button(
    "Download Cleaned CSV",
    data=csv_data,
    file_name="cleaned_dataset.csv",
    mime="text/csv"
)

excel_buffer = io.BytesIO()

cleaned_df.to_excel(
    excel_buffer,
    index=False,
    engine="openpyxl"
)

st.download_button(
    "Download Cleaned Excel",
    data=excel_buffer.getvalue(),
    file_name="cleaned_dataset.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)

# RESET CLEANING
st.divider()

if st.button("Reset Cleaning to Original Dataset"):

    st.session_state.working_cleaning_df = original_df.copy()
    st.session_state.cleaning_report = []

    st.success("Cleaning Reset Successfully!")
    st.rerun()
