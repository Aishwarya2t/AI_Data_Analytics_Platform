import streamlit as st
import re

st.set_page_config(
    page_title="AI Advanced SQL Assistant",
    page_icon="🗄️",
    layout="wide"
)

st.title("🗄️ AI Advanced SQL Assistant")
st.write("Learn, Generate and Understand MySQL Queries")
st.caption("Learning and query-generation tool. Queries are generated for learning; they are not executed on a live database.")
st.divider()

# ---------------------------------------------------------
# SQL TOPICS
# ---------------------------------------------------------

topics = {
    "SELECT": (
        "SELECT retrieves data from a table.",
        "SELECT * FROM employees;",
        [
            ("SELECT", "SQL command used to retrieve data."),
            ("*", "Selects all columns."),
            ("FROM", "Specifies the table from which data is retrieved."),
            ("employees", "Name of the table.")
        ],
        "Displays every column and every row from the employees table."
    ),
    "WHERE": (
        "WHERE filters records based on a condition.",
        "SELECT * FROM employees WHERE salary > 30000;",
        [
            ("WHERE", "Filters rows using a condition."),
            ("salary", "Column being checked."),
            (">", "Greater-than comparison operator."),
            ("30000", "Value used in the condition.")
        ],
        "Displays employees whose salary is greater than 30000."
    ),
    "ORDER BY": (
        "ORDER BY sorts records in ascending or descending order.",
        "SELECT * FROM employees ORDER BY salary DESC;",
        [
            ("ORDER BY", "Sorts the result."),
            ("salary", "Column used for sorting."),
            ("DESC", "Descending order: highest to lowest.")
        ],
        "Displays employees from the highest salary to the lowest salary."
    ),
    "GROUP BY": (
        "GROUP BY groups rows that have the same value in selected columns.",
        "SELECT department, COUNT(*) FROM employees GROUP BY department;",
        [
            ("department", "Column whose values form groups."),
            ("COUNT(*)", "Counts rows in each group."),
            ("GROUP BY", "Creates one group for each department.")
        ],
        "Counts how many employees are in each department."
    ),
    "HAVING": (
        "HAVING filters groups after GROUP BY. WHERE normally filters individual rows.",
        """SELECT department, COUNT(*)
FROM employees
GROUP BY department
HAVING COUNT(*) > 5;""",
        [
            ("GROUP BY department", "Creates one group for each department."),
            ("HAVING", "Filters the groups."),
            ("COUNT(*)", "Counts employees in each department."),
            ("> 5", "Keeps groups with more than five employees.")
        ],
        "Shows only departments that have more than five employees."
    ),
    "INNER JOIN": (
        "INNER JOIN returns rows with matching values in both tables.",
        """SELECT e.name, d.department_name
FROM employees e
INNER JOIN departments d
ON e.department_id = d.department_id;""",
        [
            ("employees e", "Employees table; e is its short alias."),
            ("INNER JOIN", "Combines matching rows from two tables."),
            ("departments d", "Departments table; d is its short alias."),
            ("ON", "Specifies how the two tables are related."),
            ("department_id", "Column used to match the tables.")
        ],
        "Shows employee names with their matching department names."
    ),
    "LEFT JOIN": (
        "LEFT JOIN returns every row from the left table and matching rows from the right table. Non-matches on the right become NULL.",
        """SELECT e.name, d.department_name
FROM employees e
LEFT JOIN departments d
ON e.department_id = d.department_id;""",
        [
            ("LEFT JOIN", "Keeps all rows from the left table."),
            ("ON", "Defines the matching condition."),
            ("NULL", "Appears for right-table columns when no match exists.")
        ],
        "Shows all employees, including employees who do not have a matching department."
    ),
    "RIGHT JOIN": (
        "RIGHT JOIN returns every row from the right table and matching rows from the left table.",
        """SELECT e.name, d.department_name
FROM employees e
RIGHT JOIN departments d
ON e.department_id = d.department_id;""",
        [
            ("RIGHT JOIN", "Keeps all rows from the right table."),
            ("ON", "Defines the matching condition.")
        ],
        "Shows all departments, including departments that have no matching employee."
    ),
    "SELF JOIN": (
        "A SELF JOIN joins a table to itself, for example employees and their managers.",
        """SELECT e.name, m.name AS manager
FROM employees e
JOIN employees m
ON e.manager_id = m.employee_id;""",
        [
            ("employees e", "First use of the employees table, representing employees."),
            ("employees m", "Second use of the same table, representing managers."),
            ("AS manager", "Gives the output column the name manager."),
            ("ON", "Matches an employee's manager_id with a manager's employee_id.")
        ],
        "Shows each employee with the name of their manager."
    ),
    "CROSS JOIN": (
        "CROSS JOIN returns every possible combination of rows from two tables.",
        "SELECT * FROM employees CROSS JOIN departments;",
        [
            ("CROSS JOIN", "Creates all combinations of rows from both tables.")
        ],
        "If employees has 3 rows and departments has 4 rows, the result has 12 combinations."
    ),
    "SUBQUERY": (
        "A subquery is a query placed inside another query.",
        """SELECT * FROM employees
WHERE salary > (SELECT AVG(salary) FROM employees);""",
        [
            ("SELECT AVG(salary)", "Calculates the average salary."),
            ("( ... )", "Parentheses contain the inner query (subquery)."),
            ("WHERE salary >", "Keeps employees whose salary is greater than the returned average.")
        ],
        "Shows employees whose salary is above the overall average salary."
    ),
    "CTE": (
        "A Common Table Expression (CTE) creates a named temporary result using WITH for one statement.",
        """WITH high_salary AS (
    SELECT * FROM employees WHERE salary > 30000
)
SELECT * FROM high_salary;""",
        [
            ("WITH", "Starts the CTE."),
            ("high_salary", "Name given to the CTE."),
            ("AS", "Introduces the CTE query."),
            ("SELECT ...", "Creates the temporary result."),
            ("FROM high_salary", "Reads from the named CTE.")
        ],
        "Creates a named result of employees earning more than 30000, then displays it."
    ),
    "ROW_NUMBER": (
        "ROW_NUMBER assigns a unique sequential number to each row in a window.",
        """SELECT name, salary,
ROW_NUMBER() OVER (ORDER BY salary DESC) AS row_num
FROM employees;""",
        [
            ("ROW_NUMBER()", "Assigns a unique row number."),
            ("OVER", "Defines the window used by the function."),
            ("ORDER BY salary DESC", "Numbers rows from highest salary to lowest."),
            ("AS row_num", "Names the calculated column row_num.")
        ],
        "Displays employees with a unique row number based on salary order."
    ),
    "RANK": (
        "RANK gives tied values the same rank and leaves gaps after ties.",
        """SELECT name, salary,
RANK() OVER (ORDER BY salary DESC) AS employee_rank
FROM employees;""",
        [
            ("RANK()", "Calculates ranking; tied values share a rank."),
            ("OVER", "Defines the ranking window."),
            ("ORDER BY salary DESC", "Ranks the highest salary first.")
        ],
        "Ranks employees by salary. If two employees tie at rank 1, the next rank is 3."
    ),
    "DENSE_RANK": (
        "DENSE_RANK gives tied values the same rank without leaving gaps.",
        """SELECT name, salary,
DENSE_RANK() OVER (ORDER BY salary DESC) AS employee_rank
FROM employees;""",
        [
            ("DENSE_RANK()", "Calculates ranks without gaps."),
            ("ORDER BY salary DESC", "Ranks the highest salary first.")
        ],
        "If two employees tie at rank 1, the next rank is 2."
    ),
    "LEAD": (
        "LEAD accesses a value from a following row in the window order.",
        """SELECT name, salary,
LEAD(salary) OVER (ORDER BY salary) AS next_salary
FROM employees;""",
        [
            ("LEAD(salary)", "Gets the salary from the following row."),
            ("OVER", "Defines the window."),
            ("ORDER BY salary", "Defines which row is considered next."),
            ("AS next_salary", "Names the output column.")
        ],
        "Shows each employee salary and the next salary in ascending salary order."
    ),
    "LAG": (
        "LAG accesses a value from a previous row in the window order.",
        """SELECT name, salary,
LAG(salary) OVER (ORDER BY salary) AS previous_salary
FROM employees;""",
        [
            ("LAG(salary)", "Gets the salary from the previous row."),
            ("ORDER BY salary", "Defines the row order.")
        ],
        "Shows each employee salary and the previous salary in ascending salary order."
    ),
    "STORED PROCEDURE": (
        "A stored procedure is a saved group of SQL statements that can be called when needed.",
        """DELIMITER //
CREATE PROCEDURE GetEmployees()
BEGIN
    SELECT * FROM employees;
END //
DELIMITER ;

CALL GetEmployees();""",
        [
            ("CREATE PROCEDURE", "Creates a stored procedure."),
            ("GetEmployees()", "Procedure name and its parameter list (empty here)."),
            ("BEGIN ... END", "Contains the statements in the procedure."),
            ("CALL", "Runs the stored procedure.")
        ],
        "Creates and calls a procedure that returns all employees. DELIMITER is a MySQL client command."
    ),
    "TRIGGER": (
        "A trigger runs automatically when a specified event occurs on a table.",
        """CREATE TRIGGER before_employee_insert
BEFORE INSERT ON employees
FOR EACH ROW
SET NEW.name = TRIM(NEW.name);""",
        [
            ("CREATE TRIGGER", "Creates a trigger."),
            ("BEFORE INSERT", "Runs before a new row is inserted."),
            ("ON employees", "Specifies the table."),
            ("FOR EACH ROW", "Runs for each affected row."),
            ("NEW.name", "Refers to the new row's name value."),
            ("TRIM()", "Removes spaces from the beginning and end.")
        ],
        "Removes extra leading and trailing spaces from an employee name before insertion."
    ),
    "VIEW": (
        "A view is a virtual table defined by a SELECT query.",
        """CREATE VIEW high_salary_employees AS
SELECT * FROM employees
WHERE salary > 30000;""",
        [
            ("CREATE VIEW", "Creates a view."),
            ("high_salary_employees", "Name of the view."),
            ("AS", "Introduces the SELECT query that defines the view.")
        ],
        "Creates a reusable view containing employees whose salary is greater than 30000."
    ),
    "INDEX": (
        "An index can improve lookup speed, but it uses storage and can add cost to writes.",
        "CREATE INDEX idx_employee_name ON employees(name);",
        [
            ("CREATE INDEX", "Creates an index."),
            ("idx_employee_name", "Name of the index."),
            ("ON employees(name)", "Creates it on the name column of employees.")
        ],
        "Creates an index on employee names to help suitable searches and lookups."
    ),
    "PRIMARY KEY": (
        "A PRIMARY KEY uniquely identifies each row. It cannot contain NULL values.",
        "CREATE TABLE employees (id INT PRIMARY KEY, name VARCHAR(50));",
        [
            ("PRIMARY KEY", "Declares a column or set of columns as the unique row identifier."),
            ("id INT", "Creates an integer column named id."),
            ("VARCHAR(50)", "Creates text that can contain up to 50 characters.")
        ],
        "Creates an employees table where id uniquely identifies each employee."
    ),
    "FOREIGN KEY": (
        "A FOREIGN KEY enforces a relationship to a key in another table.",
        """CREATE TABLE orders (
    order_id INT PRIMARY KEY,
    customer_id INT,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);""",
        [
            ("FOREIGN KEY", "Declares a relationship column."),
            ("customer_id", "Column in the orders table."),
            ("REFERENCES", "Points to the parent table and its key.")
        ],
        "Ensures each non-NULL customer_id in orders refers to a matching customer key."
    ),
    "DUPLICATES": (
        "GROUP BY and HAVING can identify repeated values.",
        """SELECT email, COUNT(*) AS total
FROM employees
GROUP BY email
HAVING COUNT(*) > 1;""",
        [
            ("GROUP BY email", "Groups rows with the same email."),
            ("COUNT(*)", "Counts rows in each email group."),
            ("HAVING COUNT(*) > 1", "Keeps groups where an email appears more than once.")
        ],
        "Lists email values that appear more than once."
    ),
    "LIMIT": (
        "LIMIT restricts how many rows are returned.",
        "SELECT * FROM employees LIMIT 5;",
        [
            ("LIMIT", "Sets the maximum number of rows returned."),
            ("5", "Returns up to five rows.")
        ],
        "Returns up to five rows from employees. Without ORDER BY, which rows appear is not guaranteed."
    ),
    "OFFSET": (
        "OFFSET skips a number of rows before returning results. It is commonly used with LIMIT.",
        "SELECT * FROM employees ORDER BY employee_id LIMIT 5 OFFSET 5;",
        [
            ("ORDER BY employee_id", "Makes the row order predictable when employee_id is unique."),
            ("LIMIT 5", "Returns up to five rows."),
            ("OFFSET 5", "Skips the first five rows.")
        ],
        "Skips the first five ordered rows and returns the next five."
    ),
    "DISTINCT": (
        "DISTINCT removes duplicate result rows for the selected columns.",
        "SELECT DISTINCT department FROM employees;",
        [
            ("DISTINCT", "Returns unique combinations of selected column values."),
            ("department", "Column whose unique values are displayed.")
        ],
        "Displays each department once."
    ),
    "INSERT": (
        "INSERT INTO adds a new row to a table.",
        "INSERT INTO employees (name, salary) VALUES ('Asha', 35000);",
        [
            ("INSERT INTO", "Adds a row to a table."),
            ("employees", "Target table."),
            ("(name, salary)", "Columns receiving values."),
            ("VALUES", "Introduces the values to insert."),
            ("'Asha', 35000", "Values inserted into the listed columns.")
        ],
        "Adds an employee named Asha with salary 35000. Ensure required columns have valid values."
    ),
    "UPDATE": (
        "UPDATE changes existing rows. Use WHERE carefully to avoid changing every row.",
        "UPDATE employees SET salary = 40000 WHERE employee_id = 101;",
        [
            ("UPDATE employees", "Specifies the table to change."),
            ("SET", "Introduces the new column value."),
            ("salary = 40000", "Sets salary to 40000."),
            ("WHERE", "Selects which rows should be changed."),
            ("employee_id = 101", "Targets the employee whose ID is 101.")
        ],
        "Changes the salary of employee 101 to 40000."
    ),
    "DELETE": (
        "DELETE removes rows. Use WHERE carefully; without WHERE, all rows are removed.",
        "DELETE FROM employees WHERE employee_id = 101;",
        [
            ("DELETE FROM", "Removes rows from a table."),
            ("employees", "Target table."),
            ("WHERE", "Limits which rows are deleted."),
            ("employee_id = 101", "Targets the row with employee ID 101.")
        ],
        "Deletes the employee row with ID 101."
    ),
    "CASE WHEN": (
        "CASE WHEN returns a value based on conditions, similar to if/else logic.",
        """SELECT name, salary,
CASE
    WHEN salary >= 50000 THEN 'High'
    WHEN salary >= 30000 THEN 'Medium'
    ELSE 'Low'
END AS salary_category
FROM employees;""",
        [
            ("CASE", "Starts conditional logic."),
            ("WHEN", "Introduces a condition."),
            ("THEN", "Gives the value when the condition is true."),
            ("ELSE", "Gives a default value when no earlier condition is true."),
            ("END", "Ends the CASE expression."),
            ("AS salary_category", "Names the calculated output column.")
        ],
        "Labels each employee salary as High, Medium, or Low."
    ),
    "UNION": (
        "UNION combines results from two SELECT statements and removes duplicate rows. Both SELECTs need compatible columns.",
        """SELECT city FROM customers
UNION
SELECT city FROM suppliers;""",
        [
            ("UNION", "Combines result sets and removes duplicate rows."),
            ("SELECT city", "Both queries return one compatible city column.")
        ],
        "Returns a distinct list of cities found in customers or suppliers."
    ),
    "UNION ALL": (
        "UNION ALL combines results and keeps duplicate rows. Both SELECTs need compatible columns.",
        """SELECT city FROM customers
UNION ALL
SELECT city FROM suppliers;""",
        [
            ("UNION ALL", "Combines result sets and keeps duplicates."),
            ("SELECT city", "Both queries return a compatible city column.")
        ],
        "Returns all city rows from both tables, including repeated city values."
    ),
    "AGGREGATE FUNCTIONS": (
        "Aggregate functions calculate one result from multiple rows, often with GROUP BY.",
        "SELECT COUNT(*), SUM(salary), AVG(salary), MIN(salary), MAX(salary) FROM employees;",
        [
            ("COUNT(*)", "Counts rows."),
            ("SUM(salary)", "Adds salary values."),
            ("AVG(salary)", "Calculates the average salary."),
            ("MIN(salary)", "Finds the smallest salary."),
            ("MAX(salary)", "Finds the largest salary.")
        ],
        "Returns employee count, total salary, average salary, minimum salary, and maximum salary."
    ),
    "DATE FUNCTIONS": (
        "MySQL date functions extract or calculate information from date values.",
        "SELECT name, YEAR(hire_date) AS hire_year FROM employees;",
        [
            ("YEAR(hire_date)", "Extracts the year from hire_date."),
            ("AS hire_year", "Names the output column hire_year.")
        ],
        "Displays each employee name and the year they were hired."
    )
}

