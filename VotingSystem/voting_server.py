
#Voting Server Component
#Receives, processes, and stores ballots while election is open; rejects when closed.

#TCP mode:
#When run as a script, can start a simple TCP server that accepts one JSON message 
#Responds with {"ok": true} or {"ok": false, "error": "reason"}

import json
import argparse
from typing import Dict
from election_administrator import ElectionAdministrator
from registrar import Registrar
from ecdsa import load_public_key_from_str, verify_signature


class VotingServer:
    
    #Voting Server: Receives, processes and stores ballots from voters while the election is open; rejects ballots when the election is closed.
    
    def __init__(self, name, server_id, election_admin, registrar):
        self.name = name
        self.server_id = server_id
        self.election_admin = election_admin
        self.registrar = registrar
        self.stored_ballots = []  # List of stored ballots: (voter_name, ballot)
        self.voters_who_voted = set()  # Track who has already voted
        self.voter_public_keys: Dict[str, str] = {}  # voter_id -> b64(pubkey pem)
    
    def receive_signed_ballot(self, payload: dict, signature_b64: str) -> bool:
        #Processes a signed ballot payload containing voter, ballot, nonce, ts, pubkey.
        if not self.election_admin.get_status():
            print(f"(VotingServer) REJECTED(SIGNED): Election closed.")
            return False
        voter = payload.get("voter")
        ballot = payload.get("ballot")
        pubkey_b64 = payload.get("pubkey")

        if not isinstance(voter, str) or not isinstance(ballot, str) or not isinstance(pubkey_b64, str):
            print("(VotingServer) REJECTED(SIGNED): Invalid payload fields.")
            return False
        if not self.registrar.is_voter_eligible(voter):
            print(f"(VotingServer) REJECTED(SIGNED): Voter '{voter}' not eligible.")
            return False
        if voter in self.voters_who_voted:
            print(f"(VotingServer) REJECTED(SIGNED): Voter '{voter}' already voted.")
            return False
        
        #store or verify pubkey consistency
        existing = self.voter_public_keys.get(voter)
        if existing and existing != pubkey_b64:
            print(f"(VotingServer) REJECTED(SIGNED): Public key mismatch for voter '{voter}'.")
            return False
        #payload bytes for signature verification

        try:
            payload_bytes = json.dumps(payload, sort_keys=True).encode("utf-8")
            pubkey = load_public_key_from_str(pubkey_b64)
            if not verify_signature(pubkey, payload_bytes, signature_b64):
                print(f"(VotingServer) REJECTED(SIGNED): Bad signature for voter '{voter}'.")
                return False
        except Exception as e:
            print(f"(VotingServer) REJECTED(SIGNED): Error verifying signature: {e}")
            return False
        
        # accept
        self.voter_public_keys[voter] = pubkey_b64
        self.stored_ballots.append((voter, ballot))
        self.voters_who_voted.add(voter)
        print(f"(VotingServer) ACCEPTED(SIGNED): Ballot from '{voter}' stored.")
        return True
    
    def get_ballot_count(self):
        #Returns the number of stored ballots.
        return len(self.stored_ballots)
    
    def retrieve_ballots(self, requester):
        #Retrieves all stored ballots. Only allowed after election is closed.
        #Typically called by the Tallier.

        if self.election_admin.get_status():
            print(f"(Server) REJECTED: Cannot retrieve ballots. Election is still open.")
            return None
        
        print(f"(Server) Ballots retrieved by {requester}. Total ballots: {len(self.stored_ballots)}")
        return self.stored_ballots.copy()
    
    def save_ballots(self, filename='stored_ballots.json'):
        #Saves ballots to a JSON file
        data = {
            'ballots': [{'voter': voter, 'ballot': ballot} for voter, ballot in self.stored_ballots],
            'voters_who_voted': list(self.voters_who_voted)
        }
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
        print(f"(Server) Ballots saved to {filename}")
    
    def load_ballots(self, filename='stored_ballots.json'):
        #Loads ballots from a JSON file
        try:
            with open(filename, 'r') as f:
                data = json.load(f)
                self.stored_ballots = [(b['voter'], b['ballot']) for b in data.get('ballots', [])]
                self.voters_who_voted = set(data.get('voters_who_voted', []))
            print(f"(Server) Ballots loaded from {filename}")
            return True
        except FileNotFoundError:
            print(f"(Server) No ballot file found: {filename}")
            return False

