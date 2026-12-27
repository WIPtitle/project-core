FROM python:3.10@sha256:864d7d6dacfb7ae2aceca675d1210d03e19a8ffae95a1782069af29f15ecb2b9
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
