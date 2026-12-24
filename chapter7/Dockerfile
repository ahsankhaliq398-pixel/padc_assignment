FROM python:3.12-alpine
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY implementation.py .
ENV HOST=0.0.0.0
EXPOSE 5000
CMD ["python", "implementation.py", "--serve"]
