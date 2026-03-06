import json
import os

class QTablePersistence:
    def __init__(self, filepath='q_table.json'):
        self.filepath = filepath
    
    def save(self, q_table):
        with open(self.filepath, 'w') as f:
            json.dump(q_table, f, indent=2)
    
    def load(self):
        if os.path.exists(self.filepath):
            with open(self.filepath, 'r') as f:
                return json.load(f)
        return {}
