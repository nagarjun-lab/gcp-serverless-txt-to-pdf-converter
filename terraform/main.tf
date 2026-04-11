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
        image = "gcr.io/${var.project_id}/pdf-converter:latest"
      }
    }
  }
}

# Eventarc Trigger
resource "google_eventarc_trigger" "trigger_gcs" {
  name     = "gcs-to-cloudrun-trigger"
  location = var.region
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