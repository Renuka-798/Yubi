FROM python:3.12.8-slim
WORKDIR /app
COPY src ./src
COPY data ./data
COPY Makefile .
ENV PYTHONPATH=/app/src
CMD ["python", "-m", "bondiq.cli"]
