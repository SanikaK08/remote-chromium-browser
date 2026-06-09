FROM mcr.microsoft.com/playwright/python:latest

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY browser_runner.py .

CMD ["python", "browser_runner.py"]