# ---------------------------------------------------------
# HELPER: WORD-BY-WORD QUERY EXPLANATION
# ---------------------------------------------------------

def show_query_explanation(query):
    st.subheader("🔍 Query Explanation – Word by Word")

    common_words = {
        "SELECT": "Retrieves data.",
        "FROM": "Specifies the source table.",
        "WHERE": "Filters rows using a condition.",
        "ORDER": "Part of ORDER BY; sorts the result.",
        "BY": "Introduces the column used for sorting or grouping.",
        "GROUP": "Part of GROUP BY; groups rows.",
        "HAVING": "Filters grouped results.",
        "LIMIT": "Limits the number of returned rows.",
        "OFFSET": "Skips rows before returning results.",
        "DISTINCT": "Removes duplicate result rows.",
        "INSERT": "Adds new data.",
        "INTO": "Specifies the target table.",
        "VALUES": "Introduces values to insert.",
        "UPDATE": "Changes existing rows.",
        "SET": "Specifies new column values.",
        "DELETE": "Removes rows.",
        "JOIN": "Combines related rows from tables.",
        "INNER": "Keeps matching rows from both tables.",
        "LEFT": "Keeps all rows from the left table.",
        "RIGHT": "Keeps all rows from the right table.",
        "ON": "Defines a join matching condition.",
        "AS": "Gives an alias (temporary output name).",
        "COUNT": "Counts rows or non-NULL values.",
        "SUM": "Adds numeric values.",
        "AVG": "Calculates an average.",
        "MIN": "Finds the smallest value.",
        "MAX": "Finds the largest value.",
        "AND": "Requires both conditions to be true.",
        "OR": "Requires at least one condition to be true.",
        "NOT": "Reverses a condition.",
        "IN": "Checks whether a value is in a list or query result.",
        "BETWEEN": "Checks whether a value is within a range, inclusive.",
        "LIKE": "Matches a text pattern.",
        "IS": "Used in tests such as IS NULL.",
        "NULL": "Represents a missing or unknown value.",
        "ASC": "Ascending order.",
        "DESC": "Descending order.",
        "UNION": "Combines SELECT results and removes duplicates.",
        "CASE": "Starts conditional logic.",
        "WHEN": "Introduces a condition in CASE.",
        "THEN": "Provides the result for a true CASE condition.",
        "ELSE": "Provides the default CASE result.",
        "END": "Ends CASE logic.",
        "WITH": "Starts a Common Table Expression (CTE).",
        "OVER": "Defines a window for a window function.",
        "PARTITION": "Divides rows into groups for a window function.",
        "ROW_NUMBER": "Assigns a unique row number.",
        "RANK": "Assigns ranks and leaves gaps after ties.",
        "DENSE_RANK": "Assigns ranks without gaps."
    }

    lines = [line.strip() for line in query.splitlines() if line.strip()]
    for line in lines:
        st.markdown(f"**Query line:** `{line}`")
        tokens = re.findall(r"[A-Za-z_][A-Za-z0-9_]*|>=|<=|<>|!=|=|>|<|\*|\d+|'[^']*'|\S", line)
        explanations = []
        for token in tokens:
            upper = token.upper()
            if upper in common_words:
                meaning = common_words[upper]
            elif token in (";", ",", "(", ")"):
                meaning = {
                    ";": "Ends the SQL statement.",
                    ",": "Separates columns or values.",
                    "(": "Starts a function, list, or grouped expression.",
                    ")": "Closes the function, list, or grouped expression."
                }[token]
            elif token == "*":
                meaning = "All columns (after SELECT) or multiplication, depending on context."
            elif token in (">", "<", ">=", "<=", "=", "!=", "<>"):
                meaning = "Comparison operator used to compare values."
            elif token.isdigit():
                meaning = "Numeric value."
            elif token.startswith("'") and token.endswith("'"):
                meaning = "Text/string value."
            elif token in (".",):
                meaning = "Punctuation."
            else:
                meaning = "Table name, column name, alias, or identifier used in this query."
            explanations.append(f"- `{token}` — {meaning}")
        st.markdown("\n".join(explanations))

