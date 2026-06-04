FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN python -m grpc_tools.protoc -I/app --python_out=/app --grpc_python_out=/app /app/product.proto
EXPOSE 8002 50051
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8002"]
