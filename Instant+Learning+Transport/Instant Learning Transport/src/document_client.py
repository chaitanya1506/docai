"""
Document AI API client for retrieving and posting documents.
"""

import requests
from typing import Dict, Any, List
from urllib.parse import quote

from .config import InstanceConfig
from .auth import create_auth_headers
from .utils import print_success, print_error, print_info, print_warning


class DocumentClientError(Exception):
    """Raised when Document AI API operations fail."""
    pass


class DocumentClient:
    """Client for Document AI API operations."""
    
    def __init__(self, instance: InstanceConfig, token: str, instance_name: str, document_ai_path: str, correlation_id: str):
        """
        Initialize Document AI client.
        
        Args:
            instance: Instance configuration
            token: JWT access token
            instance_name: Name of instance (for logging)
            document_ai_path: Path to document AI API (e.g., /document-ai/v1)
            correlation_id: Correlation ID for tracing requests
        """
        self.instance = instance
        self.token = token
        self.instance_name = instance_name
        self.document_ai_path = document_ai_path
        self.base_url = f"{instance.base_url}{document_ai_path}"
        self.correlation_id = correlation_id
        self.headers = create_auth_headers(token)
        self.headers['X-Correlation-ID'] = correlation_id
    
    def get_document(self, document_id: str) -> Dict[str, Any]:
        """
        Get document by ID.
        
        Args:
            document_id: Document ID
            
        Returns:
            Document data
            
        Raises:
            DocumentClientError: If request fails
        """
        try:
            print(f"Fetching document {document_id} from {self.instance_name}...")
            print(f"Correlation ID: {self.correlation_id}")
            
            # URL encode the document ID to handle special characters like dashes
            encoded_document_id = quote(document_id, safe='')
            
            # Use params to handle URL encoding properly
            url = f"{self.base_url}/DocumentService/Documents/{encoded_document_id}"
            params = {
                "$expand": "versions($expand=entities)"
            }
            
            response = requests.get(url, headers=self.headers, params=params, timeout=30)
            
            if response.status_code == 200:
                document = response.json()
                print_success(f"Retrieved document from {self.instance_name}")
                return document
            else:
                error_msg = f"Failed to get document from {self.instance_name}: HTTP {response.status_code}"
                try:
                    error_data = response.json()
                    if "error" in error_data:
                        error_msg += f" - {error_data['error'].get('message', response.text)}"
                except:
                    error_msg += f" - {response.text}"
                
                raise DocumentClientError(error_msg)
                
        except requests.exceptions.RequestException as e:
            raise DocumentClientError(f"Network error getting document from {self.instance_name}: {str(e)}")
    
    def patch_document(self, document_id: str, document_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Patch (update) an existing document.
        
        Args:
            document_id: Document ID to patch
            document_data: Document data to update
            
        Returns:
            Response from API
            
        Raises:
            DocumentClientError: If request fails
        """
        try:
            print(f"Patching document {document_id} in {self.instance_name}...")
            
            url = f"{self.base_url}/DocumentService/Documents({document_id})"
            
            response = requests.patch(url, headers=self.headers, json=document_data, timeout=30)
            
            if response.status_code in [200, 204]:
                result = response.json() if response.text else {"status": "patched"}
                print_success(f"Patched document in {self.instance_name}")
                return result
            else:
                error_msg = f"Failed to patch document in {self.instance_name}: HTTP {response.status_code}"
                try:
                    error_data = response.json()
                    if "error" in error_data:
                        error_msg += f" - {error_data['error'].get('message', response.text)}"
                except:
                    error_msg += f" - {response.text}"
                
                raise DocumentClientError(error_msg)
                
        except requests.exceptions.RequestException as e:
            raise DocumentClientError(f"Network error patching document in {self.instance_name}: {str(e)}")
    
    def confirm_document(self, document_id: str) -> Dict[str, Any]:
        """
        Confirm a document by calling the DocumentService.confirmed action.
        
        Args:
            document_id: Document ID to confirm
            
        Returns:
            Response from API
            
        Raises:
            DocumentClientError: If request fails
        """
        try:
            print(f"Confirming document {document_id} in {self.instance_name}...")
            print(f"Correlation ID: {self.correlation_id}")
            
            # OData action format: Documents({id})/DocumentService.confirmed
            url = f"{self.base_url}/DocumentService/Documents({document_id})/DocumentService.confirmed"
            
            print_info(f"Document ID: '{document_id}'")
            print_info(f"Request URL: {url}")
            
            # POST with empty body for action
            response = requests.post(url, headers=self.headers, json={}, timeout=30)
            
            print_info(f"Response status: {response.status_code}")
            
            if response.status_code in [200, 201, 204]:
                print_success(f"Confirmed document in {self.instance_name}")
                return response.json() if response.text else {"status": "confirmed"}
            else:
                error_msg = f"Failed to confirm document in {self.instance_name}: HTTP {response.status_code}"
                try:
                    error_data = response.json()
                    if "error" in error_data:
                        error_msg += f" - {error_data['error'].get('message', response.text)}"
                except:
                    error_msg += f" - {response.text}"
                
                raise DocumentClientError(error_msg)
                
        except requests.exceptions.RequestException as e:
            raise DocumentClientError(f"Network error confirming document in {self.instance_name}: {str(e)}")

    def set_document_review_needed(self, document_id: str) -> Dict[str, Any]:
        """
        Set a document to review needed status by calling the DocumentService.reviewNeeded action.
        
        Args:
            document_id: Document ID to set as review needed
            
        Returns:
            Response from API
            
        Raises:
            DocumentClientError: If request fails
        """
        try:
            print(f"Setting document {document_id} to review needed in {self.instance_name}...")
            
            # OData action format: Documents({id})/DocumentService.reviewNeeded
            url = f"{self.base_url}/DocumentService/Documents({document_id})/DocumentService.reviewNeeded"
            
            print_info(f"Document ID: '{document_id}'")
            print_info(f"Request URL: {url}")
            
            # POST with empty body for action
            response = requests.post(url, headers=self.headers, json={}, timeout=30)
            
            print_info(f"Response status: {response.status_code}")
            
            if response.status_code in [200, 201, 204]:
                print_success(f"Set document to review needed in {self.instance_name}")
                return response.json() if response.text else {"status": "review needed"}
            else:
                error_msg = f"Failed to set document to review needed in {self.instance_name}: HTTP {response.status_code}"
                try:
                    error_data = response.json()
                    if "error" in error_data:
                        error_msg += f" - {error_data['error'].get('message', response.text)}"
                except:
                    error_msg += f" - {response.text}"
                
                raise DocumentClientError(error_msg)
                
        except requests.exceptions.RequestException as e:
            raise DocumentClientError(f"Network error setting document to review needed in {self.instance_name}: {str(e)}")
    
    def get_schema_version_entities(self, schema_version_id: str) -> List[Dict[str, Any]]:
        """
        Get schema entities for a schema version.
        
        Args:
            schema_version_id: Schema version ID
            
        Returns:
            List of schema entities
            
        Raises:
            DocumentClientError: If request fails
        """
        try:
            print(f"Fetching schema entities for version {schema_version_id} from {self.instance_name}...")
            
            # Use REST format: /SchemaVersions/{id} with $expand parameter
            url = f"{self.base_url}/SchemaService/SchemaVersions/{schema_version_id}"
            params = {
                "$expand": "entities"
            }
            
            print_info(f"Schema Version ID: '{schema_version_id}'")
            print_info(f"Request URL: {url}")
            print_info(f"Request params: {params}")
            
            response = requests.get(url, headers=self.headers, params=params, timeout=30)
            
            print_info(f"Full URL called: {response.url}")
            print_info(f"Response status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                entities = data.get("entities", [])
                print_success(f"Retrieved {len(entities)} schema entities from {self.instance_name}")
                return entities
            else:
                error_msg = f"Failed to get schema entities from {self.instance_name}: HTTP {response.status_code}"
                try:
                    error_data = response.json()
                    if "error" in error_data:
                        error_msg += f" - {error_data['error'].get('message', response.text)}"
                except:
                    error_msg += f" - {response.text}"
                
                raise DocumentClientError(error_msg)
                
        except requests.exceptions.RequestException as e:
            raise DocumentClientError(f"Network error getting schema entities from {self.instance_name}: {str(e)}")
    
    def get_file_metadata(self, file_id: str) -> Dict[str, Any]:
        """
        Get file metadata from FileService.
        
        Args:
            file_id: File ID
            
        Returns:
            File metadata including name, mimeType, etc.
            
        Raises:
            DocumentClientError: If request fails
        """
        try:
            print(f"Fetching file metadata for {file_id} from {self.instance_name}...")
            
            url = f"{self.base_url}/FileService/Files/{file_id}"
            params = {
                "$expand": "*"
            }
            
            print_info(f"File ID: '{file_id}'")
            print_info(f"Request URL: {url}")
            
            response = requests.get(url, headers=self.headers, params=params, timeout=30)
            
            print_info(f"Response status: {response.status_code}")
            
            if response.status_code == 200:
                metadata = response.json()
                file_name = metadata.get("name", "unknown")
                print_success(f"Retrieved file metadata from {self.instance_name}: {file_name}")
                return metadata
            else:
                error_msg = f"Failed to get file metadata from {self.instance_name}: HTTP {response.status_code}"
                try:
                    error_data = response.json()
                    if "error" in error_data:
                        error_msg += f" - {error_data['error'].get('message', response.text)}"
                except:
                    error_msg += f" - {response.text[:200]}"
                
                raise DocumentClientError(error_msg)
                
        except requests.exceptions.RequestException as e:
            raise DocumentClientError(f"Network error getting file metadata from {self.instance_name}: {str(e)}")
    
    def download_file(self, file_id: str, output_path: str) -> str:
        """
        Download file content from FileService and save locally.
        
        Args:
            file_id: File ID to download
            output_path: Local path where file should be saved
            
        Returns:
            Path to the downloaded file
            
        Raises:
            DocumentClientError: If request fails
        """
        try:
            print(f"Downloading file {file_id} from {self.instance_name}...")
            
            url = f"{self.base_url}/FileService/Files/{file_id}/content"
            
            print_info(f"File ID: '{file_id}'")
            print_info(f"Request URL: {url}")
            print_info(f"Output path: {output_path}")
            
            response = requests.get(url, headers=self.headers, timeout=60, stream=True)
            
            print_info(f"Response status: {response.status_code}")
            
            if response.status_code == 200:
                # Create directory if it doesn't exist
                import os
                os.makedirs(os.path.dirname(output_path), exist_ok=True)
                
                # Write file content
                with open(output_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
                
                file_size = os.path.getsize(output_path)
                print_success(f"Downloaded file from {self.instance_name} ({file_size} bytes)")
                return output_path
            else:
                error_msg = f"Failed to download file from {self.instance_name}: HTTP {response.status_code}"
                try:
                    error_data = response.json()
                    if "error" in error_data:
                        error_msg += f" - {error_data['error'].get('message', response.text)}"
                except:
                    error_msg += f" - {response.text[:200]}"
                
                raise DocumentClientError(error_msg)
                
        except requests.exceptions.RequestException as e:
            raise DocumentClientError(f"Network error downloading file from {self.instance_name}: {str(e)}")
    
    def upload_file(self, file_path: str) -> str:
        """
        Upload a file to FileService.
        
        Args:
            file_path: Local path to file to upload
            
        Returns:
            File ID of uploaded file
            
        Raises:
            DocumentClientError: If request fails
        """
        try:
            import os
            import mimetypes
            
            file_name = os.path.basename(file_path)
            print(f"Uploading file {file_name} to {self.instance_name}...")
            
            # Use the correct Upload endpoint
            url = f"{self.base_url}/FileService/Files/Upload"
            
            # Detect MIME type from file extension
            mime_type, _ = mimetypes.guess_type(file_path)
            if mime_type is None:
                mime_type = 'application/octet-stream'
            
            print_info(f"Detected MIME type: {mime_type}")
            print_info(f"Upload URL: {url}")
            
            # Read file content
            with open(file_path, 'rb') as f:
                # Use 'file' as the key for multipart form data
                files = {'file': (file_name, f, mime_type)}
                
                # Create headers without Content-Type (let requests handle multipart/form-data)
                headers = self.headers.copy()
                # Remove Content-Type to let requests set multipart/form-data with boundary
                headers.pop('Content-Type', None)
                
                response = requests.post(url, headers=headers, files=files, timeout=60)
            
            print_info(f"Response status: {response.status_code}")
            
            if response.status_code in [200, 201]:
                result = response.json()
                file_id = result.get("ID")
                print_success(f"Uploaded file to {self.instance_name}: {file_id}")
                return file_id
            else:
                error_msg = f"Failed to upload file to {self.instance_name}: HTTP {response.status_code}"
                try:
                    error_data = response.json()
                    if "error" in error_data:
                        error_msg += f" - {error_data['error'].get('message', response.text)}"
                except:
                    error_msg += f" - {response.text[:200]}"
                
                raise DocumentClientError(error_msg)
                
        except requests.exceptions.RequestException as e:
            raise DocumentClientError(f"Network error uploading file to {self.instance_name}: {str(e)}")
        except IOError as e:
            raise DocumentClientError(f"Error reading file {file_path}: {str(e)}")
    
    def execute_schema_extraction(self, file_id: str, schema_id: str, schema_version_id: str, client_id: str = "default") -> str:
        """
        Execute schema extraction on a file.
        
        Args:
            file_id: File ID to extract from
            schema_id: Schema ID to use (not used in new endpoint format)
            schema_version_id: Schema version ID to use
            client_id: Client ID (default: "default")
            
        Returns:
            Document ID of created document
            
        Raises:
            DocumentClientError: If request fails
        """
        try:
            print(f"Executing schema extraction in {self.instance_name}...")
            
            # Use the correct schema version execute endpoint
            url = f"{self.base_url}/SchemaService/SchemaVersions/{schema_version_id}/SchemaService.execute"
            
            payload = {
                "fileId": file_id,
                "clientId": client_id
            }
            
            print_info(f"Request URL: {url}")
            print_info(f"Schema Version ID: {schema_version_id}")
            print_info(f"File ID: {file_id}")
            print_info(f"Payload: {payload}")
            
            response = requests.post(url, headers=self.headers, json=payload, timeout=30)
            
            print_info(f"Response status: {response.status_code}")
            print_info(f"Actual URL called: {response.url}")
            
            if response.status_code in [200, 201]:
                result = response.json()
                
                print_info(f"Full response: {result}")
                
                # The response has nested structure: result["execute"]["documentId"]
                execute_data = result.get("execute", {})
                document_id = execute_data.get("documentId")
                
                if not document_id:
                    raise DocumentClientError(f"documentId not found in extraction response from {self.instance_name}")
                
                print_success(f"Started extraction in {self.instance_name}: Document ID {document_id}")
                return document_id
            else:
                error_msg = f"Failed to execute extraction in {self.instance_name}: HTTP {response.status_code}"
                try:
                    error_data = response.json()
                    if "error" in error_data:
                        error_msg += f" - {error_data['error'].get('message', response.text)}"
                except:
                    error_msg += f" - {response.text}"
                
                raise DocumentClientError(error_msg)
                
        except requests.exceptions.RequestException as e:
            raise DocumentClientError(f"Network error executing extraction in {self.instance_name}: {str(e)}")
    
    def poll_document_status(self, document_id: str, max_attempts: int = 60, interval: int = 5) -> Dict[str, Any]:
        """
        Poll document status until extraction is complete or fails.
        
        Args:
            document_id: Document ID to poll
            max_attempts: Maximum number of polling attempts (default: 60)
            interval: Seconds between polls (default: 5)
            
        Returns:
            Final document data
            
        Raises:
            DocumentClientError: If polling fails or times out
        """
        try:
            import time
            
            print(f"Polling document {document_id} status in {self.instance_name}...")
            print_info(f"Max attempts: {max_attempts}, Interval: {interval}s")
            
            for attempt in range(1, max_attempts + 1):
                # Get document status - use REST format
                url = f"{self.base_url}/DocumentService/Documents/{document_id}"
                
                if attempt == 1:
                    print_info(f"Polling URL: {url}")
                    print_info(f"Document ID being polled: '{document_id}'")
                
                response = requests.get(url, headers=self.headers, timeout=30)
                
                if response.status_code == 200:
                    document = response.json()
                    status = document.get("status", "unknown")
                    
                    print_info(f"Attempt {attempt}/{max_attempts}: Status = {status}")
                    
                    # Check if extraction is complete
                    if status in ["confirmed", "completed", "extracted", "reviewNeeded"]:
                        print_success(f"Document extraction complete: {status}")
                        return document
                    elif status in ["failed", "error"]:
                        error_msg = f"Document extraction failed with status: {status}"
                        raise DocumentClientError(error_msg)
                    
                    # Still processing, wait before next poll
                    if attempt < max_attempts:
                        time.sleep(interval)
                else:
                    print_warning(f"Poll attempt {attempt} failed: HTTP {response.status_code}")
                    try:
                        error_data = response.json()
                        print_warning(f"Error response: {error_data}")
                    except:
                        print_warning(f"Error response text: {response.text}")
                    
                    if attempt < max_attempts:
                        time.sleep(interval)
            
            # Timeout
            raise DocumentClientError(f"Polling timed out after {max_attempts} attempts")
            
        except requests.exceptions.RequestException as e:
            raise DocumentClientError(f"Network error polling document in {self.instance_name}: {str(e)}")
    
    def get_all_schema_entities(self) -> List[Dict[str, Any]]:
        """
        Get all schema entities from the instance.
        
        Returns:
            List of all schema entities
            
        Raises:
            DocumentClientError: If request fails
        """
        try:
            print(f"Fetching all schema entities from {self.instance_name}...")
            
            url = f"{self.base_url}/SchemaService/SchemaEntities"
            response = requests.get(url, headers=self.headers, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                # Handle OData response format
                entities = data.get("value", []) if "value" in data else []
                print_success(f"Retrieved {len(entities)} schema entities from {self.instance_name}")
                return entities
            else:
                error_msg = f"Failed to get all schema entities from {self.instance_name}: HTTP {response.status_code}"
                try:
                    error_data = response.json()
                    if "error" in error_data:
                        error_msg += f" - {error_data['error'].get('message', response.text)}"
                except:
                    error_msg += f" - {response.text}"
                
                raise DocumentClientError(error_msg)
                
        except requests.exceptions.RequestException as e:
            raise DocumentClientError(f"Network error getting all schema entities from {self.instance_name}: {str(e)}")
