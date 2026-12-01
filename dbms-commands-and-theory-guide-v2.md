# Complete DBMS Manual: All SQL Commands, Syntax & Theoretical Foundations

This reference guide provides an exhaustive compilation of all SQL database management commands, relational algebra operations, relational calculus notations, and core database theories presented across the database management systems lecture series.

---

## 1. Complete SQL Command Reference by Category

SQL (Structured Query Language) is the industry-standard declarative query language for relational databases. It is divided into three primary sub-languages: **Data Definition Language (DDL)**, **Data Manipulation Language (DML)**, and **Data Control Language (DCL)**.

```
                    ┌─────────────────────────────────────────┐
                    │       SQL Sub-Language Structure        │
                    └────────────────────┬────────────────────┘
                                         │
       ┌─────────────────────────────────┼─────────────────────────────────┐
       ▼                                 ▼                                 ▼
┌──────────────┐                  ┌──────────────┐                  ┌──────────────┐
│  DDL (Data   │                  │  DML (Data   │                  │  DCL (Data   │
│ Definition)  │                  │ Manipulation)│                  │   Control)   │
└──────┬───────┘                  └──────┬───────┘                  └──────┬───────┘
       │                                 │                                 │
  • CREATE TABLE                    • SELECT                          • GRANT
  • CREATE DATABASE                 • INSERT                          • REVOKE
  • CREATE VIEW                     • UPDATE                          • Privileges
  • ALTER TABLE                     • DELETE                            (SELECT, INSERT,
  • DROP TABLE                      • Joins (INNER, LEFT, RIGHT, FULL)   UPDATE, DELETE,
  • DROP VIEW                       • Set Ops (UNION, INTERSECT, EXCEPT) REFERENCES, USAGE)
  • TRUNCATE TABLE
```

---

### 1.1 Data Definition Language (DDL) Commands

DDL statements define, modify, and drop physical and virtual structures within the database schema.

#### 1. `CREATE DATABASE`
Creates a new physical database container.

*   **Syntax**:
    ```sql
    CREATE DATABASE DatabaseName;
    ```
*   **Example**:
    ```sql
    CREATE DATABASE my_db;
    ```

#### 2. `CREATE TABLE`
Defines a new base table schema, its attribute columns, data types, and integrity constraints.

*   **Syntax**:
    ```sql
    CREATE TABLE table_name (
        field1 data_type[size] [NOT NULL] [WITH DEFAULT],
        field2 data_type[size] [NOT NULL],
        ...,
        CONSTRAINT ConstraintName PRIMARY KEY (field1),
        CONSTRAINT ConstraintName FOREIGN KEY (field2) REFERENCES parent_table(parent_key)
            [ON DELETE {RESTRICT | CASCADE | SET NULL | SET DEFAULT}]
            [ON UPDATE {RESTRICT | CASCADE | SET NULL | SET DEFAULT}]
    );
    ```
*   **Examples from Lectures**:
    ```sql
    -- Defining Senior_staff Table
    CREATE TABLE Senior_staff (
        Surname VARCHAR(25) NOT NULL,
        Emp_no CHAR(9) NOT NULL,
        Title VARCHAR(25),
        Salary Currency,
        PRIMARY KEY (Emp_no)
    );

    -- Defining Employee Table with Column & Table Constraints
    CREATE TABLE Employee (
        Emp_No CHAR(5) NOT NULL,
        NID CHAR(10),
        Address VARCHAR(50),
        Salary DECIMAL(10,2) CHECK (Salary >= 0),
        Gender CHAR(1) CHECK (Gender IN ('M', 'F')),
        DOB DATE,
        First_Name VARCHAR(10),
        Mid_Initials VARCHAR(10),
        Last_Name VARCHAR(15) NOT NULL,
        Dept_No CHAR(2) NOT NULL,
        Supervisor CHAR(5),
        PRIMARY KEY (Emp_No),
        FOREIGN KEY (Dept_No) REFERENCES Department(Dno),
        FOREIGN KEY (Supervisor) REFERENCES Employee(Emp_No)
    );

    -- Defining Dependent Table with Cascading Deletes
    CREATE TABLE Dependent (
        Emp_No CHAR(4) NOT NULL,
        Depd_Name CHAR(15) NOT NULL,
        Gender CHAR(1) CHECK (Gender IN ('M', 'F')),
        DOB DATE NOT NULL,
        Relation VARCHAR(15),
        PRIMARY KEY (Emp_No, Depd_Name),
        CONSTRAINT Dependent_FK FOREIGN KEY (Emp_No) REFERENCES Employee(Emp_No)
            ON DELETE CASCADE
    );
    ```

