#Cryptographic Utilities
#Provides ECC (Elliptic Curve Cryptography) for ECDSA signing.
#Uses NIST P-256 (SECP256R1) curve.


import time
import os
import base64
import json
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.serialization import (
    Encoding,
    PublicFormat,
    load_pem_public_key,
)
from cryptography.exceptions import InvalidSignature


def generate_keypair():
    #Generates a new ECC private key.
    return ec.generate_private_key(ec.SECP256R1())


def get_public_key(private_key):
    #Returns the public key associated with a private key.
    return private_key.public_key()


def serialize_public_key(public_key) -> str:
    #Serializes a public key to a PEM-encoded string.
    pem = public_key.public_bytes(Encoding.PEM, PublicFormat.SubjectPublicKeyInfo)
    return base64.urlsafe_b64encode(pem).decode("ascii")


def load_public_key_from_str(pem_b64: str):
    #Loads a public key from a base64-encoded PEM string.
    pem = base64.urlsafe_b64decode(pem_b64.encode("ascii"))
    return load_pem_public_key(pem)


def sign_data(private_key, data: bytes) -> str:
    #Signs data using ECDSA and returns base64-encoded signature.
    signature = private_key.sign(data, ec.ECDSA(hashes.SHA256()))
    return base64.urlsafe_b64encode(signature).decode("ascii")


def verify_signature(public_key, data: bytes, signature_b64: str) -> bool:
    #Verifies an ECDSA signature. Returns True if valid, False otherwise.
    try:
        signature = base64.urlsafe_b64decode(signature_b64.encode("ascii"))
        public_key.verify(signature, data, ec.ECDSA(hashes.SHA256()))
        return True
    except (InvalidSignature, Exception):
        return False


def create_permit(private_key, voter_id: str, validity_seconds: int = 3600) -> str:
    
    #Creates a signed permit token.
    #Format: base64(payload).base64(signature)
    #Payload: {"voter": voter_id, "exp": timestamp}
    
    
    payload = {"voter": voter_id,"nonce": base64.urlsafe_b64encode(os.urandom(16)).decode('ascii'),"exp": int(time.time()) + validity_seconds}
    payload_bytes = json.dumps(payload, sort_keys=True).encode("utf-8")
    payload_b64 = base64.urlsafe_b64encode(payload_bytes).decode("ascii")
    
    sig_b64 = sign_data(private_key, payload_bytes)
    
    return f"{payload_b64}.{sig_b64}"


def verify_permit(public_key, token: str):
    
    #Verifies a permit token.
    #Returns (voter_id, valid_boolean)
    
    try:
        payload_b64, sig_b64 = token.split(".")
        payload_bytes = base64.urlsafe_b64decode(payload_b64.encode("ascii"))
        payload = json.loads(payload_bytes)
        
        if not verify_signature(public_key, payload_bytes, sig_b64):
            return None, False
            
        if time.time() > payload.get("exp", 0):
            return payload.get("voter"), False  # Expired
            
        return payload.get("voter"), True
        
    except Exception:
        return None, False