# ---------------------------------------------------------
# 1. SQL LEARNING ASSISTANT
# ---------------------------------------------------------

st.header("📚 1. SQL Learning Assistant")
selected_topic = st.selectbox("Select SQL Topic", list(topics.keys()))

explanation, query, word_details, purpose = topics[selected_topic]
st.info(explanation)
st.code(query, language="sql")
st.markdown("**What does this query do?**")
st.write(purpose)
st.markdown("**Important words and clauses:**")
for word, meaning in word_details:
    st.markdown(f"- **{word}** — {meaning}")

with st.expander("Show automatic line-by-line query explanation"):
    show_query_explanation(query)

st.divider()

# ---------------------------------------------------------
# 2. SQL QUESTION ASSISTANT
# ---------------------------------------------------------

st.header("🤖 2. Ask SQL Questions")
question = st.text_input(
    "Enter your SQL question",
    placeholder="Example: Explain CTE or What is the use of LIMIT?"
)

if st.button("Get SQL Answer"):
    q = question.lower().strip()
    matched = next((topic for topic in topics if topic.lower() in q), None)

    if not q:
        st.warning("Please enter a question.")
    elif matched:
        exp, sample_query, details, purpose_text = topics[matched]
        st.success(exp)
        st.code(sample_query, language="sql")
        st.write("**Purpose:**", purpose_text)
        for word, meaning in details:
            st.markdown(f"- **{word}** — {meaning}")
    elif "window function" in q:
        st.info("Window functions calculate values across related rows without combining those rows into one result row.")
        st.code("SELECT name, salary, RANK() OVER (ORDER BY salary DESC) AS employee_rank FROM employees;", language="sql")
        show_query_explanation("SELECT name, salary, RANK() OVER (ORDER BY salary DESC) AS employee_rank FROM employees;")
    elif "join" in q:
        st.info("JOIN combines related data from multiple tables. Choose INNER JOIN, LEFT JOIN, RIGHT JOIN, SELF JOIN or CROSS JOIN in the learning section.")
    else:
        st.warning("Question not supported by this keyword-based assistant yet. Try a topic name from the SQL Learning Assistant.")