#### 3. `ALTER TABLE`
Modifies the structural definition of an existing base table by adding, removing, or modifying columns and constraints.

*   **Adding a Column Syntax & Example**:
    ```sql
    ALTER TABLE table_name ADD COLUMN field DataType [NOT NULL] [constraint list];
    
    ALTER TABLE Staff ADD COLUMN Address VARCHAR(100) NOT NULL;
    ```
*   **Removing a Column Syntax & Example**:
    ```sql
    ALTER TABLE table_name DROP COLUMN field;
    
    ALTER TABLE Staff DROP COLUMN Initials;
    ```
*   **Modifying Column Definition Syntax & Example**:
    ```sql
    ALTER TABLE table_name MODIFY column_name datatype;
    
    ALTER TABLE Staff MODIFY (Emp_no VARCHAR(20) NOT NULL);
    ```
*   **Renaming a Table Syntax & Example**:
    ```sql
    ALTER TABLE table_name RENAME TO new_table_name;
    
    ALTER TABLE Staff RENAME TO Employees_Archive;
    ```
*   **Dropping a Constraint Syntax & Example**:
    ```sql
    ALTER TABLE table_name DROP CONSTRAINT constraint_name;
    
    ALTER TABLE Dependent DROP CONSTRAINT Dependent_FK;
    ```

#### 4. `DROP TABLE`
Permanently deletes a table schema along with all contained rows from the database.

*   **Syntax**:
    ```sql
    DROP TABLE table_name;
    ```
*   **Example**:
    ```sql
    DROP TABLE Tasks;
    ```

#### 5. `CREATE VIEW`
Creates a virtual table derived dynamically from underlying base tables for data abstraction, convenience, and security.

*   **Syntax**:
    ```sql
    CREATE VIEW view_name (field1[, field2])
    AS SELECT table_field/s
    FROM table_name
    [WHERE SearchCondition];
    ```
*   **Examples**:
    ```sql
    -- Creating a View for High-Budget Projects
    CREATE VIEW high_budget (proj_id, dept_name, budget)
    AS SELECT proj_id, dept, budget
    FROM Projects
    WHERE budget > 15000;

    -- Creating a View for High Salary Employees
    CREATE VIEW High_Salary_Employees AS
    SELECT Emp_No, First_Name, Last_Name, Salary, Dept_No
    FROM Employee
    WHERE Salary > 75000;
    ```

#### 6. `DROP VIEW`
Removes a virtual table definition from the database system.

*   **Syntax**:
    ```sql
    DROP VIEW view_name;
    ```
*   **Example**:
    ```sql
    DROP VIEW high_budget;
    ```

---

### 1.2 Data Manipulation Language (DML) Commands

DML commands enable record insertion, modification, deletion, and query retrieval.

#### 1. `INSERT`
Adds new rows of data into a table.

*   **Single-Row Insertion Syntax & Example**:
    ```sql
    INSERT INTO table-name [(column-list)] VALUES (dataValueList);

    INSERT INTO Staff (Emp_no, Surname, Initials, Title, Hourly_rate, Manager)
    VALUES ('E101', 'Perera', 'S.', 'Analyst', 45.00, 'M01');
    ```
*   **Multi-Row Subquery Insertion Syntax & Example**:
    ```sql
    INSERT INTO table-name [(column-list)] SELECT retrieval_condition;

    INSERT INTO Manager (Emp_no, Surname, Initials)
    SELECT Emp_no, Surname, Initials
    FROM Staff
    WHERE Job = 'Project Manager';
    ```

#### 2. `UPDATE`
Modifies existing column values in a table.

