from queue import Queue
import random
from aalpy.base import Oracle, SUL
from itertools import chain
import itertools as it
# from ErrorAwareBisimulations import error_bounded_bisimilarity, bounded_bisimilarity
# from WpMethod import state_characterization_set
import random

from FingerprintingOracles import first_phase_it, second_phase_it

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

def error_aware_filter(hypothesis, seq):
    """ 
    Truncates a test sequence based on errors in the hypothesis
    """
    seq_filtered = []
    hypothesis.reset_to_initial()
    for _, letter in enumerate(seq):
        out_hyp = hypothesis.step(letter)
        if out_hyp == 'error':
            return tuple(seq_filtered)
        seq_filtered.append(letter)
    return seq

def error_aware_bisimilarity(a1, a2, return_cex=True):
    """
    Checks whether the provided automata are bisimilar.
    If return_cex the function returns a counter example or None, otherwise a Boolean is returned.
    Returns:
        object:
    """

    to_check = Queue()
    to_check.put((a1.initial_state, a2.initial_state))
    requirements = dict()
    requirements[(a1.initial_state, a2.initial_state)] = []

    while not to_check.empty():
        s1, s2 = to_check.get()

        # check whether the same inputs are enabled + output equivalence for Mealy
        t1, t2 = s1.transitions, s2.transitions
        for t in it.chain(t1.keys(), filter(lambda x : x not in t1.keys(), t2.keys())):
            if s1.output_fun[t] != s2.output_fun[t] and s1.output_fun[t] != 'error':
                return requirements[(s1, s2)] + [t] if return_cex else False

        for t in it.chain(t1.keys(), filter(lambda x : x not in t1.keys(), t2.keys())):
            c1, c2 = t1[t], t2[t]
            if (c1, c2) not in requirements and c1 != 'error':
                requirements[(c1, c2)] = requirements[(s1, s2)] + [t]
                to_check.put((c1, c2))

    return None if return_cex else True

class DelayedErrorAwareWpMethodEqOracleK(Oracle):
    """
    Implements the Wp-method equivalence oracle.
    """

    def __init__(self, alphabet: list, sul: SUL, k=2):
        super().__init__(alphabet, sul)
        self.k = k
        self.cache = []

    def find_cex(self, hypothesis, cache=False):
        if not hypothesis.characterization_set:
            hypothesis.characterization_set = hypothesis.compute_characterization_set()

        transition_cover = set(
            state.prefix + (letter,)
            for state in hypothesis.states
            for letter in self.alphabet
        )

        state_cover = set(state.prefix for state in hypothesis.states)
        difference = transition_cover.difference(state_cover)
        depth = self.k + 1
        # first phase State Cover * Middle * Characterization Set
        first_phase = first_phase_it(self.alphabet, state_cover, depth, hypothesis.characterization_set)

        # second phase (Transition Cover - State Cover) * Middle * Characterization Set
        # of the state that the prefix leads to
        second_phase = second_phase_it(hypothesis, self.alphabet, difference, depth)
        test_suite = chain(first_phase, second_phase)

        for seq in test_suite:
            if len(seq) > 0:
                nseq = error_aware_filter(hypothesis, seq)
                sul_out = self.sul.query(nseq)
                hyp_out = hypothesis.execute_sequence(hypothesis.initial_state,nseq)
                if cache:
                    self.cache.append((nseq, sul_out))
                if tuple(sul_out) != tuple(hyp_out):
                    return nseq

        return None
    
class DelayedErrorAwarePerfectKnowledgeEqOracle(Oracle):
    """
    Oracle that can be used when developing and testing deterministic learning algorithms,
    so that the focus is put off equivalence query.
    """
    def __init__(self, alphabet: list, sul: SUL, model_under_learning):
        super().__init__(alphabet, sul, )
        self.model_under_learning = model_under_learning

    def find_cex(self, hypothesis):
        return error_aware_bisimilarity(hypothesis, self.model_under_learning, return_cex=True)

