"""Spark / Databricks connection + helpers to run .sql files."""


def get_spark():
    from pyspark.sql import SparkSession
    return SparkSession.builder.getOrCreate()


def get_dbutils():
    try:
        from databricks.sdk.runtime import dbutils
        return dbutils
    except Exception:
        return None


def read_sql_file(path, values):
    """Reads a .sql file and fills in ${KEY} placeholders."""
    with open(path) as f:
        text = f.read()
    for key, value in values.items():
        text = text.replace("${" + key + "}", str(value))
    return text


def strip_comments(text):
    """Removes lines that are only a -- comment."""
    lines = [line for line in text.split("\n") if not line.strip().startswith("--")]
    return "\n".join(lines).strip()


def split_statements(text):
    """Splits a file into statements on ';' at the end of a line.
    Not for stored procedure files: a procedure has ';' inside its body.
    """
    statements = []
    for chunk in text.split(";\n"):
        statement = strip_comments(chunk).rstrip(";").strip()
        if statement:
            statements.append(statement)
    return statements


def run_sql_file(spark, path, values, is_procedure=False):
    """Runs one .sql file.
    is_procedure=True  -> the whole file is one statement (CREATE PROCEDURE ... END)
    is_procedure=False -> the file can hold several statements ending with ';'
    """
    text = read_sql_file(path, values)
    if is_procedure:
        spark.sql(strip_comments(text))
        return 1

    statements = split_statements(text)
    for statement in statements:
        spark.sql(statement)
    return len(statements)