st.caption("Note: This assistant uses built-in topic matching. It is not connected to a live AI model.")
st.divider()

# ---------------------------------------------------------
# 3. SQL QUERY GENERATOR
# ---------------------------------------------------------

st.header("⚙️ 3. SQL Query Generator")
table_name = st.text_input("Enter Table Name", "employees", key="generator_table")

operation = st.selectbox(
    "Select Operation",
    [
        "SELECT ALL", "SELECT COLUMNS", "WHERE", "ORDER BY", "GROUP BY",
        "LIMIT & OFFSET", "DISTINCT", "INSERT", "UPDATE", "DELETE",
        "CASE WHEN", "UNION", "UNION ALL"
    ]
)

generated_query = ""

if operation == "SELECT COLUMNS":
    columns = st.text_input("Enter Columns (comma separated)", "name, salary")
elif operation == "WHERE":
    condition = st.text_input("Enter Condition", "salary > 30000")
elif operation == "ORDER BY":
    sort_column = st.text_input("Enter Column", "salary")
    sort_order = st.selectbox("Sort Order", ["ASC", "DESC"])
elif operation == "GROUP BY":
    group_column = st.text_input("Enter Group Column", "department")
    aggregate = st.selectbox("Aggregate Function", ["COUNT", "SUM", "AVG", "MAX", "MIN"])
    value_column = st.text_input("Enter Numeric Column", "salary")