*   **Syntax**:
    ```sql
    UPDATE table_name
    SET field_name1 = exp1 [, field_name2 = exp2, ...]
    [WHERE searchCondition];
    ```
*   **Example**:
    ```sql
    -- Increase hourly rate by 5% for rates over 50
    UPDATE Staff
    SET Hourly_rate = Hourly_rate * 1.05
    WHERE Hourly_rate > 50;
    ```
    *(Note: Omitting the `WHERE` clause updates all rows across the entire table).*

#### 3. `DELETE`
Removes specific rows of data from a table while retaining the table structure.

*   **Syntax**:
    ```sql
    DELETE FROM table_name [WHERE SearchCondition];
    ```
*   **Examples**:
    ```sql
    -- Delete specific records
    DELETE FROM Staff WHERE Emp_no = 'E101';

    -- Delete all records while retaining table schema
    DELETE FROM Staff;
    ```

#### 4. `SELECT` (Data Retrieval Framework)
The primary SQL command for querying data, combining selection, projection, joins, grouping, aggregation, and ordering.

*   **General Form & Clause Order**:
    ```sql
    SELECT [DISTINCT] attribute_list
    FROM table_specification
    [WHERE search_condition]
    [GROUP BY group_column]
    [HAVING search_condition]
    [ORDER BY sort_specification];
    ```
    *(Note: Clauses must strictly follow this relative execution sequence).*

##### A. Basic Projection and Ordering (`ORDER BY`, `DISTINCT`)
```sql
-- Retrieve surnames in ascending order
SELECT Surname FROM Staff ORDER BY Surname;

-- Retrieve staff details ordered by hourly rate ascending, then surname descending
SELECT Emp_no, Surname, Hourly_rate
FROM Staff
ORDER BY Hourly_rate ASC, Surname DESC;

-- Eliminate duplicate project IDs
SELECT DISTINCT Project_id FROM Tasks;
```

##### B. Aggregate Functions (`COUNT`, `SUM`, `AVG`, `MAX`, `MIN`)
Aggregate functions calculate summary metrics over column values. `DISTINCT` can be used with all aggregate functions except `COUNT(*)`.

| Function | Description | Syntax Example |
| :--- | :--- | :--- |
| `COUNT(*)` | Counts all rows in a table regardless of NULLs or duplicate values. | `SELECT COUNT(*) AS Total_Staff FROM Staff;` |
| `COUNT(DISTINCT col)` | Counts unique non-null values in a column. | `SELECT COUNT(DISTINCT Dept) FROM Project;` |
| `MAX(col)` | Returns the highest value in an expression. | `SELECT MAX(Budget) AS Max_budget FROM Project;` |
| `MIN(col)` | Returns the lowest value in an expression. | `SELECT MIN(Hourly_rate) FROM Staff;` |
| `AVG(col)` | Returns the arithmetic mean of a numeric column. | `SELECT AVG(Hourly_rate) FROM Staff;` |
| `SUM(col)` | Returns the total sum of a numeric column. | `SELECT SUM(Budget) FROM Project;` |

##### C. Grouping and Group Filtering (`GROUP BY`, `HAVING`)
`HAVING` filters groups produced by `GROUP BY` (whereas `WHERE` filters individual rows before grouping occurs).

```sql
-- Average hourly rate for specific job titles
SELECT Title, AVG(Hourly_rate) AS Average
FROM Staff
GROUP BY Title
HAVING Title IN ('Analyst', 'Programmer', 'Sr.Programmer');

-- Select departments conducting exactly two projects
SELECT Dept
FROM Project
GROUP BY Dept
HAVING COUNT(*) = 2;
```

##### D. Row Limiting across SQL Dialects (`TOP`, `LIMIT`, `ROWNUM`)
*   **SQL Server / MS Access (`TOP`)**:
    ```sql
    SELECT TOP 3 * FROM Employee;
    SELECT TOP 50 PERCENT * FROM Customers;
    ```
*   **MySQL (`LIMIT`)**:
    ```sql
    SELECT * FROM Employee LIMIT 3;
    ```
