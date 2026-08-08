FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt-get/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy full application code
COPY . .

# Expose ports for Simulator (8000), MCP Server (9000), and Streamlit GUI (8501)
EXPOSE 8000 9000 8501

CMD ["python", "connectors/alarm_api_simulator.py"]