"""
Secure Read-Only API Client for Workboard
Enforces read-only operations even if token has write permissions
"""

import os
import requests
import logging
from datetime import datetime
from typing import Dict, Optional, List
from enum import Enum


# Setup audit logging
logging.basicConfig(
    filename='api_audit.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)


class HTTPMethod(Enum):
    """Allowed HTTP methods"""
    GET = "GET"
    # POST, PUT, PATCH, DELETE are intentionally excluded


class SecureWorkboardClient:
    """
    Read-only client for Workboard API.
    Enforces security policies:
    - Only GET requests allowed
    - Endpoint whitelist validation
    - All requests are logged
    - Token never exposed in logs or errors
    """

    # Whitelist of allowed read-only endpoints
    ALLOWED_ENDPOINTS = [
        '/metric/list',
        '/metric/mymetrics',
        '/metric/get',
        '/scorecard/list',
        '/scorecard/get',
        '/objective/list',
        '/objective/get',
    ]

    def __init__(self, api_token: str, base_url: str = 'https://www.myworkboard.com/wb/apis'):
        """
        Initialize secure client.

        Args:
            api_token: Workboard API token (stored securely, never logged)
            base_url: API base URL
        """
        if not api_token:
            raise ValueError("API token is required")

        self._api_token = api_token  # Private, never exposed
        self.base_url = base_url.rstrip('/')

        logging.info("SecureWorkboardClient initialized")

    def _is_endpoint_allowed(self, endpoint: str) -> bool:
        """
        Check if endpoint is in the whitelist.

        Args:
            endpoint: API endpoint path

        Returns:
            True if allowed, False otherwise
        """
        # Normalize endpoint
        endpoint = endpoint.lstrip('/')
        endpoint_base = '/' + endpoint.split('?')[0]  # Remove query params for checking

        return any(allowed in endpoint_base for allowed in self.ALLOWED_ENDPOINTS)

    def _validate_request(self, endpoint: str, method: str) -> None:
        """
        Validate that request meets security policies.

        Args:
            endpoint: API endpoint
            method: HTTP method

        Raises:
            SecurityException: If request violates security policy
        """
        # Only GET requests allowed
        if method != HTTPMethod.GET.value:
            error_msg = f"BLOCKED: Write operation attempted - {method} {endpoint}"
            logging.error(error_msg)
            raise SecurityException(
                f"Write operations are not allowed. Only GET requests permitted. "
                f"Attempted: {method}"
            )

        # Check endpoint whitelist
        if not self._is_endpoint_allowed(endpoint):
            error_msg = f"BLOCKED: Unauthorized endpoint - {endpoint}"
            logging.warning(error_msg)
            raise SecurityException(
                f"Endpoint '{endpoint}' is not in the allowed list. "
                f"Allowed endpoints: {', '.join(self.ALLOWED_ENDPOINTS)}"
            )

    def _make_request(self, endpoint: str, params: Optional[Dict] = None) -> Dict:
        """
        Make a validated read-only API request.

        Args:
            endpoint: API endpoint (e.g., '/metric/list')
            params: Optional query parameters

        Returns:
            API response data

        Raises:
            SecurityException: If request violates security policy
            APIException: If API request fails
        """
        method = HTTPMethod.GET.value

        # Validate request against security policies
        self._validate_request(endpoint, method)

        # Build URL
        url = f"{self.base_url}/{endpoint.lstrip('/')}"

        # Build headers (token never logged)
        headers = {
            'Authorization': f'Bearer {self._api_token}',
            'Content-Type': 'application/json'
        }

        # Log request (without token)
        logging.info(f"API Request: GET {endpoint} | Params: {params}")

        try:
            response = requests.get(url, headers=headers, params=params, timeout=30)

            # Log response status
            logging.info(f"API Response: {response.status_code} for {endpoint}")

            if response.status_code == 200:
                return response.json()
            else:
                error_msg = f"API error {response.status_code}: {response.text[:200]}"
                logging.error(f"API Error: {response.status_code} for {endpoint}")
                raise APIException(error_msg)

        except requests.exceptions.RequestException as e:
            logging.error(f"Request failed for {endpoint}: {str(e)}")
            raise APIException(f"Request failed: {str(e)}")

    def get_metrics(self, scorecard_id: Optional[str] = None) -> List[Dict]:
        """
        Fetch metrics/KRs from Workboard.

        Args:
            scorecard_id: Optional scorecard ID to filter metrics

        Returns:
            List of metrics
        """
        params = {}
        if scorecard_id:
            params['scorecardId'] = scorecard_id

        data = self._make_request('/metric/list', params=params)

        # Handle different response structures
        if isinstance(data, list):
            return data

        # Try to find metrics in response
        for key in ['metrics', 'krs', 'keyResults', 'data', 'items']:
            if key in data and isinstance(data[key], list):
                return data[key]

        return []

    def get_my_metrics(self, scorecard_id: Optional[str] = None) -> List[Dict]:
        """
        Fetch user's assigned metrics.

        Args:
            scorecard_id: Optional scorecard ID to filter metrics

        Returns:
            List of metrics
        """
        params = {}
        if scorecard_id:
            params['scorecardId'] = scorecard_id

        data = self._make_request('/metric/mymetrics', params=params)

        # Handle different response structures
        if isinstance(data, list):
            return data

        for key in ['metrics', 'krs', 'keyResults', 'data', 'items']:
            if key in data and isinstance(data[key], list):
                return data[key]

        return []


class SecurityException(Exception):
    """Raised when a security policy is violated"""
    pass


class APIException(Exception):
    """Raised when API request fails"""
    pass


# Prevent token exposure in error messages
def safe_str(obj):
    """
    Create string representation that hides sensitive data.
    """
    if isinstance(obj, SecureWorkboardClient):
        return f"SecureWorkboardClient(base_url='{obj.base_url}')"
    return str(obj)


# Add to SecureWorkboardClient
SecureWorkboardClient.__repr__ = lambda self: safe_str(self)
SecureWorkboardClient.__str__ = lambda self: safe_str(self)