*   **Oracle (`ROWNUM`)**:
    ```sql
    SELECT * FROM Employee WHERE ROWNUM <= 3;
    ```

---

### 1.3 Multi-Table Join Operations

Joins combine attributes from multiple tables based on common relational fields.

```
                           ┌───────────────────────────┐
                           │   SQL Join Classifications│
                           └─────────────┬─────────────┘
                                         │
        ┌────────────────────────────────┴────────────────────────────────┐
        ▼                                                                 ▼
┌──────────────┐                                                   ┌──────────────┐
│  Inner Join  │                                                   │  Outer Join  │
└──────┬───────┘                                                   └──────┬───────┘
       │                                                                  │
  • Matches rows present                                   ┌──────────────┼──────────────┐
    in both tables based                                   ▼              ▼              ▼
    on join predicate.                              ┌─────────────┐┌─────────────┐┌─────────────┐
                                                    │  Left Outer ││ Right Outer ││ Full Outer  │
                                                    │    Join     ││    Join     ││    Join     │
                                                    └─────────────┘└─────────────┘└─────────────┘
                                                    Retains all    Retains all    Retains all
                                                    left rows +    right rows +   matched &
                                                    matched        matched        unmatched
                                                    right rows.    left rows.     rows.
```

#### 1. Simple / Implicit Join (Theta Join)
```sql
SELECT Staff.Emp_no, Staff.Surname
FROM Staff, Tasks
WHERE Staff.Emp_no = Tasks.Emp_no;
```

#### 2. `INNER JOIN`
Returns only tuples where the join predicate condition evaluates to true across both relations.

```sql
-- Explicit Syntax
SELECT field_name(s)
FROM table_1
INNER JOIN table_2 ON table_1.column = table_2.column;

-- Example
SELECT DISTINCT Staff.Emp_no, Staff.Surname
FROM Staff
INNER JOIN Tasks ON Staff.Emp_no = Tasks.Emp_no;
```

#### 3. Outer Joins (`LEFT JOIN`, `RIGHT JOIN`, `FULL JOIN`)
Outer joins preserve unmatched tuples from one or both tables by filling missing attributes with `NULL`.

*   **Left Outer Join (`LEFT JOIN`)**: Includes all records from the left table, plus matched records from the right table.
    ```sql
    SELECT e.Emp_no, e.Emp_name, d.Dept_Name
    FROM Employee AS e
    LEFT JOIN Department AS d ON e.Dept_no = d.Dept_no;
    ```
*   **Right Outer Join (`RIGHT JOIN`)**: Includes all records from the right table, plus matched records from the left table.
    ```sql
    SELECT e.Emp_no, e.Emp_name, d.Dept_Name
    FROM Employee AS e
    RIGHT JOIN Department AS d ON e.Dept_no = d.Dept_no;
    ```
*   **Full Outer Join (`FULL JOIN`)**: Includes all records from both tables, pairing matches and retaining unmatched rows from both sides.
    ```sql
    SELECT e.Emp_no, e.Emp_name, d.Dept_Name
    FROM Employee AS e
    FULL JOIN Department AS d ON e.Dept_no = d.Dept_no;
    ```

#### 4. Self Join
Joins a single table to itself using distinct range variable aliases.

```sql
-- Find staff members and their respective managers within the same Staff table
SELECT S.Surname AS Employee, M.Surname AS Manager
FROM Staff AS S, Staff AS M
WHERE S.Manager = M.Emp_no;
```

---

### 1.4 Subqueries and Predicate Evaluation

A subquery is a nested `SELECT` statement embedded inside the `WHERE` or `HAVING` clause of an outer query.

#### Subquery Syntax
```sql
SELECT field_list
FROM table_list
WHERE expression { [NOT] IN | [NOT] EXISTS | comparison_operator [ANY | ALL] }
    (SELECT sub_query_field FROM tables WHERE condition);
```

#### Subquery Operators and Predicates

*   **`IN` / `NOT IN`**: Tests whether a value matches any item in a set or returned subquery list.
    ```sql
    SELECT Emp_no, Hours
    FROM Tasks
    WHERE Emp_no IN (
        SELECT Emp_no FROM Staff WHERE Manager = '01/92/110'
    );
    ```