elif operation == "LIMIT & OFFSET":
    limit_value = st.number_input("Number of rows (LIMIT)", min_value=1, value=5, step=1)
    offset_value = st.number_input("Number of rows to skip (OFFSET)", min_value=0, value=0, step=1)
    order_column = st.text_input("Order by column (recommended)", "employee_id")
elif operation == "DISTINCT":
    distinct_column = st.text_input("Enter Column for unique values", "department")
elif operation == "INSERT":
    insert_columns = st.text_input("Columns (comma separated)", "name, salary")
    insert_values = st.text_input("Values (comma separated; text in single quotes)", "'Asha', 35000")
elif operation == "UPDATE":
    update_column = st.text_input("Column to update", "salary")
    update_value = st.text_input("New value (text in single quotes)", "40000")
    update_condition = st.text_input("WHERE condition", "employee_id = 101")
elif operation == "DELETE":
    delete_condition = st.text_input("WHERE condition (required)", "employee_id = 101")
elif operation == "CASE WHEN":
    case_column = st.text_input("Column to check", "salary")
    case_alias = st.text_input("Output column name", "salary_category")
    high_value = st.number_input("High threshold", value=50000, step=1000)
    medium_value = st.number_input("Medium threshold", value=30000, step=1000)
elif operation in ("UNION", "UNION ALL"):
    first_table = st.text_input("First table", "customers")
    second_table = st.text_input("Second table", "suppliers")
    union_column = st.text_input("Common column name", "city")

