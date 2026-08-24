FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
# sqlite DB lives on a mounted volume so progress survives `docker compose down`
# (without -v). Created at runtime by the app if absent.
ENV SCOREBOARD_DB=/data/scoreboard.db
EXPOSE 5000
CMD ["python", "app.py"]