*   **`ALL`**: Requires a condition to evaluate to true for **all** values returned by the subquery.
    *   `> ALL`: Greater than the maximum value in the subquery.
    *   `< ALL`: Less than the minimum value in the subquery.
    *   `= ALL`: Evaluates to true only if all returned values are identical.
    ```sql
    SELECT Surname, Hourly_rate
    FROM Staff
    WHERE Hourly_rate > ALL (
        SELECT Hourly_rate FROM Staff WHERE Title = 'Programmer'
    );
    ```
*   **`ANY` / `SOME`**: Requires a condition to evaluate to true for **at least one** value returned by the subquery.
    *   `> ANY`: Greater than the minimum value in the subquery.
    *   `< ANY`: Less than the maximum value in the subquery.
    ```sql
    SELECT Surname, Hourly_rate
    FROM Staff
    WHERE Hourly_rate > ANY (
        SELECT Hourly_rate FROM Staff WHERE Title = 'Programmer'
    );
    ```
*   **`EXISTS` / `NOT EXISTS`**: Evaluates whether a subquery returns **at least one row** (true/false test).
    ```sql
    -- Find employees making over 35/hr who perform non-managerial tasks
    SELECT S.Surname, S.Title
    FROM Staff AS S
    WHERE S.Hourly_rate > 35
    AND NOT EXISTS (
        SELECT *
        FROM Tasks AS T
        WHERE S.Emp_no = T.Emp_no AND T.Task = 'Manage'
    );
    ```

---

### 1.5 Set Operations (`UNION`, `INTERSECT`, `EXCEPT`)

Set operations combine result sets from two or more queries. Participating queries must be **union-compatible** (having the same number of columns with matching corresponding data domains).

*   **Set Operations Syntax**:
    ```sql
    (SELECT field_name(s) FROM table_1 [WHERE condition])
    UNION | INTERSECT | EXCEPT
    (SELECT field_name(s) FROM table_2 [WHERE condition]);
    ```
*   **Operational Definitions**:
    *   **`UNION`**: Combines all distinct rows from both result sets (eliminates duplicates). `UNION ALL` retains duplicates.
    *   **`INTERSECT`**: Returns only rows common to both result sets.
    *   **`EXCEPT` (or `MINUS` in Oracle)**: Returns rows present in the first result set but absent from the second.

---

### 1.6 Data Control Language (DCL) & Security Commands

DCL statements grant and revoke database access permissions to manage authorization and domain security.

#### Privileges Directory
*   `SELECT`: Privilege to retrieve rows from a table or view.
*   `INSERT`: Privilege to insert new rows into a table.
*   `UPDATE`: Privilege to modify existing column values.
*   `DELETE`: Privilege to delete rows from a table.
*   `REFERENCES`: Privilege to reference table columns in foreign key constraints.
*   `USAGE`: Privilege to use specific domains, schemas, or character sets.

#### 1. `GRANT`
Grants specific security privileges to named users or the public.

*   **Syntax**:
    ```sql
    GRANT {PrivilegeList | ALL PRIVILEGES}
    ON ObjectName
    TO {AuthorizationIdList | PUBLIC}
    [WITH GRANT OPTION];
    ```
*   **Examples**:
    ```sql
    -- Grant full privileges with grant delegation
    GRANT ALL PRIVILEGES ON Staff TO Manager WITH GRANT OPTION;

    -- Grant specific column-level privileges
    GRANT SELECT, UPDATE (Salary) ON Staff TO Director;

    -- Grant read privileges to all users
    GRANT SELECT ON Staff TO PUBLIC;
    ```

#### 2. `REVOKE`
Withdraws previously granted privileges.

*   **Syntax**:
    ```sql
    REVOKE [GRANT OPTION FOR] {PrivilegeList | ALL PRIVILEGES}
    ON ObjectName
    FROM {AuthorizationIdList | PUBLIC}
    [RESTRICT | CASCADE];
    ```
