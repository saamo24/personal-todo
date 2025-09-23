FROM python:3.11-slim
WORKDIR /app

RUN pip install --upgrade pip uv uvicorn

# Copy pyproject.toml and the freshly generated uv.lock
COPY pyproject.toml uv.lock /app/
RUN uv sync  # installs all deps into uv environment

COPY . /app

CMD ["uv", "run", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
