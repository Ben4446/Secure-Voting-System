#Voting Client 
#Client-side application for voters to submit ballots while election is open.

import argparse
import socket
import json
import os
import base64
import time
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import serialization
from ecdsa import sign_data, serialize_public_key


#Interface for the for the voters to submit their ballots
class VotingClient:

    def __init__(self, voter_name):
        self.voter_name = voter_name
        self._priv = self._load_or_create_key()
        self._pub_b64 = serialize_public_key(self._priv.public_key())
    
    def submit_ballot(self, voting_server, ballot):
        
        #Submits a ballot to the voting server.
        #voting_server (VotingServer): The server to submit the ballot to 
        #returns bool True if ballot was accepted, False otherwise

        print(f"(Client) Voter '{self.voter_name}' submitting ballot: '{ballot}'")
        
        # Build signed vote payload
        vote_payload = {
            "voter": self.voter_name,
            "ballot": ballot,
            "nonce": base64.urlsafe_b64encode(os.urandom(12)).decode("ascii"),
            "ts": int(time.time()),
            "pubkey": self._pub_b64,
        }

        payload_bytes = json.dumps(vote_payload, sort_keys=True).encode("utf-8")
        sig_b64 = sign_data(self._priv, payload_bytes)
        
        return voting_server.receive_signed_ballot(vote_payload, sig_b64)

    def _load_or_create_key(self):
        #Load existing private key from disk or create a new one.
        fname = f"voter_{self.voter_name}_priv.pem"
        if os.path.exists(fname):
            with open(fname, "rb") as f:
                return serialization.load_pem_private_key(f.read(), password=None)
        priv = ec.generate_private_key(ec.SECP256R1())
        pem = priv.private_bytes(encoding=serialization.Encoding.PEM,format=serialization.PrivateFormat.PKCS8,encryption_algorithm=serialization.NoEncryption(),)
        with open(fname, "wb") as f:
            f.write(pem)
        return priv