*   **Examples**:
    ```sql
    -- Revoke global read access
    REVOKE SELECT ON Staff FROM PUBLIC;

    -- Revoke all privileges from a user with cascading dependency removal
    REVOKE ALL PRIVILEGES ON Staff FROM Director CASCADE;
    ```

---

## 2. Mathematical Formal Query Languages

Formal query languages form the mathematical foundation for relational data processing, query optimization, and execution plan generation.

### 2.1 Relational Algebra Operations

Relational Algebra is a **procedural (operational)** query language that specifies a step-by-step sequence of operations to construct a result table.

```
                          ┌───────────────────────────┐
                          │Relational Algebra Operators│
                          └─────────────┬─────────────┘
                                        │
        ┌───────────────────────────────┴───────────────────────────────┐
        ▼                                                               ▼
┌──────────────┐                                                 ┌──────────────┐
│    Unary     │                                                 │    Binary    │
│  Operations  │                                                 │  Operations  │
└──────┬───────┘                                                 └──────┬───────┘
       │                                                                │
  • Selection (σ)                                          ┌────────────┴────────────┐
  • Projection (π)                                         ▼                         ▼
                                                    ┌─────────────┐           ┌─────────────┐
                                                    │ Set-Based   │           │ Relational  │
                                                    └──────┬──────┘           └──────┬──────┘
                                                           │                         │
                                                      • Union (∪)               • Theta Join (⋈θ)
                                                      • Intersect (∩)           • Equi-Join
                                                      • Difference (-)          • Natural Join (*)
                                                      • Cartesian               • Division (÷)
                                                        Product (×)
```

#### 1. Selection ($\sigma$)
Filters tuples horizontally based on a selection predicate formula $C$.

*   **Notation**: $\sigma_{C}(R)$
*   **Example**: Retrieve employees in the Finance department:
    $$\sigma_{\text{DEPARTMENT}=\text{'Finance'}}(\text{EMPLOYEE})$$

#### 2. Projection ($\pi$)
Filters attributes vertically, selecting specified columns and discarding duplicate rows.

*   **Notation**: $\pi_{A_1, A_2, \dots, A_k}(R)$
*   **Example**: Retrieve first name, last name, and age of finance employees:
    $$\pi_{\text{FNAME}, \text{LNAME}, \text{AGE}}(\sigma_{\text{DEPARTMENT}=\text{'Finance'}}(\text{EMPLOYEE}))$$

#### 3. Sequence of Operations & Intermediate Assignment ($\leftarrow$)
Complex queries can be broken into step-by-step assignments to intermediate variables:

$$\text{DEP5\_EMPS} \leftarrow \sigma_{\text{DNO}=5}(\text{EMPLOYEE})$$
$$\text{RESULT} \leftarrow \pi_{\text{FNAME}, \text{LNAME}, \text{SALARY}}(\text{DEP5\_EMPS})$$

#### 4. Binary Set Operations ($\cup$, $\cap$, $-$, $\times$)
Operates on two relations. Union, Intersection, and Set Difference require union compatibility.

*   **Union ($\cup$)**: $R \cup S$ (Tuples in $R$ or $S$ or both).
*   **Intersection ($\cap$)**: $R \cap S$ (Tuples present in both $R$ and $S$).
*   **Set Difference ($-$)**: $R - S$ (Tuples in $R$ but not in $S$).
*   **Cartesian Product ($\times$)**: $R \times S$ (Pairs every tuple of $R$ with every tuple of $S$).

#### 5. Relational Join Operations ($\bowtie$)
Combines Cartesian Product and Selection into a single operator.

*   **Theta Join ($\bowtie_{\theta}$)**: $R \bowtie_{\theta} S = \sigma_{\theta}(R \times S)$
*   **Natural Join ($*$)**: Equi-join over all attributes with identical names, automatically projecting out duplicate join columns: $R * S$.

#### 6. Division ($\div$)
Retrieves tuples in relation $R(A, B)$ that are paired with **all** tuples in relation $S(B)$.

*   **Notation**: $R \div S$

---

### 2.2 Relational Calculus Notation

Relational Calculus is a **non-procedural (declarative)** language that describes **what** data to retrieve using predicate logic, without defining operational execution paths.

