FROM ghcr.io/mlflow/mlflow:v2.11.0

# Install psycopg2 (postgres driver) + boto3 (S3/MinIO support)
RUN pip install --no-cache-dir \
    psycopg2-binary==2.9.9 \
    boto3==1.34.0

EXPOSE 5000
