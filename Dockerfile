# Build stage
FROM python:3.11-slim as builder

WORKDIR /app

# Install poetry
RUN pip install poetry

# Copy project configuration files
COPY pyproject.toml poetry.lock* README.md ./

# Configure poetry to not use virtual environments in the build stage
RUN poetry config virtualenvs.create false

# Install dependencies
RUN poetry install --only main --no-interaction --no-ansi

# Copy project source code
COPY src/ ./src/

# Build the wheel package
RUN poetry build --format wheel

# Production stage
FROM python:3.11-slim as production

WORKDIR /app

# Copy the built wheel from the builder stage
COPY --from=builder /app/dist/*.whl .

# Install the wheel package
RUN pip install *.whl && rm *.whl

# Entry point for the CLI tool
ENTRYPOINT ["securescope"]
