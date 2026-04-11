# Use a lightweight Python base image
FROM python:3.11-slim

# Allow statements and errors to be immediately logged to the Knative logs
ENV PYTHONUNBUFFERED True

# Set the working directory
WORKDIR /app

# Install production dependencies
# google-cloud-storage: To interact with buckets
# reportlab: To generate the PDF
# flask: Web framework to listen for Eventarc
# gunicorn: Production WSGI server
RUN pip install --no-cache-dir \
    google-cloud-storage \
    reportlab \
    flask \
    gunicorn

# Copy local code to the container image
COPY main.py .

# Run the web service on container startup.
# We use gunicorn with one worker process and 8 threads.
# For environments with multiple cores, increase the number of workers.
CMD exec gunicorn --bind :$PORT --workers 1 --threads 8 --timeout 0 main:app