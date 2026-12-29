FROM python:3.12-slim 
WORKDIR /app 
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu
COPY requirements.txt .
COPY requirements-model.txt .
RUN pip install --no-cache-dir -r requirements.txt -r requirements-model.txt
COPY papers/ papers/
ENV PYTHONUNBUFFERED=1
CMD ["uvicorn", "papers.api:app", "--host", "0.0.0.0", "--port", "8000"]

