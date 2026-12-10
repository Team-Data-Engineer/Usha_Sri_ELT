"""Loads all pipeline settings in ONE place.

Where each value comes from (first one found wins):
  1. Environment variable  (cluster env vars, EnvManager.set_var, ~/.bashrc)
  2. config/.env file      (or the file named in env var CUST_ENV_FILE)
  3. Default value below

Secrets (AWS keys, Snowflake user/password) come from Databricks secret
scopes when AWS_SECRET_SCOPE / SNOWFLAKE_SECRET_SCOPE are set.
"""
import os

from utils.helper_funcs.getter_setter.env_manager import EnvManager


def read_env_file(path):
    """Reads KEY=VALUE lines from a .env file into a dict (keys in UPPERCASE)."""
    values = {}
    if not os.path.exists(path):
        return values

    with open(path) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                values[key.strip().upper()] = value.strip().strip('"').strip("'")
    return values


def load_settings(project_root, dbutils=None):
    env = EnvManager()
    env_file = env.get_var("CUST_ENV_FILE", os.path.join(project_root, "config", ".env"))
    file_values = read_env_file(env_file)

    def get(key, default=None):
        value = env.get_var(key)
        if value is None or value == "":
            value = file_values.get(key, default)
        return value

    def secret(scope, key, fallback_setting):
        """Secret scope first, then the plain setting (dev only)."""
        if scope and dbutils is not None:
            return dbutils.secrets.get(scope, key)
        return get(fallback_setting)

    aws_scope = get("AWS_SECRET_SCOPE", "")
    sf_scope = get("SNOWFLAKE_SECRET_SCOPE", "")

    settings = {
        "catalog":     get("CUST_CATALOG", "workspace"),
        "source_path": get("CUST_SOURCE_PATH"),
        "aws": {
            "access_key": secret(aws_scope, "access_key", "AWS_ACCESS_KEY"),
            "secret_key": secret(aws_scope, "secret_key", "AWS_SECRET_ACCESS_KEY"),
            "region":     get("AWS_REGION", ""),
        },
        "snowflake_enabled": str(get("SNOWFLAKE_ENABLED", "false")).lower() == "true",
        "snowflake": {
            "account":   get("SNOWFLAKE_ACCOUNT"),
            "warehouse": get("SNOWFLAKE_WAREHOUSE"),
            "database":  get("SNOWFLAKE_DATABASE"),
            "schema":    get("SNOWFLAKE_SCHEMA"),
            "role":      get("SNOWFLAKE_ROLE", ""),
        },
    }

    if settings["snowflake_enabled"]:
        settings["snowflake"]["user"] = secret(sf_scope, "username", "SNOWFLAKE_USER")
        settings["snowflake"]["password"] = secret(sf_scope, "password", "SNOWFLAKE_PASSWORD")

    # --- Fail early if something required is missing ---
    missing = []
    if not settings["source_path"]:
        missing.append("CUST_SOURCE_PATH")
    if settings["snowflake_enabled"]:
        for key, value in settings["snowflake"].items():
            if key != "role" and not value:
                missing.append("SNOWFLAKE_" + key.upper())
    if missing:
        raise ValueError("Missing settings: " + ", ".join(missing))

    return settings