#### 1. Tuple Relational Calculus (TRC)
Uses tuple variables $t$ ranging over table rows.

*   **General Syntax**:
    $$\{ t.A_1, t.A_2, \dots, t.A_k \mid COND(t) \}$$
*   **Example**: Find actors over age 45:
    $$\{ t.\text{actorID}, t.\text{actorName} \mid \text{Actor}(t) \land t.\text{age} > 45 \}$$

#### 2. Domain Relational Calculus (DRC)
Uses domain variables $a_1, a_2, \dots, a_n$ mapped to individual attribute columns.

*   **General Syntax**:
    $$\{ \langle a_1, a_2, \dots, a_k \rangle \mid P(a_1, a_2, \dots, a_n) \}$$
*   **Example**: Find actors over age 45:
    $$\{ \langle id, name \rangle \mid (\exists nat)(\exists age)(\text{Actor}(id, name, nat, age) \land age > 45) \}$$

#### 3. Free and Bound Variables & Quantifiers
*   **Free Variables**: Unquantified variables listed on the left of the vertical bar (designated output attributes).
*   **Bound Variables**: Variables quantified by Existential ($\exists$, "there exists") or Universal ($\forall$, "for all") quantifiers.

---

## 3. Core Database Architecture and Normalization Theory

### 3.1 Data, Information, Knowledge, and Architecture

*   **Data**: Raw, unprocessed values lacking explicit context (e.g., `81000`).
*   **Information**: Data processed within context to convey clear meaning (e.g., `81000` is the postal code for Matara, Sri Lanka).
*   **Knowledge**: Application of information combined with experience and rules to reach decisions (e.g., a manager utilizing the Matara postal code to adjust regional delivery routes).

#### Three-Schema Architecture & Mappings

1.  **External Level (User Views)**: Multiple external schemas tailored for specific user groups.
2.  **Conceptual Level (Conceptual Schema)**: Global logical description of the entire database, entities, relationships, and constraints.
3.  **Internal Level (Internal Schema)**: Physical storage formats, file paths, indexing structures, and access paths.

```
                     ┌─────────────────────────────────────────┐
                     │            User Views / Apps            │
                     └────────────────────┬────────────────────┘
                                          │  External/Conceptual Mapping
                                          ▼  (Logical Data Independence)
                     ┌─────────────────────────────────────────┐
                     │            Conceptual Schema            │
                     └────────────────────┬────────────────────┘
                                          │  Conceptual/Internal Mapping
                                          ▼  (Physical Data Independence)
                     ┌─────────────────────────────────────────┐
                     │             Internal Schema             │
                     └─────────────────────────────────────────┘
```

---

### 3.2 Relational Normalization & Functional Dependencies

Normalization eliminates data redundancies and modification anomalies (Insertion, Deletion, and Update anomalies).

#### Functional Dependency Definitions
*   **Functional Dependency ($X \rightarrow Y$)**: $X$ uniquely determines $Y$.
*   **Full Functional Dependency**: $Y$ depends on composite key $X$ as a whole, not on any proper subset of $X$.
*   **Partial Dependency**: $Y$ depends on a proper subset of a composite primary key $X$.
*   **Transitive Dependency**: $X \rightarrow Y$ and $Y \rightarrow Z$ causes $X \rightarrow Z$ via non-key attribute $Y$.

#### Normal Forms Hierarchy

| Normal Form | Primary Rule / Constraint | Justification Checklist |
| :--- | :--- | :--- |
| **1NF** | Attribute domains must be **atomic**. | Eliminate multi-valued attributes, repeating groups, and nested tables. Ensure single-valued cells. |
| **2NF** | In 1NF and contains **no partial dependencies**. | Every non-key attribute must depend on the full primary key. (Tables with single-column keys are automatically in 2NF). |
| **3NF** | In 2NF and contains **no transitive dependencies**. | No non-key attribute can depend on another non-key attribute. |
| **BCNF** | Every determinant **must be a candidate key**. | Eliminates remaining anomalies when overlapping candidate keys exist. BCNF strictly implies 3NF. |
