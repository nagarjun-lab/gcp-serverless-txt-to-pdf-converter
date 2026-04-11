import os
import json
from flask import Flask, request
from google.cloud import storage
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

app = Flask(__name__)

# Initialize the Cloud Storage Client
storage_client = storage.Client()

@app.route("/", methods=["POST"])
def handle_event():
    """
    Main entry point for Eventarc trigger.
    Eventarc sends a JSON payload representing the GCS Object metadata.
    """
    # 1. Parse the Event
    # Eventarc sends data in the request body as JSON
    event = request.get_json()
    
    if not event:
        return "No event data received", 400

    # Extract bucket and file name from the GCS event
    bucket_name = event.get("bucket")
    file_name = event.get("name")
    
    if not bucket_name or not file_name:
        print("Missing bucket or name in event data.")
        return "Bad Request", 400

    # We only want to process .txt files
    if not file_name.endswith(".txt"):
        print(f"Skipping non-txt file: {file_name}")
        return f"Skipped {file_name}", 200

    print(f"🚀 Processing: gs://{bucket_name}/{file_name}")

    try:
        # 2. Download the file content
        bucket = storage_client.bucket(bucket_name)
        blob = bucket.blob(file_name)
        text_content = blob.download_as_text()

        # 3. Convert Text to PDF
        pdf_filename = file_name.replace(".txt", ".pdf")
        local_pdf_path = f"/tmp/{pdf_filename}"
        
        create_pdf(text_content, local_pdf_path, file_name)

        # 4. Upload the PDF to the Output Bucket
        output_bucket_name = os.environ.get("OUTPUT_BUCKET")
        output_bucket = storage_client.bucket(output_bucket_name)
        output_blob = output_bucket.blob(pdf_filename)
        
        output_blob.upload_from_filename(local_pdf_path)
        print(f"✅ Successfully uploaded PDF to: gs://{output_bucket_name}/{pdf_filename}")

        # Cleanup local tmp file
        if os.path.exists(local_pdf_path):
            os.remove(local_pdf_path)

        return f"Converted {file_name} to PDF", 200

    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return "Internal Server Error", 500

def create_pdf(text, output_path, title):
    """Simple PDF generation logic using ReportLab"""
    c = canvas.Canvas(output_path, pagesize=letter)
    width, height = letter
    
    # Title
    c.setFont("Helvetica-Bold", 16)
    c.drawString(72, height - 72, f"Processed Document: {title}")
    
    # Content
    c.setFont("Helvetica", 12)
    text_object = c.beginText(72, height - 120)
    
    # Split text by lines to avoid overflow (basic implementation)
    lines = text.split('\n')
    for line in lines:
        text_object.textLine(line)
        
    c.drawText(text_object)
    c.showPage()
    c.save()

if __name__ == "__main__":
    # Cloud Run provides the PORT environment variable
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)