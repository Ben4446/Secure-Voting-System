
import argparse
import json

#Registrar Component
#Registers voters and publishes eligible voter list before election opens.

class Registrar:
    
    def __init__(self, name, registrar_id):
        self.name = name
        self.registrar_id = registrar_id
        self.eligible_voters = []
        self.voter_list_published = False
    
    #Register a voter while the election is closed
    def register_voter(self, voter_name):

        #Register a voter only if the election is currently closed.
        #Election open/closed state is read from 'election_state.json'.
        #Expected structure: {"is_open": true|false}
        #If the state file is missing, we assume the election is closed.
        # Check election state from the election_state.json file

        try:
            with open('election_state.json', 'r') as f:
                state = json.load(f)
            election_open = bool(state.get('is_open', False))
        except FileNotFoundError:
            election_open = False  # Assume closed state if no file found

        if election_open:
            print(f"(Registrar) Cannot register '{voter_name}'; election is currently OPEN.")
            return False

        if voter_name not in self.eligible_voters:
            self.eligible_voters.append(voter_name)
            print(f"(Registrar) Voter '{voter_name}' registered by {self.name}")
            return True
        else:
            print(f"(Registrar) Voter '{voter_name}' already registered.")
            return False
    
    #Make a list of all the elegible voters 
    def publish_voter_list(self):
        #Publishes the list of eligible voters before election opens.
        self.voter_list_published = True
        print(f"(Registrar) Eligible voter list published by {self.name}:")
        print(f"(Registrar) Total eligible voters: {len(self.eligible_voters)}")
        for voter in self.eligible_voters:
            print(f"(Registrar)   - {voter}")
        return self.eligible_voters.copy()
    
    def is_voter_eligible(self, voter_name):
        #Checks if a voter is on the eligible voter list.
        return voter_name in self.eligible_voters
    
    def save_voter_list(self, filename='eligible_voters.json'):
        #Saves the voter list to a JSON file.
        with open(filename, 'w') as f:
            json.dump({'eligible_voters': self.eligible_voters}, f, indent=2)
        print(f"(Registrar) Voter list saved to {filename}")
    
    def load_voter_list(self, filename='eligible_voters.json'):
        #Loads the voter list from a JSON file.
        try:
            with open(filename, 'r') as f:
                data = json.load(f)
                self.eligible_voters = data.get('eligible_voters', [])
            print(f"(Registrar) Voter list loaded from {filename}")
            return True
        except FileNotFoundError:
            print(f"(Registrar) No voter list file found: {filename}")
            return False


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Registrar - Manage Voter Registration",
        epilog="Example: python registrar.py --register Alice Bob Ben"
    )
    
    parser.add_argument(
        '--register',
        nargs='+',
        help='Register one or more voters'
    )
    
    parser.add_argument(
        '--publish',
        action='store_true',
        help='Publish the eligible voter list'
    )
    
    parser.add_argument(
        '--name',
        default='Registrar',
        help='Registrar name'
    )
    
    parser.add_argument(
        '--id',
        default='',
        help='Registrar ID'
    )
    
    args = parser.parse_args()
    
    registrar = Registrar(args.name, args.id)
    
    #Load existing voter list if available
    registrar.load_voter_list()
    
    if args.register:
        for voter in args.register:
            registrar.register_voter(voter)
        registrar.save_voter_list()
    
    if args.publish:
        registrar.publish_voter_list()
