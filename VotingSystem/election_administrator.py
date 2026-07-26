import argparse
import json

#Election Administrator Component
#Opens and closes the election 

class ElectionAdministrator:

    
    def __init__(self, name, election_id):
        self.name = name
        self.election_id = election_id
        self.is_open = False  # Boolean: True = open, False = closed
        self.save_state() # Initialize state file
    

    #Opens or closes with election_admin.py --coommand <open/close>

    def parse_command(self, command):
        command = command.lower().strip()
        
        if command == 'open':
            return self.open_election()
        elif command == 'close':
            return self.close_election()
        else:
            print(f"(ElectionAdmin) Invalid command '{command}'. Use 'open' or 'close'.")
            return False
    
    #Open the election
    def open_election(self):
        if not self.is_open:
            self.is_open = True
            self.save_state()
            print(f"(ElectionAdmin) Election {self.election_id} opened by {self.name}.")
            return True
        else:
            print(f"(ElectionAdmin) Cannot open election. Election is already open.")
            return False
    
    #Close the election
    def close_election(self):
        if self.is_open:
            self.is_open = False
            self.save_state()
            print(f"(ElectionAdmin) Election {self.election_id} closed by {self.name}.")
            return True
        else:
            print(f"(ElectionAdmin) Cannot close election. Election is already closed.")
            return False
    
    def save_state(self, filename='election_state.json'):
        state = {
            "election_id": self.election_id,
            "is_open": self.is_open,
            "admin": self.name
        }
        try:
            with open(filename, 'w') as f:
                json.dump(state, f, indent=2)
            # print(f"(ElectionAdmin) State saved to {filename}")
        except Exception as e:
            print(f"(ElectionAdmin) Failed to save state: {e}")

    #Returns election state (open/closed)
    def get_status(self):
        return self.is_open


#Command-line interface to open/close the election

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Election Administrator - Control Election State",
        epilog="Example: python election_administrator.py --command open"
    )
    
    parser.add_argument(
        '--command',
        choices=['open', 'close'],
        required=False,
        help='Election administration command: open or close the election'
    )
    
    parser.add_argument(
        '--name',
        default='Admin',
        help='Administrator name'
    )
    
    parser.add_argument(
        '--election-id',
        default='ELECTION-2025',
        help='Election ID'
    )
    
    args = parser.parse_args()
    
    admin = ElectionAdministrator(args.name, args.election_id)
    admin.parse_command(args.command)
