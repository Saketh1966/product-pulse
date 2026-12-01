FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml ./
COPY product_pulse ./product_pulse
RUN pip install --no-cache-dir .

EXPOSE 8021
CMD ["uvicorn", "product_pulse.main:app", "--host", "0.0.0.0", "--port", "8021"]
