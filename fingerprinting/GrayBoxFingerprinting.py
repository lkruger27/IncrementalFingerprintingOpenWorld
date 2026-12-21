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

from fingerprinting.ErrorAwareWpMethod import ErrorAwareRandomWpMethodEqOracle, ErrorAwareWpMethodEqOracle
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
                print(f"i {i}")
                return seq
        return None

def get_TLS_models():
    # Reading in the models and figuring out which are specifications
    implementations = []
    specifications = []
    classification = dict()
    counter = 0
    sepseqs = set()
    folder_path = './TLS/'
    for filename in glob.iglob(folder_path + '**/*.dot', recursive=True):
        with open(filename, 'r') as f:
            new_automaton = load_automaton_from_file(
                filename, automaton_type='mealy')
            if counter == 0:
                alphabet = new_automaton.get_input_alphabet()

            # check if implementation is specifications or not
            similar = False
            for (c, x, n) in specifications:
                if bisimilar(x, new_automaton):
                    similar = True
                    classification[c].add(counter)
                    break
                else:
                    sepseqs.add(bisimilar(x, new_automaton,True))
                    sepseq = bisimilar(x, new_automaton,True)
                    print(f"filename {filename} - {n} : {sepseq} - {new_automaton.compute_output_seq(new_automaton.initial_state,sepseq)} - {x.compute_output_seq(x.initial_state,sepseq)}")
            if not similar:
                print(f"-- filename {filename} --")
                # print(new_automaton)
                classification[counter] = {counter}
                specifications.append((counter, new_automaton, filename))

            implementations.append((counter, new_automaton))
            counter += 1
    for (repr_id, impl_class) in classification.items():
        print(f"impl class {repr_id} {impl_class}")
    for s in sepseqs:
        print(s)
    return implementations, specifications, classification, alphabet

def get_opcua_models():
    # Reading in the models and figuring out which are specifications
    implementations = []
    specifications = []
    classification = dict()
    counter = 0
    sepseqs = set()
    folder_path = './opcua/'
    for filename in glob.iglob(folder_path + '/*.dot', recursive=True):
        with open(filename, 'r') as f:
            new_automaton = load_automaton_from_file(
                filename, automaton_type='mealy')
            print(f"c {counter} n {filename}")
            print(f"ch {new_automaton.compute_characterization_set()}")
            if counter == 0:
                alphabet = new_automaton.get_input_alphabet()

            # check if implementation is specifications or not
            similar = False
            for (c, x, n) in specifications:
                if bisimilar(x, new_automaton):
                    similar = True
                    classification[c].add(counter)
                    break
                else:
                    sepseqs.add(bisimilar(x, new_automaton,True))
                    sepseq = bisimilar(x, new_automaton,True)
                    print(f"filename {filename} - {n} : {sepseq} - {new_automaton.compute_output_seq(new_automaton.initial_state,sepseq)} - {x.compute_output_seq(x.initial_state,sepseq)}")
            if not similar:
                print(f"-- filename {filename} --")
                classification[counter] = {counter}
                specifications.append((counter, new_automaton, filename))

            implementations.append((counter, new_automaton))
            counter += 1
    for (repr_id, impl_class) in classification.items():
            print(f"impl class {repr_id} {impl_class}")
    for s in sepseqs:
        print(s)
    return implementations, specifications, classification, alphabet

def get_MQTT_models(copies = 4):
    # Reading in the models and figuring out which are specifications
    implementations = []
    specifications = []
    classification = dict()
    counter = 0
    sepseqs = set()
    folder_path = 'mqtt/out/'
    for filename in glob.iglob(folder_path + '/*1-L#.dot', recursive=True):
        with open(filename, 'r') as f:
            new_automaton = load_automaton_from_file(
                filename, automaton_type='mealy')
            
            for (c, x, n) in specifications:
                sepseqs.add(bisimilar(x, new_automaton,True))
                sepseq = bisimilar(x, new_automaton,True)
                print(f"filename {filename}  : {sepseq} - {new_automaton.compute_output_seq(new_automaton.initial_state,sepseq)} - {x.compute_output_seq(x.initial_state,sepseq)}")
            specifications.append((counter, new_automaton, filename))
            implementations.append((counter, new_automaton))
            spec_count = counter
            classification[counter] = {counter}
            if counter == 0:
                alphabet = new_automaton.get_input_alphabet()

            # This 4 indicates that we make 4 copies of each .dot file in the directory
            # We add them to the 'implementations' set but not the 'specifications' set
            for _ in range(copies):
                counter += 1
                classification[spec_count].add(counter)
                implementations.append((counter, new_automaton))
                
            counter += 1
    for (repr_id, impl_class) in classification.items():
        print(f"impl class {repr_id} {impl_class}")
    for s in sepseqs:
        print(s)
    return implementations, specifications, classification, alphabet

