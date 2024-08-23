FROM python:3.12-slim-bullseye

# set work directory
WORKDIR /app

# Install dependencies
RUN pip install poetry
COPY poetry.lock .
COPY pyproject.toml .
RUN poetry config virtualenvs.create false --local
RUN poetry install

# Add remaining files
COPY . /app/

CMD ["gunicorn"  , "-b", "0.0.0.0:8000", "app:app"]
