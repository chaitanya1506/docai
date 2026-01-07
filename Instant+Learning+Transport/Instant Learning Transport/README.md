# Instant Learning Transport

A Python script for transporting documents between two Document AI instances manually.

## Prerequisites

- Python 3.7 or higher
- Access to two Document AI instances with:
  - Client ID and Client Secret for each instance
  - OAuth URL for each instance
  - Base URL for each instance
- The schema for target instance should already be created and match the schema in source instance. You may use the transport feature or create it manually.

## Setup 
1. Install dependencies:
```bash
pip install -r requirements.txt
```
3. Create a `.env` file based on `.env.example`:
```bash
cp .env.example .env
```
4. Edit `.env` and fill in your credentials:
```env
# Instance 1 (Source) Configuration
INSTANCE1_BASE_URL=https://your-instance1.cfapps.sap.hana.ondemand.com
INSTANCE1_OAUTH_URL=https://your-oauth1.authentication.sap.hana.ondemand.com/oauth/token
INSTANCE1_CLIENT_ID=your_client_id_here
INSTANCE1_CLIENT_SECRET=your_client_secret_here

# Instance 2 (Target) Configuration
INSTANCE2_BASE_URL=https://your-instance2.cfapps.sap.hana.ondemand.com
INSTANCE2_OAUTH_URL=https://your-oauth2.authentication.sap.hana.ondemand.com/oauth/token
INSTANCE2_CLIENT_ID=your_client_id_here
INSTANCE2_CLIENT_SECRET=your_client_secret_here

# API Configuration (optional)
DOCUMENT_AI_PATH=/document-ai/v1
```

## Usage

To transport multiple documents from instance 1 to instance 2:

Create a CSV file with your documents:

**Important:** Each row must have all three values on the same line, separated by commas.

**document_id**: The ID of the document in source instance to be transported.
target_schema_id: The schema ID in target instance where the document will be uploaded.
**target_schema_version_id**: The schema version ID in target instance where the document will be uploaded.

```csv
document_id,target_schema_id,target_schema_version_id
2d334140-66b2-4acb-b397-2cb2555288b7,eb96ea8e-a336-4a82-9aff-1be57a3f53a8,06fa71f1-dc86-41fd-82bc-6626e51c0a8d
edc94f6c-e352-4dc4-a1a4-e039e192593b,eb96ea8e-a336-4a82-9aff-1be57a3f53a8,06fa71f1-dc86-41fd-82bc-6626e51c0a8d
```
Then run

```bash
python -m src.main <input_csv_file>
```