class DelayedErrorAwareRandomWpMethodEqOracle(Oracle):
    """
    Implements the Random Wp-Method as described in "Complementing Model
    Learning with Mutation-Based Fuzzing" by Rick Smetsers, Joshua Moerman,
    Mark Janssen, Sicco Verwer.
        1) sample uniformly from the states for a prefix
        2) sample geometrically a random word
        3) sample a word from the set of suffixes / state identifiers
    Truncates test sequences based on errors or the provided reference as 
    explained in 'Error-awareness Accelarates Active Automata Learning'
    """

    def __init__(
            self, alphabet: list, sul: SUL, error_outputs, walks_per_state=12, walk_len=12):
        super().__init__(alphabet, sul)
        self.walks_per_state = walks_per_state
        self.random_walk_len = walk_len
        self.freq_dict = dict()
        self.cache = []
        self.error_outputs = error_outputs

    def find_cex(self, hypothesis, cache = False):
        # fix for non-minimal intermediate hypothesis that can occur in KV

        if not hypothesis.characterization_set:
            hypothesis.characterization_set = hypothesis.compute_characterization_set()
            # fix for non-minimal intermediate hypothesis that can occur in KV
            if not hypothesis.characterization_set:
                hypothesis.characterization_set = [(a,) for a in hypothesis.get_input_alphabet()]

        states_to_cover = []
        for state in hypothesis.states:
            if state.prefix is None:
                state.prefix = hypothesis.get_shortest_path(hypothesis.initial_state, state)
            if state.prefix not in self.freq_dict.keys():
                self.freq_dict[state.prefix] = 0
            states_to_cover.extend([state] * (self.walks_per_state - self.freq_dict[state.prefix]))

        random.shuffle(states_to_cover)

        for state in states_to_cover:
            self.freq_dict[state.prefix] = self.freq_dict[state.prefix] + 1

            prefix = state.prefix
            for _ in range(random.randint(1, self.random_walk_len)):
                alp = [i for i in self.alphabet if not self.sul.cache.in_cache(prefix + (i,)) or (
                    self.sul.cache.in_cache(prefix + (i,)) and self.sul.cache.in_cache(prefix + (i,))[-1] not in self.error_outputs)]
                if len(alp) == 0:
                    break
                letter = random.choice(alp)
                prefix += (letter,)
            seq = prefix + random.choice(hypothesis.characterization_set)
            seq = error_aware_filter(hypothesis,seq)
            sul_out = self.sul.query(seq)
            hyp_out = hypothesis.execute_sequence(hypothesis.initial_state,seq)
            if cache:
                self.cache.append((seq, sul_out))
            if tuple(sul_out) != tuple(hyp_out):
                return seq
        
        

        return None

        
