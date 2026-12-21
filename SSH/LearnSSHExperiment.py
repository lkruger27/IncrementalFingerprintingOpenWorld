from aalpy.utils import load_automaton_from_file
from aalpy.utils.ModelChecking import bisimilar
from aalpy.utils import load_automaton_from_file, save_automaton_to_file
from aalpy.automata import MealyMachine, MealyState
from aalpy.SULs import MealySUL
from aalpy.base.SUL import CacheSUL
from aalpy.base import Oracle, SUL, DeterministicAutomaton
from aalpy.learning_algs import run_Lsharp

import sys
import random
import os
import glob
import pandas as pd
import matplotlib.pyplot as plt
# Add parent directory to path so we can import fingerprinting
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fingerprinting.ErrorAwareSUL import ErrorAwareSUL
from fingerprinting.ErrorAwareCacheSUL import ErrorAwareCacheSUL
from fingerprinting.FingerprintingLSharp import run_Lsharp
from fingerprinting.ErrorAwareLSharp import run_Error_Aware_Lsharp
from fingerprinting.ErrorAwareBisimulations import error_bounded_bisimilarity
import time
import argparse


def state_characterization_set(hypothesis, alphabet, state):
    """
    Return a list of sequences that distinguish the given state from all other states in the hypothesis.
    Args:
        hypothesis: hypothesis automaton
        alphabet: input alphabet
        state: state for which to find distinguishing sequences
    """
    result = []
    for i in range(len(hypothesis.states)):
        if hypothesis.states[i] == state:
            continue
        seq = hypothesis.find_distinguishing_seq(state, hypothesis.states[i], alphabet)
        if seq:
            result.append(tuple(seq))
    return result


def first_phase_it(alphabet, state_cover, depth, char_set):
    """
    Return an iterator that generates all possible sequences for the first phase of the Wp-method.
    Args:
        alphabet: input alphabet
        state_cover: list of states to cover
        depth: maximum length of middle part
        char_set: characterization set
    """
    char_set = char_set or [()]
    for d in range(depth):
        middle = product(alphabet, repeat=d)
        for m in middle:
            for s in state_cover:
                for c in char_set:
                    yield s + m + c


def second_phase_it(hyp, alphabet, difference, depth):
    """
    Return an iterator that generates all possible sequences for the second phase of the Wp-method.
    Args:
        hyp: hypothesis automaton
        alphabet: input alphabet
        difference: set of sequences that are in the transition cover but not in the state cover
        depth: maximum length of middle part
    """
    state_mapping = {}
    for d in range(depth):
        middle = product(alphabet, repeat=d)
        for mid in middle:
            for t in difference:
                _ = hyp.execute_sequence(hyp.initial_state, t + mid)
                state = hyp.current_state
                if state not in state_mapping:
                    state_mapping[state] = state_characterization_set(hyp, alphabet, state)

                for sm in state_mapping[state]:
                    yield t + mid + sm


