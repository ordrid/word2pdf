# 1. Use an official Python slim image
FROM python:3.13-slim

# 2. Install LibreOffice headless and required fonts
RUN apt-get update && apt-get install -y \
    libreoffice-common libreoffice-writer libreoffice-calc libreoffice-core \
    libreoffice-l10n-en-us libreoffice-style-colibre \
    fonts-dejavu-core fonts-liberation \
    && rm -rf /var/lib/apt/lists/*

# 3. Set work directory
WORKDIR /app

# 4. Copy Python dependencies (we'll use uv for speed, but pip is fine too)
COPY requirements.txt .

# Install dependencies using pip (uv also works if you want)
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy all project files
COPY . .

# 6. Make sure generated_reports exists inside container
RUN mkdir -p generated_reports

# 7. Expose FastAPI port
EXPOSE 8000

# 8. Start app with uvicorn
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

