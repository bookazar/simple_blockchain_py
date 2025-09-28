
import hashlib, json, time
from dataclasses import dataclass, field
from typing import List

DIFFICULTY_PREFIX = "0000"

@dataclass
class Transaction:
    sender: str
    recipient: str
    amount: float

@dataclass
class Block:
    index: int
    timestamp: float
    transactions: List[Transaction]
    prev_hash: str
    nonce: int = 0
    hash: str = ""

    def compute_hash(self) -> str:
        block_string = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "transactions": [t.__dict__ for t in self.transactions],
            "prev_hash": self.prev_hash,
            "nonce": self.nonce
        }, sort_keys=True).encode()
        return hashlib.sha256(block_string).hexdigest()

class Blockchain:
    def __init__(self):
        self.unconfirmed: List[Transaction] = []
        self.chain: List[Block] = []
        self.create_genesis_block()

    def create_genesis_block(self):
        genesis = Block(index=0, timestamp=time.time(), transactions=[], prev_hash="0")
        genesis.hash = genesis.compute_hash()
        self.chain.append(genesis)

    @property
    def last_block(self) -> Block:
        return self.chain[-1]

    def add_transaction(self, sender, recipient, amount):
        self.unconfirmed.append(Transaction(sender, recipient, amount))

    def proof_of_work(self, block: Block) -> str:
        block.nonce = 0
        computed = block.compute_hash()
        while not computed.startswith(DIFFICULTY_PREFIX):
            block.nonce += 1
            computed = block.compute_hash()
        return computed

    def add_block(self, block: Block, proof: str) -> bool:
        if block.prev_hash != self.last_block.hash:
            return False
        if not proof.startswith(DIFFICULTY_PREFIX) or proof != block.compute_hash():
            return False
        block.hash = proof
        self.chain.append(block)
        return True

    def mine(self):
        if not self.unconfirmed:
            return False
        new_block = Block(index=len(self.chain),
                          timestamp=time.time(),
                          transactions=self.unconfirmed.copy(),
                          prev_hash=self.last_block.hash)
        proof = self.proof_of_work(new_block)
        added = self.add_block(new_block, proof)
        if added:
            self.unconfirmed.clear()
        return added

    def is_valid(self) -> bool:
        for i in range(1, len(self.chain)):
            prev, curr = self.chain[i-1], self.chain[i]
            if curr.prev_hash != prev.hash:
                return False
            if curr.compute_hash() != curr.hash or not curr.hash.startswith(DIFFICULTY_PREFIX):
                return False
        return True

if __name__ == "__main__":
    bc = Blockchain()
    bc.add_transaction("alice", "bob", 10)
    bc.add_transaction("satoshi", "alice", 5.5)
    print("Mining block 1...", bc.mine())
    bc.add_transaction("bob", "carol", 2)
    print("Mining block 2...", bc.mine())
    print("Chain valid:", bc.is_valid())
    for b in bc.chain:
        print(b.index, b.hash[:16], "txs:", len(b.transactions))
