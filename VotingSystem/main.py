#Main Secure Electronic Voting System
#Integrates all components: Administrator, Registrar, Server, Tallier, Client and methods (ecdsa, sss and e2e)

#ECC Authentication of the votes 
#Shamirs Seecret Sharing for Authority Control 

#Election Process:
#Admin opens the election
#Registrar registers voters and publishes eligible voter list
#Voters submit ballots via Voting Client while election is open
#Admin closes the election
#Tallier retrieves ballots, computes tally, and publishes results



import os
import hashlib
from election_administrator import ElectionAdministrator
from registrar import Registrar
from voting_server import VotingServer
from tallier import Tallier
from voting_client import VotingClient
from ecdsa import generate_keypair, serialize_public_key, sign_data
from secretsharing import sss_split, SECP256R1_ORDER

#Test script to show the complete voting system working and all of its components
def run_demo():

    print("Secure Voting System\n")
    
    # 1. Create election administrator
    admin = ElectionAdministrator("Admin", "SCCElection")
    
    # 2. Create registrar and register voters BEFORE election opens
    registrar = Registrar("Bob Registrar", "")
    print("\nVoter Registration Phase")
    registrar.register_voter("Ben")
    registrar.register_voter("Reece")
    registrar.register_voter("Eve")
    registrar.register_voter("Luke")
    
    print("\nPublishing Voter List")
    registrar.publish_voter_list()
    registrar.save_voter_list()
    
    # 3. Authority control setup (Shamir Secret Sharing)
    n, t = 5, 3
    # random secret in field [1, order-1]
    rnd = int.from_bytes(os.urandom(32), "big") % SECP256R1_ORDER
    secret = rnd if rnd != 0 else 1
    shares = sss_split(secret, n=n, t=t, p=SECP256R1_ORDER)
    commit_hex = hashlib.sha256(secret.to_bytes(32, "big")).hexdigest()
    print("\nAuthority Control (Shamir SS)")
    print(f"Threshold: {t} of {n}")
    for x, y in shares:
        print(f"Share: x={x}, y={y}")

    # 4. Create voting server
    voting_server = VotingServer("Main Server", "", admin, registrar)
    
    # 5. Try to vote BEFORE election opens (should be rejected)
    print("\nAttempting to vote before election opens")
    client1 = VotingClient("Ben")
    client1.submit_ballot(voting_server, "Candidate A")
    
    # 6. Open the election using parse_command
    print("\nOpening Election")
    admin.parse_command('open')
    
    # 7. Voters submit ballots
    print("\nVoting Phase")
    client1 = VotingClient("Ben")
    client1.submit_ballot(voting_server, "Candidate A")
    
    client2 = VotingClient("Reece")
    client2.submit_ballot(voting_server, "Candidate B")
    
    client3 = VotingClient("Eve")
    client3.submit_ballot(voting_server, "Candidate A")
    
    client4 = VotingClient("Luke")
    client4.submit_ballot(voting_server, "Candidate C")
    
    # Try double voting (should be rejected)
    print("\nAttempting double voting")
    client1.submit_ballot(voting_server, "Candidate B")
    
    # Try voting with ineligible voter (should be rejected)
    print("\nAttempting vote from ineligible voter")
    client5 = VotingClient("Panda")
    client5.submit_ballot(voting_server, "Candidate A")
    
    # 8. Close the election using parse_command
    print("\nClosing Election")
    admin.parse_command('close')
    voting_server.save_ballots()
    
    # 9. Try to vote AFTER election closes (should be rejected)
    print("\nAttempting to vote after election closes")
    client_late = VotingClient("Reece")
    client_late.submit_ballot(voting_server, "Candidate C")
    
    # 10. Tally votes (requires threshold authorization)
    print("\nTallying Votes")
    tallier = Tallier("Tallier", "SCCElection", threshold=t, commit_hex=commit_hex)
    # Submit the first t shares to authorize
    for i in range(t):
        tallier.submit_share(shares[i])
    tallier.tally_votes(voting_server)
    
    # 11. Publish results
    print("\nPublishing Results")
    tallier.publish_results()


if __name__ == "__main__":
    run_demo()