if st.button("Generate SQL Query"):
    if not table_name.strip():
        st.warning("Enter a table name.")
    elif operation == "SELECT ALL":
        generated_query = f"SELECT * FROM {table_name};"
    elif operation == "SELECT COLUMNS":
        generated_query = f"SELECT {columns} FROM {table_name};"
    elif operation == "WHERE":
        generated_query = f"SELECT * FROM {table_name} WHERE {condition};"
    elif operation == "ORDER BY":
        generated_query = f"SELECT * FROM {table_name} ORDER BY {sort_column} {sort_order};"
    elif operation == "GROUP BY":
        generated_query = f"SELECT {group_column}, {aggregate}({value_column}) FROM {table_name} GROUP BY {group_column};"
    elif operation == "LIMIT & OFFSET":
        generated_query = f"SELECT * FROM {table_name} ORDER BY {order_column} LIMIT {int(limit_value)} OFFSET {int(offset_value)};"
    elif operation == "DISTINCT":
        generated_query = f"SELECT DISTINCT {distinct_column} FROM {table_name};"
    elif operation == "INSERT":
        if not insert_columns.strip() or not insert_values.strip():
            st.warning("Enter both columns and values.")
        else:
            generated_query = f"INSERT INTO {table_name} ({insert_columns}) VALUES ({insert_values});"
    elif operation == "UPDATE":
        if not update_condition.strip():
            st.warning("WHERE condition is required for this generator. Check it carefully before running an UPDATE.")
        else:
            generated_query = f"UPDATE {table_name} SET {update_column} = {update_value} WHERE {update_condition};"
    elif operation == "DELETE":
        if not delete_condition.strip():
            st.warning("WHERE condition is required. This generator does not create a DELETE without WHERE.")
        else:
            generated_query = f"DELETE FROM {table_name} WHERE {delete_condition};"
    elif operation == "CASE WHEN":
        if medium_value > high_value:
            st.warning("Medium threshold should be less than or equal to the High threshold.")
        else:
            generated_query = (
                f"SELECT *, CASE WHEN {case_column} >= {int(high_value)} THEN 'High' "
                f"WHEN {case_column} >= {int(medium_value)} THEN 'Medium' "
                f"ELSE 'Low' END AS {case_alias} FROM {table_name};"
            )
    elif operation == "UNION":
        generated_query = f"SELECT {union_column} FROM {first_table} UNION SELECT {union_column} FROM {second_table};"
    elif operation == "UNION ALL":
        generated_query = f"SELECT {union_column} FROM {first_table} UNION ALL SELECT {union_column} FROM {second_table};"

    if generated_query:
        st.success("SQL query generated successfully.")
        st.code(generated_query, language="sql")
        with st.expander("Explain this generated query word by word"):
            show_query_explanation(generated_query)
        st.warning("Review the table/column names and values before using the query. UPDATE and DELETE can change or remove data.")

st.divider()

# ---------------------------------------------------------
# 4. SQL PRACTICE: 150 QUESTION VARIATIONS
# ---------------------------------------------------------

st.header("📝 4. SQL Practice Questions")
st.write("Choose a level and practise. Each question includes the correct answer and an explanation.")

question_templates = [
    "Which SQL command is used to {task}?",
    "In SQL, what should you use to {task}?",
    "Choose the correct SQL concept to {task}.",
    "Which option is correct when you need to {task}?",
    "What is the correct SQL command or clause to {task}?"
]