class RandomWpMethodEqOracle(Oracle):
    """
    Randomized version of the Wp-Method equivalence oracle.
    Random walks stem from fixed prefix (path to the state). At the end of the random
    walk an element from the characterization set is added to the test case.
    """

    def __init__(self, alphabet: list, sul: SUL, target, error_outputs, only_bisim_error=False, min_length=1, expected_length=5, num_tests=5000000):
        """
        Args:

            alphabet: input alphabet

            sul: system under learning

            walks_per_state: number of random walks that should start from each state

            walk_len: length of random walk
        """

        super().__init__(alphabet, sul)
        self.min_length = min_length
        self.expected_length = expected_length
        self.bound = num_tests
        self.target = target
        self.only_bisim_error = only_bisim_error
        self.error_outputs = error_outputs

    def find_cex(self, hypothesis, cache = False):
        if error_bounded_bisimilarity(self.target, hypothesis, self.error_outputs) is None:
            print("Early Stopping!")
            return None
        # fix for non-minimal intermediate hypothesis that can occur in KV
        hypothesis.characterization_set = hypothesis.compute_characterization_set()
        if not hypothesis.characterization_set:
            hypothesis.characterization_set = [(a,) for a in hypothesis.get_input_alphabet()]

        state_mapping = {s : state_characterization_set(hypothesis, self.alphabet, s) for s in hypothesis.states}

        for i in range(self.bound):
            state = random.choice(hypothesis.states)
            input = state.prefix
            limit = self.min_length
            while limit > 0 or random.random() > 1 / (self.expected_length + 1):
                if self.only_bisim_error or self.error_outputs == []:
                    alp = self.alphabet
                else:
                    alp = [i for i in self.alphabet if not self.sul.cache.in_cache(input + (i,)) or (
                    self.sul.cache.in_cache(input + (i,)) and self.sul.cache.in_cache(input + (i,))[-1] != "error")]
                    if len(alp) == 0:
                        break
                letter = random.choice(alp)
                input += (letter,)
                limit -= 1
            if random.random() > 0.5:
                # global suffix with characterization_set
                input += random.choice(hypothesis.characterization_set)
            else:
                # local suffix
                _ = hypothesis.execute_sequence(hypothesis.initial_state, input)
                if state_mapping[hypothesis.current_state]:
                    input += random.choice(state_mapping[hypothesis.current_state])
                else:
                    continue

            seq = input
            out_hyp = hypothesis.compute_output_seq(
                hypothesis.initial_state, seq)
            if 'error' in out_hyp and not (self.only_bisim_error or self.error_outputs == []):
                idx = out_hyp.index('error')
                seq = seq[:idx+1]
                out_hyp = out_hyp[:idx+1]
            out_sul = self.sul.query(seq)
            if tuple(out_hyp) != tuple(out_sul):
                return seq
        return None

def experiment():
    models = []
    names = []
    alphabet = ['UA_PK_NOK ', 'KEX30 ', 'SERVICE_REQUEST_AUTH ', 'SERVICE_REQUEST_CONN ', 'NEWKEYS ', 'CH_REQUEST_PTY ', 'CH_OPEN ', 'CH_DATA ', 'UA_PK_OK ', 'KEXINIT_PROCEED ', 'CH_CLOSE ', 'KEXINIT ', 'CH_EOF ']
    for file in glob.glob("./SSH/*.dot"):
        mealy_machine = load_automaton_from_file(file, automaton_type='mealy')
        models.append(mealy_machine)
        names.append(file[10:-4])

    tests = 500000
    with open('./SSH/L#_results.csv','a') as f:
        f.write('model,eq_oracle,tests,states,equivalent,learning_queries,learning_steps,eq_queries,eq_steps\n')
    for s in range(30):
        random.seed(s)
        for i in range(len(models)):
            m = models[i]
            sul = MealySUL(m)
            eq_oracle = RandomWpMethodEqOracle(alphabet, sul, len(m.states), num_tests=tests)

            learned_mealy, info = run_Lsharp(alphabet, sul, eq_oracle, automaton_type='mealy',
                                    extension_rule="SepSeq", separation_rule="ADS", return_data=True, max_learning_rounds=50, print_level=1)
            with open('./SSH/L#_results.csv','a') as f:
                f.write(f"{names[i]},randomWp,{tests},{info['automaton_size']},{len(m.states)==info['automaton_size']},{info['queries_learning']},{info['steps_learning']},{info['queries_eq_oracle']},{info['steps_eq_oracle']}\n")

