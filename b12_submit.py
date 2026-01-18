#!/usr/bin/env python3
"""
B12 Application Submission Script
Submits application via POST request with HMAC-SHA256 signature.
Designed to run via GitHub Actions.
"""

import json
import hmac
import hashlib
import os
import sys
from datetime import datetime, timezone
import urllib.request
import urllib.error


def create_payload(name: str, email: str, resume_link: str, repository_link: str, action_run_link: str) -> bytes:
    """
    Create the JSON payload with sorted keys and compact separators.
    Returns UTF-8 encoded bytes.
    """
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.") + \
                f"{datetime.now(timezone.utc).microsecond // 1000:03d}Z"
    
    payload = {
        "action_run_link": action_run_link,
        "email": email,
        "name": name,
        "repository_link": repository_link,
        "resume_link": resume_link,
        "timestamp": timestamp,
    }
    
    # Compact JSON with sorted keys, no extra whitespace
    json_str = json.dumps(payload, separators=(',', ':'), sort_keys=True)
    return json_str.encode('utf-8')


def compute_signature(payload: bytes, secret: str) -> str:
    """
    Compute HMAC-SHA256 signature of the payload.
    Returns the signature in format: sha256={hex-digest}
    """
    signature = hmac.new(
        key=secret.encode('utf-8'),
        msg=payload,
        digestmod=hashlib.sha256
    ).hexdigest()
    
    return f"sha256={signature}"


def submit_application(payload: bytes, signature: str) -> dict:
    """
    POST the application to B12's submission endpoint.
    """
    url = "https://b12.io/apply/submission"
    
    request = urllib.request.Request(
        url,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "X-Signature-256": signature,
        },
        method="POST"
    )
    
    with urllib.request.urlopen(request) as response:
        return json.loads(response.read().decode('utf-8'))


def main():
    name = "Umar Bin Khalid"
    email = "umar.ubk@gmail.com"
    resume_link = "https://www.linkedin.com/in/umar-ubk" 
    
    # These are populated from environment variables in GitHub Actions
    repository_link = os.environ.get("REPOSITORY_LINK", "https://github.com/yourusername/yourrepo")
    action_run_link = os.environ.get("ACTION_RUN_LINK", "https://github.com/yourusername/yourrepo/actions/runs/123")
    
    # Signing secret (treat as secret in implementation)
    signing_secret = os.environ.get("SIGNING_SECRET", "hello-there-from-b12")
    
    print("=" * 60)
    print("B12 Application Submission")
    print("=" * 60)
    
    # Create payload
    payload = create_payload(name, email, resume_link, repository_link, action_run_link)
    print(f"\nPayload: {payload.decode('utf-8')}")
    
    # Compute signature
    signature = compute_signature(payload, signing_secret)
    print(f"\nX-Signature-256: {signature}")
    
    # Submit application
    print("\nSubmitting application...")
    try:
        response = submit_application(payload, signature)
        print("\n" + "=" * 60)
        print("SUCCESS!")
        print("=" * 60)
        print(f"\nResponse: {response}")
        
        if "receipt" in response:
            print(f"\n{'*' * 60}")
            print(f"RECEIPT: {response['receipt']}")
            print(f"{'*' * 60}")
            print("\nCopy the receipt above and paste it into the submission form!")
        
        return 0
    except urllib.error.HTTPError as e:
        print(f"\nHTTP Error: {e.code} - {e.reason}")
        print(f"Response: {e.read().decode('utf-8')}")
        return 1
    except Exception as e:
        print(f"\nError: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
