"""
JWT authentication module for Document AI instances.
"""

import requests
from typing import Dict, Any
from requests.auth import HTTPBasicAuth

from .config import InstanceConfig
from .utils import print_success, print_error


class AuthenticationError(Exception):
    """Raised when authentication fails."""
    pass


def get_jwt_token(instance: InstanceConfig, instance_name: str) -> str:
    """
    Get JWT access token using client credentials flow.
    
    Args:
        instance: Instance configuration
        instance_name: Name of instance (for debug logging)
        
    Returns:
        JWT access token
        
    Raises:
        AuthenticationError: If authentication fails
    """
    try:
        print(f"Authenticating with {instance_name}...")
        
        # Prepare request
        url = f"{instance.oauth_url}?grant_type=client_credentials"
        auth = HTTPBasicAuth(instance.client_id, instance.client_secret)
        
        # Make request
        response = requests.get(url, auth=auth, timeout=30)
        
        # Check response
        if response.status_code == 200:
            token_data = response.json()
            access_token = token_data.get("access_token")
            
            if not access_token:
                raise AuthenticationError(f"No access_token in response from {instance_name}")
            
            print_success(f"Authenticated with {instance_name}")
            return access_token
        else:
            error_msg = f"Authentication failed for {instance_name}: HTTP {response.status_code}"
            try:
                error_data = response.json()
                if "error_description" in error_data:
                    error_msg += f" - {error_data['error_description']}"
            except:
                error_msg += f" - {response.text}"
            
            raise AuthenticationError(error_msg)
            
    except requests.exceptions.RequestException as e:
        raise AuthenticationError(f"Network error during authentication with {instance_name}: {str(e)}")


def create_auth_headers(token: str) -> Dict[str, str]:
    """
    Create authorization headers with bearer token.
    
    Args:
        token: JWT access token
        
    Returns:
        Headers dictionary
    """
    return {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
