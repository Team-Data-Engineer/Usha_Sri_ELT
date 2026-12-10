"""Reads files from S3 with Spark."""


def read_csv_from_s3(spark, path, aws):
    """Reads a csv from S3.
    If access keys are given they are passed as read options (same as your notebook).
    If not, Spark uses the Unity Catalog external location / instance profile.
    """
    reader = (
        spark.read
        .option("header", "true")
        .option("inferSchema", "true")
    )

    if aws["access_key"] and aws["secret_key"]:
        reader = (
            reader
            .option("fs.s3a.access.key", aws["access_key"])
            .option("fs.s3a.secret.key", aws["secret_key"])
        )
        if aws["region"]:
            reader = reader.option("fs.s3a.endpoint.region", aws["region"])

    return reader.csv(path)