def get_SSH_models(copies = 4):
    # Reading in the models and figuring out which are specifications
    implementations = []
    specifications = []
    sepseqs = set()
    classification = dict()
    counter = 0
    folder_path = './SSH/'
    for filename in glob.iglob(folder_path + '/*.dot', recursive=True):
        with open(filename, 'r') as f:
            new_automaton = load_automaton_from_file(
                filename, automaton_type='mealy')
            for (c, x, n) in specifications:
                sepseqs.add(bisimilar(x, new_automaton,True))
                sepseq = bisimilar(x, new_automaton,True)
                print(f"filename {filename} {n} : {sepseq} - {new_automaton.compute_output_seq(new_automaton.initial_state,sepseq)} - {x.compute_output_seq(x.initial_state,sepseq)}")
            specifications.append((counter, new_automaton, filename))
            implementations.append((counter, new_automaton))
            spec_count = counter
            classification[counter] = {counter}
            if counter == 0:
                alphabet = new_automaton.get_input_alphabet()
            
            # This 4 indicates that we make 4 copies of each .dot file in the directory
            # We add them to the 'implementations' set but not the 'specifications' set
            for _ in range(copies):
                counter += 1
                classification[spec_count].add(counter)
                implementations.append((counter, new_automaton))
            counter += 1
    for (repr_id, impl_class) in classification.items():
        print(f"impl class {repr_id} {impl_class}")
    for s in sepseqs:
            print(s)
    return implementations, specifications, classification, alphabet
                
def error_experiment():
    with open('./L#_error_results.csv','a') as f:
        f.write(f"model,algorithm,eq_oracle,cop,tests,states,equivalent,learning_queries,learning_steps,eq_queries,eq_steps\n")
    implementations, specifications, classification, alphabet = get_SSH_models()
    error_outputs = [" ConnectionClosed"]
    tests = 1000000
    references = []
    for s in range(1):
        random.seed(s+3)
        # for (c,m,name) in specifications:
        #         sul = CacheSUL(MealySUL(m))
        #         eq_oracle = RandomWpMethodEqOracle(alphabet, sul, m, [], num_tests=tests)

        #         learned_mealy, info = run_Lsharp(alphabet, sul, eq_oracle, extension_rule="SepSeq", separation_rule="SepSeq", return_data=True, max_learning_rounds=50, print_level=2)
                
        #         with open('./TLS/L#_error_results.csv','a') as f:
        #             f.write(f"{name},L#,RandomWp,{len(classification[c])},{tests},{info['automaton_size']},{len(m.states)==info['automaton_size']},{info['queries_learning']},{info['steps_learning']},{info['queries_eq_oracle']},{info['steps_eq_oracle']}\n")
                    
        # for (c,m,name) in specifications:
        #         sul = CacheSUL(MealySUL(m))
        #         eq_oracle = RandomWpMethodEqOracle(alphabet, sul, m, error_outputs, only_bisim_error=True, num_tests=tests)

        #         learned_mealy, info = run_Lsharp(alphabet, sul, eq_oracle, extension_rule="SepSeq", separation_rule="SepSeq", return_data=True, max_learning_rounds=50, print_level=2)
                
        #         with open('./TLS/L#_error_results.csv','a') as f:
        #             f.write(f"{name}_error,L#,RandomWp,{len(classification[c])},{tests},{info['automaton_size']},{len(m.states)==info['automaton_size']},{info['queries_learning']},{info['steps_learning']},{info['queries_eq_oracle']},{info['steps_eq_oracle']}\n")
                
        
        for (c,m,name) in specifications:
            sul = ErrorAwareSUL(m,[])
            ref = load_automaton_from_file(
                            'ssh_reference.dot', automaton_type='mealy')
            print(ref)
            eq_oracle = ErrorAwareWpMethodEqOracle(alphabet, sul, ref, 2, None, None, True)
            # eq_oracle = ErrorAwareRandomWpMethodEqOracle(alphabet, sul, ref, None, 100, 12)

            learned_mealy, info = run_Error_Aware_Lsharp(alphabet, sul, eq_oracle, reference=ref, reference_type="Sound", automaton_type='mealy',
                                    extension_rule="SepSeq", separation_rule="SepSeq", return_data=True, max_learning_rounds=50, print_level=2)
            print(name)
            print(learned_mealy)
            print(f"len learned {len(learned_mealy.states)} orig {len(m.states)}")
            print(m)
            references.append(learned_mealy)
            
            with open('./L#_error_results.csv','a') as f:
                f.write(f"{name}_error,EL#,ErrorRandomWp,{len(classification[c])},{tests},{info['automaton_size']},{len(m.states)==info['automaton_size']},{info['queries_learning']},{info['steps_learning']},{info['queries_eq_oracle']},{info['steps_eq_oracle']}\n")
    
    # check if implementation is specifications or not
    specifications = []
    classification = dict()
    sepseqs = set()
    counter = 0
    for i, r in enumerate(references):
        similar = False
        for (c, x, n) in specifications:
            if bisimilar(x, r):
                similar = True
                classification[c].add(counter)
                break
            else:
                sepseqs.add(bisimilar(x, r,True))
                sepseq = bisimilar(x, r,True)
                print(f"counter {c} - {n} : {sepseq} - {r.compute_output_seq(r.initial_state,sepseq)} - {x.compute_output_seq(x.initial_state,sepseq)}")
        if not similar:
            print(f"-- filename {c} --")
            # print(new_automaton)
            classification[counter] = {counter}
            specifications.append((counter, r, c))

        implementations.append((counter, r))
        counter += 1
    for (repr_id, impl_class) in classification.items():
        print(f"impl class {repr_id} {impl_class}")
    for s in sepseqs:
        print(s)


    
# error_experiment()
# error_evaluation()
get_TLS_models()
# get_opcua_models()
# get_MQTT_models()
# get_SSH_models()