# 30 core questions × 5 phrasings = 150 practice questions.
core_questions = [
    ("retrieve rows from a table", ["SELECT", "INSERT", "UPDATE", "DELETE"], "SELECT", "SELECT retrieves data from a table.", "SELECT * FROM employees;", "Displays all columns and rows from employees."),
    ("filter individual rows using a condition", ["WHERE", "HAVING", "ORDER BY", "LIMIT"], "WHERE", "WHERE filters rows before grouping.", "SELECT * FROM employees WHERE salary > 30000;", "Shows employees with salary greater than 30000."),
    ("filter grouped results", ["WHERE", "HAVING", "DISTINCT", "JOIN"], "HAVING", "HAVING filters groups, often after GROUP BY.", "SELECT department, COUNT(*) FROM employees GROUP BY department HAVING COUNT(*) > 5;", "Shows departments with more than five employees."),
    ("sort results from highest to lowest", ["ASC", "DESC", "GROUP BY", "WHERE"], "DESC", "DESC means descending order.", "SELECT * FROM employees ORDER BY salary DESC;", "Sorts salary from highest to lowest."),
    ("sort results from lowest to highest", ["DESC", "ASC", "LIMIT", "HAVING"], "ASC", "ASC means ascending order.", "SELECT * FROM employees ORDER BY salary ASC;", "Sorts salary from lowest to highest."),
    ("combine matching rows from two tables", ["INNER JOIN", "CROSS JOIN", "UNION ALL", "DISTINCT"], "INNER JOIN", "INNER JOIN returns rows where the join condition matches in both tables.", "SELECT * FROM employees e INNER JOIN departments d ON e.department_id = d.department_id;", "Returns employees with matching department records."),
    ("keep every row from the left table in a join", ["RIGHT JOIN", "LEFT JOIN", "INNER JOIN", "CROSS JOIN"], "LEFT JOIN", "LEFT JOIN keeps all rows from the left table.", "SELECT * FROM employees e LEFT JOIN departments d ON e.department_id = d.department_id;", "Keeps every employee even if no department match exists."),
    ("create a named temporary result using WITH", ["VIEW", "CTE", "TRIGGER", "INDEX"], "CTE", "A CTE is introduced with WITH.", "WITH high_salary AS (SELECT * FROM employees WHERE salary > 30000) SELECT * FROM high_salary;", "Creates and reads a named temporary result."),
    ("assign a unique sequential number to each row", ["RANK", "DENSE_RANK", "ROW_NUMBER", "COUNT"], "ROW_NUMBER", "ROW_NUMBER gives each row a unique sequential number.", "SELECT name, ROW_NUMBER() OVER (ORDER BY salary DESC) FROM employees;", "Numbers rows in salary order."),
    ("rank values without gaps after ties", ["RANK", "DENSE_RANK", "ROW_NUMBER", "LEAD"], "DENSE_RANK", "DENSE_RANK gives ties the same rank and does not leave gaps.", "SELECT name, DENSE_RANK() OVER (ORDER BY salary DESC) FROM employees;", "If two rows tie at rank 1, the next rank is 2."),
    ("rank values while leaving gaps after ties", ["RANK", "DENSE_RANK", "ROW_NUMBER", "LAG"], "RANK", "RANK leaves gaps after tied ranks.", "SELECT name, RANK() OVER (ORDER BY salary DESC) FROM employees;", "If two rows tie at rank 1, the next rank is 3."),
    ("read a value from the previous row", ["LEAD", "LAG", "RANK", "COUNT"], "LAG", "LAG accesses a value from a previous row in the window order.", "SELECT salary, LAG(salary) OVER (ORDER BY salary) FROM employees;", "Shows the previous salary in the chosen order."),
    ("read a value from the next row", ["LAG", "LEAD", "RANK", "SUM"], "LEAD", "LEAD accesses a value from a following row.", "SELECT salary, LEAD(salary) OVER (ORDER BY salary) FROM employees;", "Shows the next salary in the chosen order."),
    ("count rows", ["SUM", "AVG", "COUNT", "MAX"], "COUNT", "COUNT counts rows or non-NULL values, depending on its argument.", "SELECT COUNT(*) FROM employees;", "Returns the number of rows."),
    ("calculate the average of a numeric column", ["SUM", "AVG", "MIN", "COUNT"], "AVG", "AVG calculates the average of non-NULL numeric values.", "SELECT AVG(salary) FROM employees;", "Returns average salary."),
    ("add numeric values", ["SUM", "AVG", "MIN", "MAX"], "SUM", "SUM adds numeric values.", "SELECT SUM(salary) FROM employees;", "Returns total salary."),
    ("return unique department names", ["ALL", "DISTINCT", "ORDER BY", "HAVING"], "DISTINCT", "DISTINCT removes duplicate result values.", "SELECT DISTINCT department FROM employees;", "Displays each department once."),
    ("limit a result to five rows", ["OFFSET 5", "LIMIT 5", "GROUP BY 5", "HAVING 5"], "LIMIT 5", "LIMIT restricts the number of rows returned.", "SELECT * FROM employees LIMIT 5;", "Returns up to five rows."),
    ("skip the first five rows", ["LIMIT 5", "OFFSET 5", "DISTINCT 5", "WHERE 5"], "OFFSET 5", "OFFSET skips rows before returning the limited result.", "SELECT * FROM employees ORDER BY employee_id LIMIT 5 OFFSET 5;", "Skips five rows and returns the next five."),
    ("add a new row to a table", ["INSERT", "UPDATE", "DELETE", "SELECT"], "INSERT", "INSERT INTO adds a new row.", "INSERT INTO employees (name, salary) VALUES ('Asha', 35000);", "Adds a new employee row."),
    ("change existing data in a table", ["INSERT", "UPDATE", "DELETE", "SELECT"], "UPDATE", "UPDATE changes existing rows; WHERE selects the target rows.", "UPDATE employees SET salary = 40000 WHERE employee_id = 101;", "Changes salary for employee 101."),
    ("remove selected rows from a table", ["INSERT", "UPDATE", "DELETE", "SELECT"], "DELETE", "DELETE removes rows; WHERE limits which rows are removed.", "DELETE FROM employees WHERE employee_id = 101;", "Deletes employee 101."),
    ("write conditional logic in a query", ["CASE WHEN", "ORDER BY", "FOREIGN KEY", "INDEX"], "CASE WHEN", "CASE WHEN returns values based on conditions.", "SELECT name, CASE WHEN salary >= 30000 THEN 'High' ELSE 'Low' END FROM employees;", "Labels salaries as High or Low."),
    ("combine SELECT results and remove duplicates", ["UNION", "UNION ALL", "CROSS JOIN", "LEFT JOIN"], "UNION", "UNION combines compatible SELECT results and removes duplicate rows.", "SELECT city FROM customers UNION SELECT city FROM suppliers;", "Returns unique cities from both tables."),
    ("combine SELECT results and keep duplicates", ["UNION", "UNION ALL", "INNER JOIN", "DISTINCT"], "UNION ALL", "UNION ALL combines results and keeps duplicates.", "SELECT city FROM customers UNION ALL SELECT city FROM suppliers;", "Returns every city row from both tables."),
    ("uniquely identify each row in a table", ["FOREIGN KEY", "PRIMARY KEY", "INDEX", "VIEW"], "PRIMARY KEY", "A primary key uniquely identifies each row and cannot be NULL.", "CREATE TABLE employees (id INT PRIMARY KEY, name VARCHAR(50));", "Creates a table with a unique id key."),
    ("create a relationship to a key in another table", ["PRIMARY KEY", "FOREIGN KEY", "VIEW", "TRIGGER"], "FOREIGN KEY", "A foreign key enforces a relationship with a referenced key.", "FOREIGN KEY (customer_id) REFERENCES customers(customer_id)", "Links an orders customer_id to a customer record."),
    ("create a reusable virtual table based on a query", ["INDEX", "VIEW", "TRIGGER", "PROCEDURE"], "VIEW", "A view is a virtual table defined by a SELECT query.", "CREATE VIEW high_salary AS SELECT * FROM employees WHERE salary > 30000;", "Creates a reusable saved query."),
    ("run saved SQL statements by calling a named routine", ["TRIGGER", "STORED PROCEDURE", "INDEX", "FOREIGN KEY"], "STORED PROCEDURE", "A stored procedure is called explicitly using CALL.", "CALL GetEmployees();", "Runs the stored procedure named GetEmployees."),
    ("find values that occur more than once", ["DISTINCT", "GROUP BY with HAVING", "ORDER BY", "LIMIT"], "GROUP BY with HAVING", "GROUP BY forms groups and HAVING filters groups with repeated values.", "SELECT email, COUNT(*) FROM employees GROUP BY email HAVING COUNT(*) > 1;", "Lists email values appearing more than once.")
]

