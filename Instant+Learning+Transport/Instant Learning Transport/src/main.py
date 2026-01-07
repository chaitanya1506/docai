"""
Batch transport script for multiple documents using CSV input.
"""

import sys
import os
import csv
from dotenv import load_dotenv
from typing import List, Dict, Any

# Load environment variables from .env file
load_dotenv()

from .config import load_config
from .auth import get_jwt_token, AuthenticationError
from .document_client import DocumentClient, DocumentClientError
from .transformer import SchemaEntityTransformer, TransformationError
from .utils import (
    print_section, 
    print_success, 
    print_error, 
    print_warning,
    print_info
)
import json
import uuid


def transport_single_document(
    document_id: str,
    target_schema_id: str,
    target_schema_version_id: str,
    client1: DocumentClient,
    client2: DocumentClient,
    correlation_id: str
) -> tuple[bool, str, Dict[str, Any]]:
    """
    Transport a single document from Instance 1 to Instance 2.
    
    Args:
        document_id: Source document ID
        target_schema_id: Target schema ID in Instance 2
        target_schema_version_id: Target schema version ID in Instance 2
        client1: DocumentClient for Instance 1
        client2: DocumentClient for Instance 2
        correlation_id: Correlation ID for tracing
        
    Returns:
        Tuple of (success: bool, new_document_id: str, details: dict)
    """
    downloaded_path = None
    new_document_id = None
    details = {
        "source_document_id": document_id,
        "target_schema_id": target_schema_id,
        "target_schema_version_id": target_schema_version_id,
        "correlation_id": correlation_id
    }
    
    try:
        # Fetch document from Instance 1
        print_info(f"Fetching document {document_id} from Instance 1...")
        document = client1.get_document(document_id)
        
        source_schema_version_id = document.get("schemaVersion_ID")
        file_id = document.get("file_ID")
        
        if not file_id:
            print_error(f"Document {document_id} does not have a file_ID")
            details["error"] = "No file_ID in document"
            return False, None, details
        
        details["source_schema_version_id"] = source_schema_version_id
        details["file_id"] = file_id
        
        # Download file from Instance 1
        print_info(f"Downloading file {file_id}...")
        file_metadata = client1.get_file_metadata(file_id)
        file_name = file_metadata.get("name", file_id)
        
        downloads_dir = "downloads"
        os.makedirs(downloads_dir, exist_ok=True)
        file_path = os.path.join(downloads_dir, file_name)
        
        downloaded_path = client1.download_file(file_id, file_path)
        details["downloaded_path"] = downloaded_path
        
        # Fetch schema entities from both instances
        print_info(f"Fetching schema entities...")
        if source_schema_version_id:
            entities1 = client1.get_schema_version_entities(source_schema_version_id)
        else:
            entities1 = client1.get_all_schema_entities()
        
        entities2 = client2.get_schema_version_entities(target_schema_version_id)
        
        # Upload file to Instance 2
        print_info(f"Uploading file to Instance 2...")
        uploaded_file_id = client2.upload_file(downloaded_path)
        details["uploaded_file_id"] = uploaded_file_id
        
        # Execute schema extraction in Instance 2
        print_info(f"Executing schema extraction...")
        new_document_id = client2.execute_schema_extraction(
            uploaded_file_id,
            target_schema_id,
            target_schema_version_id,
            "default"
        )
        details["new_document_id"] = new_document_id
        
        # Poll document until extraction complete
        print_info(f"Waiting for extraction to complete...")
        extracted_document = client2.poll_document_status(new_document_id)
        
        # Transform and PATCH document
        print_info(f"Transforming and patching document...")
        transformer = SchemaEntityTransformer(entities1, entities2)
        mapping_summary = transformer.get_mapping_summary()
        
        details["mapped_entities"] = mapping_summary['mapped_entities']
        details["unmapped_entities"] = mapping_summary['unmapped_entities']
        
        # Get extracted document to find versions
        extracted_doc = client2.get_document(new_document_id)
        extracted_versions = extracted_doc.get("versions", [])
        
        version_0 = None
        version_1 = None
        for version in extracted_versions:
            version_num = version.get("version")
            if version_num == 0:
                version_0 = version
            elif version_num == 1:
                version_1 = version
        
        if not version_0 or not version_1:
            print_error("Required versions not found in extracted document")
            details["error"] = "Missing required versions"
            return False, new_document_id, details
        
        version_0_id = version_0.get("ID")
        version_1_id = version_1.get("ID")
        version_0_entities = version_0.get("entities", [])
        
        # Transform entities from Instance 1
        source_versions = document.get("versions", [])
        source_version = source_versions[-1]
        source_entities = source_version.get("entities", [])
        
        import copy
        transformed_entities = copy.deepcopy(source_entities)
        
        # Filter to only Field type entities
        field_entities = []
        for entity in transformed_entities:
            entity_type = entity.get("type")
            if entity_type == "Field":
                entity.pop("ID", None)
                entity.pop("documentVersion_ID", None)
                
                schema_entity_id = entity.get("schemaEntity_ID")
                if schema_entity_id and schema_entity_id in transformer.entity_mapping:
                    entity["schemaEntity_ID"] = transformer.entity_mapping[schema_entity_id]
                
                field_entities.append(entity)
        
        transformed_entities = field_entities
        
        # Prepare PATCH data
        transformed_data = {
            "versions": [
                {
                    "ID": version_0_id,
                    "version": 0,
                    "entities": version_0_entities
                },
                {
                    "ID": version_1_id,
                    "version": 1,
                    "entities": transformed_entities
                }
            ]
        }
        
        # PATCH the document
        patch_result = client2.patch_document(new_document_id, transformed_data)
        
        # Set document to review needed
        print_info(f"Setting document to review needed...")
        review_needed_result = client2.set_document_review_needed(new_document_id)
        
        # Confirm document
        print_info(f"Confirming document...")
        confirm_result = client2.confirm_document(new_document_id)
        
        # Clean up downloaded file
        if downloaded_path and os.path.exists(downloaded_path):
            try:
                os.remove(downloaded_path)
                print_info(f"Deleted downloaded file: {downloaded_path}")
            except OSError as e:
                print_warning(f"Failed to delete file: {str(e)}")
        
        print_success(f"✓ Document {document_id} → {new_document_id}")
        return True, new_document_id, details
        
    except (DocumentClientError, TransformationError) as e:
        print_error(f"✗ Failed to transport {document_id}: {str(e)}")
        details["error"] = str(e)
        
        # Clean up downloaded file on error
        if downloaded_path and os.path.exists(downloaded_path):
            try:
                os.remove(downloaded_path)
            except OSError:
                pass
        
        return False, new_document_id, details


