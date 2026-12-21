import random
import os
import sys
import glob
import argparse

# Add parent directory to path so we can import fingerprinting
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fingerprinting.FingerprintingOracles import RandomWpMethodEqOracle
from fingerprinting.ErrorAwarePerfectKnowledge import ErrorAwarePerfectKnowledgeEqOracle
from fingerprinting.ErrorAwareSUL import ErrorAwareSUL
from fingerprinting.FingerprintingLSharp import run_Lsharp
from aalpy.utils import save_automaton_to_file, load_automaton_from_file
from fingerprinting.ErrorAwareLSharp import run_Error_Aware_Lsharp

from aalpy.base import SUL
from aalpy.SULs import MealySUL


class NoConnSUL(SUL):
    """
    System under learning that keeps a multiset of all queries in memory AND accounts for error persistence.
    This multiset/cache is encoded as a tree.
    """

    def __init__(self, sul: SUL):
        super().__init__()
        self.sul = sul
        self.no_conn = False

    def pre(self):
        """
        Reset the system under learning and current node in the cache tree.
        """
        self.sul.pre()
        self.no_conn = False

    def post(self):
        self.sul.post()

    def step(self, letter):
        """
        """
        out = self.sul.step(letter)
        if "CONCLOSED" in out or self.no_conn:
            self.no_conn = True
            return "error"
        return out



def make_error_MQTT_models():
    # Reading in the models and figuring out which are specifications
    folder_path = './mqtt/out/'
    for filename in glob.iglob(folder_path + '/*.dot', recursive=True):
        with open(filename, 'r') as f:
            target = load_automaton_from_file(
                filename, automaton_type='mealy')
            error_outputs = ['CONCLOSED']
            sul = NoConnSUL(MealySUL(target))
            eq_oracle = RandomWpMethodEqOracle(target.get_input_alphabet(), sul, walks_per_state=1000, walk_len=7)
            learned_mealy, info = run_Error_Aware_Lsharp(target.get_input_alphabet(), sul, eq_oracle, reference=None, reference_type=None, automaton_type='mealy',
                                    extension_rule="SepSeq", separation_rule="SepSeq", return_data=True, max_learning_rounds=50, print_level=3)
            save_automaton_to_file(learned_mealy,f"{filename[:-4]}_error.dot") 
            print(f"Filename: {filename} Original size: {len(target.states)} New Size: {len(learned_mealy.states)}")
            
make_error_MQTT_models()