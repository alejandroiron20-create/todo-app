FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir pytest==9.2.0
COPY pyproject.toml ./
COPY todo ./todo
COPY tests ./tests
ENTRYPOINT ["python", "-m", "todo"]
CMD ["--help"]
