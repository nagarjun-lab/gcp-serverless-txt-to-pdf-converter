provider "google" {
  project = var.project_id
  region  = var.region
}

# GCS Buckets
resource "google_storage_bucket" "input_bucket" {
  name     = "${var.project_id}-input-docs"
  location = var.region
}

resource "google_storage_bucket" "output_bucket" {
  name     = "${var.project_id}-output-pdf"
  location = var.region
}

# Cloud Run Service (Placeholder - Cloud Build will update the image)
resource "google_cloud_run_service" "pdf_converter" { 
  name     = "pdf-converter-service"
  location = var.region

  template {
    spec {
      containers {
        image = "asia-south1-docker.pkg.dev/${var.project_id}/my-repo/pdf-converter/pdf-processor:v1"
        env {
          name = "OUTPUT_BUCKET"
          value = "${var.project_id}-output-pdf"
          }
        env {
          name  = "PYTHONUNBUFFERED"
          value = "True"
          }
      }
    }
  }
}

# Eventarc Trigger
resource "google_eventarc_trigger" "trigger_gcs" {
  name     = "gcs-to-cloudrun-trigger"
  location = var.region
  service_account = "28169255564-compute@developer.gserviceaccount.com"
  matching_criteria {
    attribute = "type"
    value     = "google.cloud.storage.object.v1.finalized"
  }
  matching_criteria {
    attribute = "bucket"
    value     = google_storage_bucket.input_bucket.name
  }
  destination {
    cloud_run_service {
      service = google_cloud_run_service.pdf_converter.name
      region  = var.region
    }
  }
}
