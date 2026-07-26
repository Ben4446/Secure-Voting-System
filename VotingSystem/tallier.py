#Tallier Component
#Retrieves ballots after election closes, computes tally, and outputs results.
#Includes authority control through Shamir Secret Sharing (threshold authorization).


import argparse
from voting_server import VotingServer
from typing import List, Tuple, Optional
import hashlib
from secretsharing import sss_reconstruct, SECP256R1_ORDER


class Tallier:
    
    #Tallier: Retrieves stored ballots from the voting server after the election is closed, computes the tally and outputs the election result.
    
    def __init__(self, name: str, election_id: str, threshold: int = 0, commit_hex: Optional[str] = None):
        self.name = name
        self.election_id = election_id
        self.tally_results = {}
        # Authority control fields
        self.threshold = threshold
        self.commit_hex = commit_hex  # sha256(secret)
        self._shares: List[Tuple[int, int]] = []
        self._authorized = (threshold == 0)  # If no threshold configured, treat as authorized

    def submit_share(self, share: Tuple[int, int]) -> bool:
        #Submit a Shamir share (x, y). When enough shares are collected, authorize tally.
        if self._authorized:
            print(f"(Tallier) Already authorized; extra share ignored.")
            return True
        self._shares.append(share)
        print(f"(Tallier) Received share x={share[0]}. Total shares: {len(self._shares)}/{self.threshold}")
        if len(self._shares) >= self.threshold:
            try:
                secret = sss_reconstruct(self._shares[: self.threshold], SECP256R1_ORDER)
                commit = hashlib.sha256(int(secret).to_bytes(32, "big")).hexdigest()
                if commit == self.commit_hex:
                    self._authorized = True
                    print(f"(Tallier) Authorization successful (threshold reached).")
                    return True
                else:
                    print(f"(Tallier) Authorization failed: commitment mismatch.")
                    return False
            except Exception as e:
                print(f"(Tallier) Authorization error: {e}")
                return False
        return False
    
    def tally_votes(self, voting_server: VotingServer):
        #Retrieves ballots from the voting server and computes the tally.
        #Only works after election is closed by the election admin.
        
        if not self._authorized:
            print("(Tallier) Not authorized to tally. Submit sufficient shares first.")
            return None
        print(f"(Tallier) {self.name} requesting ballots for election {self.election_id}...")
        
        ballots = voting_server.retrieve_ballots(self.name)
        
        if ballots is None:
            print(f"(Tallier) Cannot tally votes. Election must be closed first.")
            return None
        
        #Count votes
        self.tally_results = {}
        for voter_name, ballot in ballots:
            if ballot not in self.tally_results:
                self.tally_results[ballot] = 0
            self.tally_results[ballot] += 1
        
        print(f"(Tallier) Tally completed by {self.name}. Total ballots counted: {len(ballots)}")
        return self.tally_results
    
    def publish_results(self):
        """Publishes the election results."""
    
        print(f"(Tallier) ELECTION RESULTS for Election {self.election_id}")
        print(f"(Tallier) Published by {self.name}")
        
        if not self.tally_results:
            print(f"(Tallier) No results to publish. Tally must be computed first.")
            return
        
        total_votes = sum(self.tally_results.values())
        print(f"(Tallier) Total votes cast: {total_votes}")
        print(f"(Tallier) Results:")
        
        #Sort by vote count (descending)
        sorted_results = sorted(self.tally_results.items(), key=lambda x: x[1], reverse=True)
        for candidate, votes in sorted_results:
            percentage = (votes / total_votes * 100) if total_votes > 0 else 0
            print(f"(Tallier)   {candidate}: {votes} votes ({percentage:.1f}%)")
        
        return self.tally_results


if __name__ == "__main__":
    print("Tallier - Run as a module")
    print("Use the main system to interact with the tallier")