def read_csv_batch(csv_path: str) -> List[Dict[str, str]]:
    """
    Read batch transport CSV file.
    
    Args:
        csv_path: Path to CSV file
        
    Returns:
        List of dictionaries with document_id, target_schema_id, target_schema_version_id
    """
    documents = []
    
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        
        # Validate headers
        required_columns = ['document_id', 'target_schema_id', 'target_schema_version_id']
        if not all(col in reader.fieldnames for col in required_columns):
            raise ValueError(f"CSV must have columns: {', '.join(required_columns)}")
        
        for row in reader:
            # Get values with None handling
            doc_id = row.get('document_id', '').strip() if row.get('document_id') else ''
            schema_id = row.get('target_schema_id', '').strip() if row.get('target_schema_id') else ''
            schema_version = row.get('target_schema_version_id', '').strip() if row.get('target_schema_version_id') else ''
            
            # Skip rows without document_id
            if not doc_id:
                continue
            
            # Require all three fields
            if not schema_id or not schema_version:
                print_error(f"Skipping document {doc_id}: missing schema_id or schema_version_id")
                continue
            
            documents.append({
                'document_id': doc_id,
                'target_schema_id': schema_id,
                'target_schema_version_id': schema_version
            })
    
    return documents


def main():
    """Main function for batch document transport."""
    print_section("Document AI Batch Transport System")
    
    if len(sys.argv) < 2:
        print_error("Usage: python -m src.main <csv_file>")
        print("Example: python -m src.main transport_batch.csv")
        print("\nThe CSV file should have the following columns:")
        print("  - document_id: Source document ID from Instance 1")
        print("  - target_schema_id: Target schema ID in Instance 2")
        print("  - target_schema_version_id: Target schema version ID in Instance 2")
        return 1
    
    csv_path = sys.argv[1]
    
    if not os.path.exists(csv_path):
        print_error(f"CSV file not found: {csv_path}")
        return 1
    
    try:
        # Generate correlation ID for this batch
        batch_correlation_id = str(uuid.uuid4())
        print_info(f"Batch Correlation ID: {batch_correlation_id}")
        
        # Load configuration
        print("Loading configuration...")
        config = load_config()
        
        # We only need instance URLs and credentials, not document_id
        # Validate basic config
        if not config.instance1.base_url or not config.instance2.base_url:
            raise ValueError("Instance URLs are required in .env")
        
        print_success("Configuration loaded")
        
        # Read CSV file
        print(f"\nReading CSV file: {csv_path}")
        documents = read_csv_batch(csv_path)
        
        if not documents:
            print_error("No documents found in CSV file")
            return 1
        
        print_success(f"Found {len(documents)} documents to transport")
        
        # Step 1: Authenticate with Instance 1 (once)
        print_section("Step 1: Authenticate with Instance 1")
        try:
            token1 = get_jwt_token(config.instance1, "Instance 1")
        except AuthenticationError as e:
            print_error(str(e))
            return 1
        
        # Step 2: Authenticate with Instance 2 (once)
        print_section("Step 2: Authenticate with Instance 2")
        try:
            token2 = get_jwt_token(config.instance2, "Instance 2")
        except AuthenticationError as e:
            print_error(str(e))
            return 1
        
        # Create clients (reuse for all documents)
        client1 = DocumentClient(config.instance1, token1, "Instance 1", config.document_ai_path, batch_correlation_id)
        client2 = DocumentClient(config.instance2, token2, "Instance 2", config.document_ai_path, batch_correlation_id)
        
        print_success("Authentication complete - tokens will be reused for all documents")
        
        # Process each document
        print_section(f"Processing {len(documents)} Documents")
        
        results = []
        successful = 0
        failed = 0
        
        for idx, doc in enumerate(documents, 1):
            print(f"\n[{idx}/{len(documents)}] Processing: {doc['document_id']}")
            print(f"  Target Schema: {doc['target_schema_id']}")
            print(f"  Target Version: {doc['target_schema_version_id']}")
            
            # Generate unique correlation ID for this document
            doc_correlation_id = f"{batch_correlation_id}-{idx}"
            
            success, new_doc_id, details = transport_single_document(
                doc['document_id'],
                doc['target_schema_id'],
                doc['target_schema_version_id'],
                client1,
                client2,
                doc_correlation_id
            )
            
            results.append({
                'index': idx,
                'success': success,
                'source_id': doc['document_id'],
                'target_id': new_doc_id,
                'details': details
            })
            
            if success:
                successful += 1
            else:
                failed += 1
        
        # Summary
        print_section("Batch Transport Complete")
        print(f"\nTotal Documents: {len(documents)}")
        print_success(f"Successful: {successful}")
        if failed > 0:
            print_error(f"Failed: {failed}")
        
        print("\nDetailed Results:")
        for result in results:
            status = "✓" if result['success'] else "✗"
            print(f"  {status} [{result['index']}] {result['source_id']} → {result['target_id'] or 'FAILED'}")
        
        # Save results to JSON
        results_file = f"batch_results_{batch_correlation_id[:8]}.json"
        with open(results_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print(f"\nResults saved to: {results_file}")
        
        return 0 if failed == 0 else 1
    
    except Exception as e:
        print_error(f"Unexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
