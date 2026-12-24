import unittest
from agenttrace.store import digest, verify

class HashTest(unittest.TestCase):
    def test_tamper(self):
        event = {"a":1}
        row = dict(seq=1,event=event,previous_hash="GENESIS",digest=digest("GENESIS",event))
        self.assertTrue(verify([row]))
        event["a"]=2
        self.assertFalse(verify([row]))
    def test_order(self):
        self.assertEqual(digest("GENESIS",{"a":1,"b":2}),digest("GENESIS",{"b":2,"a":1}))