practice_questions = []
for core_index, item in enumerate(core_questions, start=1):
    task, options, correct, why, sample_query, result = item
    for variation_index, template in enumerate(question_templates, start=1):
        q_text = template.format(task=task)
        practice_questions.append({
            "question": f"Q{len(practice_questions) + 1}. {q_text}",
            "options": options,
            "answer": correct,
            "why": why,
            "query": sample_query,
            "result": result
        })

level = st.selectbox("Choose Practice Level", ["All Questions", "Basic", "Intermediate", "Advanced"])
if level == "All Questions":
    visible_questions = practice_questions
elif level == "Basic":
    visible_questions = practice_questions[:50]
elif level == "Intermediate":
    visible_questions = practice_questions[50:100]
else:
    visible_questions = practice_questions[100:]

question_labels = [item["question"] for item in visible_questions]
selected_practice = st.selectbox("Choose a question", question_labels, key="practice_question_select")
current_question = next(item for item in visible_questions if item["question"] == selected_practice)

practice_answer = st.radio(
    "Select your answer",
    current_question["options"],
    key="practice_answer_radio"
)

if st.button("Check Practice Answer"):
    if practice_answer == current_question["answer"]:
        st.success("Correct Answer! 🎉")
    else:
        st.error(f"Not quite. Correct answer: {current_question['answer']}")

    st.info(current_question["why"])
    st.markdown("**Example query:**")
    st.code(current_question["query"], language="sql")
    st.markdown("**What the query does:**")
    st.write(current_question["result"])

st.caption(f"Question bank: {len(practice_questions)} practice questions (30 concepts × 5 question phrasings).")
st.divider()

# ---------------------------------------------------------
# 5. SQL INTERVIEW QUICK REVISION
# ---------------------------------------------------------

st.header("🎯 5. SQL Interview Quick Revision")
interview_notes = {
    "WHERE vs HAVING": "WHERE filters individual rows before grouping. HAVING filters grouped results after GROUP BY.",
    "DELETE vs TRUNCATE vs DROP": "DELETE removes selected rows and can use WHERE. TRUNCATE removes all rows from a table. DROP removes the table structure itself.",
    "PRIMARY KEY vs FOREIGN KEY": "PRIMARY KEY uniquely identifies a row in its own table. FOREIGN KEY references a key in another (or the same) table to enforce a relationship.",
    "UNION vs UNION ALL": "UNION removes duplicate result rows. UNION ALL keeps duplicates and is usually less work.",
    "RANK vs DENSE_RANK vs ROW_NUMBER": "ROW_NUMBER gives every row a unique number. RANK gives ties the same rank and leaves gaps. DENSE_RANK gives ties the same rank without gaps.",
    "INNER JOIN vs LEFT JOIN": "INNER JOIN returns matching rows only. LEFT JOIN returns all left-table rows plus matching right-table rows."
}
chosen_interview_topic = st.selectbox("Select an interview topic", list(interview_notes.keys()))
st.info(interview_notes[chosen_interview_topic])

st.caption("AI Advanced SQL Assistant | MySQL Learning Platform")