def error_experiment():
    models = []
    names = []
    alphabet = ['UA_PK_NOK ', 'KEX30 ', 'SERVICE_REQUEST_AUTH ', 'SERVICE_REQUEST_CONN ', 'NEWKEYS ', 'CH_REQUEST_PTY ', 'CH_OPEN ', 'CH_DATA ', 'UA_PK_OK ', 'KEXINIT_PROCEED ', 'CH_CLOSE ', 'KEXINIT ', 'CH_EOF ']
    
    for file in (f for f in glob.glob("./SSH/*.dot") if not f.endswith("error.dot")):
        mealy_machine = load_automaton_from_file(file, automaton_type='mealy')
        models.append(mealy_machine)
        names.append(file[:-4])
        
    error_outputs = [" NO_CONN "]
    tests = 1000000
    for s in range(10):
        random.seed(s+10)
        # for i in range(len(models)):
        #     m = load_automaton_from_file(f"{names[i]}.dot", automaton_type='mealy')
        #     sul = CacheSUL(MealySUL(m))
        #     eq_oracle = RandomWpMethodEqOracle(alphabet, sul, m, [], num_tests=tests)

        #     learned_mealy, info = run_Lsharp(alphabet, sul, eq_oracle, extension_rule="SepSeq", separation_rule="SepSeq", return_data=True, max_learning_rounds=50, print_level=2)
            
        #     with open('./SSH/L#_error_results.csv','a') as f:
        #         f.write(f"{names[i]},RandomWp,{tests},{info['automaton_size']},{len(m.states)==info['automaton_size']},{info['queries_learning']},{info['steps_learning']},{info['queries_eq_oracle']},{info['steps_eq_oracle']}\n")
         
        # for i in range(len(models)):
        #     m = load_automaton_from_file(f"{names[i]}_error.dot", automaton_type='mealy')
        #     sul = CacheSUL(MealySUL(m))
        #     eq_oracle = RandomWpMethodEqOracle(alphabet, sul, m, error_outputs, only_bisim_error=True, num_tests=tests)

        #     learned_mealy, info = run_Lsharp(alphabet, sul, eq_oracle, extension_rule="SepSeq", separation_rule="SepSeq", return_data=True, max_learning_rounds=50, print_level=2)
            
        #     with open('./SSH/L#_error_results.csv','a') as f:
        #         f.write(f"{names[i]}_error,RandomWp,{tests},{info['automaton_size']},{len(m.states)==info['automaton_size']},{info['queries_learning']},{info['steps_learning']},{info['queries_eq_oracle']},{info['steps_eq_oracle']}\n")
    
        for i in range(len(models)):
            m = load_automaton_from_file(f"{names[i]}_error.dot", automaton_type='mealy')
            sul = ErrorAwareSUL(m,error_outputs)
            eq_oracle = RandomWpMethodEqOracle(alphabet, sul, m, error_outputs, num_tests=tests)

            learned_mealy, info = run_Error_Aware_Lsharp(alphabet, sul, eq_oracle, reference=None, reference_type=None, automaton_type='mealy',
                                    extension_rule="SepSeq", separation_rule="SepSeq", return_data=True, max_learning_rounds=50, print_level=2)
            
            with open('./SSH/L#_error_results.csv','a') as f:
                f.write(f"{names[i]}_error,ErrorRandomWp,{tests},{info['automaton_size']},{len(m.states)==info['automaton_size']},{info['queries_learning']},{info['steps_learning']},{info['queries_eq_oracle']},{info['steps_eq_oracle']}\n")


def evaluation():
    df = pd.read_csv("./SSH/L#_results.csv")
    df['Inputs'] = 13
    df['Copies'] = 5
    df['Learning Symbols'] = df['learning_queries'] + df['learning_steps']
    df['Testing Symbols'] = df['eq_queries'] + df['eq_steps']
    df = df.groupby(['model']).mean(numeric_only=True)
    print(df.to_latex(columns=['model', 'states', 'Inputs', 'Copies', 'Learning Symbols', 'Testing Symbols'],float_format="%.0f" ))

def error_evaluation():
    df = pd.read_csv("./SSH/L#_error_results.csv")
    df["learning_total"] = df["learning_queries"] + df["learning_steps"]
    
    def get_category(row):
        if "error" in row["model"]:
            return "error" + f"{row['eq_oracle']}"
        else:
            return f"{row['eq_oracle']}"

    df["category"] = df.apply(get_category, axis=1)

    # Average over models per category
    avg = (
        df.groupby("category")["learning_total"]
        .mean()
        .sort_values()
    )


    plt.figure(figsize=(8, 5))
    avg.plot(kind="bar")
    plt.ylabel("Average Learning Queries + Learning Steps")
    plt.xlabel("Algorithm / EQ Oracle")
    plt.title("Average Learning Effort by Algorithm and EQ Oracle")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    
    plt.savefig("learning_effort_average.png", dpi=300, bbox_inches="tight")
    plt.close()
    
# error_experiment()
error_evaluation()
        
        