class DelayedErrorAwareBudgetRandomWpMethodEqOracle(Oracle):
    """
    Randomized version of the Wp-Method equivalence oracle.
    Random walks stem from fixed prefix (path to the state). At the end of the random
    walk an element from the characterization set is added to the test case.
    """

    def __init__(self, alphabet: list, sul: SUL, target, budget, error_outputs, min_length=3, expected_length=8):
        """
        Args:

            alphabet: input alphabet

            sul: system under learning

            walks_per_state: number of random walks that should start from each state

            walk_len: length of random walk
        """

        super().__init__(alphabet, sul)
        self.expected_length = expected_length
        self.min_length = min_length
        self.target = target
        print(f"In BudgetErrorAwareRandomWpMethodEqOracle")
        print(target)
        self.budget = budget
        self.error_outputs = error_outputs
        self.cache = []

    def find_cex(self, hypothesis, cache = False):
        print(f"targ {len(self.target.states)} hyp {len(hypothesis.states)}")
        print(hypothesis)
        if hypothesis == self.target:
            self.sul.num_steps += (self.budget - (self.sul.num_queries + self.sul.num_steps))
            print(f' Hyp correct, avoid doing tests {self.sul.num_steps}')
            return None
        
        if error_aware_bisimilarity(hypothesis, self.target, return_cex=True) is None:
            self.sul.num_steps += (self.budget - (self.sul.num_queries + self.sul.num_steps))
            print(f' Hyp error correct, avoid doing tests {self.sul.num_steps}')
            return None

        if not hypothesis.characterization_set:
            hypothesis.characterization_set = hypothesis.compute_characterization_set()
            # fix for non-minimal intermediate hypothesis that can occur in KV
            if not hypothesis.characterization_set:
                hypothesis.characterization_set = [(a,) for a in hypothesis.get_input_alphabet()]

        states_to_cover = []
        for state in hypothesis.states:
            if state.prefix is None:
                state.prefix = hypothesis.get_shortest_path(hypothesis.initial_state, state)

        print(f'{self.sul.num_queries + self.sul.num_steps} < {self.budget}')
        while self.sul.num_queries + self.sul.num_steps < self.budget: 
            state = random.choice(hypothesis.states)
            input = state.prefix

            limit = self.min_length
            while limit > 0 or random.random() > 1 / (self.expected_length + 1):
                alp = [i for i in self.alphabet if not self.sul.cache.in_cache(input + (i,)) or (
                    self.sul.cache.in_cache(input + (i,)) and self.sul.cache.in_cache(input + (i,))[-1] not in self.error_outputs)]
                if len(alp) == 0:
                    break
                letter = random.choice(alp)
                input += (letter,)
                limit -= 1
            # global suffix
            input += random.choice(hypothesis.characterization_set)
            input = error_aware_filter(hypothesis,input)
            sul_out = self.sul.query(input)
            hyp_out = hypothesis.execute_sequence(hypothesis.initial_state,input)
            if cache:
                self.cache.append((input, sul_out))
            if tuple(sul_out) != tuple(hyp_out):
                print(f'cex found {self.sul.num_queries + self.sul.num_steps} < {self.budget}')
                return input

        return None
    
class DelayedErrorAwareRandomWordEqOracle(Oracle):
    """
    Equivalence oracle where queries are of random length in a predefined range.
    """

    def __init__(self, alphabet: list, sul: SUL, num_walks=500, min_walk_len=10, max_walk_len=30,
                 reset_after_cex=True, error_outputs=[]):
        """
        Args:
            alphabet: input alphabet

            sul: system under learning

            num_walks: number of walks to perform during search for cex

            min_walk_len: minimum length of each walk

            max_walk_len: maximum length of each walk

            reset_after_cex: if True, num_walks will be preformed after every counter example, else the total number
                or walks will equal to num_walks
        """

        super().__init__(alphabet, sul)
        self.num_walks = num_walks
        self.min_walk_len = min_walk_len
        self.max_walk_len = max_walk_len
        self.reset_after_cex = reset_after_cex
        self.error_outputs = error_outputs
        self.num_walks_done = 0
        self.automata_type = None

        self.walk_lengths = [random.randint(min_walk_len, max_walk_len) for _ in range(num_walks)]
        self.cache = []

    def find_cex(self, hypothesis, cache=False):
        while self.num_walks_done < self.num_walks:
            self.reset_hyp_and_sul(hypothesis)
            self.num_walks_done += 1

            num_steps = self.walk_lengths.pop(0)

            prefix = ()     
            for _ in range(num_steps):
                alp = [i for i in self.alphabet if not self.sul.cache.in_cache(prefix + (i,)) or (
                    self.sul.cache.in_cache(prefix + (i,)) and self.sul.cache.in_cache(prefix + (i,))[-1] not in self.error_outputs)]
                if len(alp) == 0:
                    break
                letter = random.choice(alp)                          
                prefix += (letter,)
            prefix = error_aware_filter(hypothesis,prefix)
            sul_out = self.sul.query(prefix)
            hyp_out = hypothesis.execute_sequence(hypothesis.initial_state,prefix)
            if cache:
                self.cache.append((prefix, sul_out))
            if tuple(sul_out) != tuple(hyp_out):
                return prefix

        return None

    def reset_counter(self):
        if self.reset_after_cex:
            self.num_walks_done = 0
