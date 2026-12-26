from queue import Queue
import random
from aalpy.base import Oracle, SUL
from itertools import chain
import itertools as it
import random

from FingerprintingOracles import first_phase_it, second_phase_it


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
    Checks whether the provided automata are bisimilar up-to the first observed error output.
    If return_cex the function returns a counter example or None, otherwise a Boolean is returned.
    """
    to_check = Queue()
    to_check.put((a1.initial_state, a2.initial_state))
    requirements = dict()
    requirements[(a1.initial_state, a2.initial_state)] = []

    while not to_check.empty():
        s1, s2 = to_check.get()

        # check whether the same inputs are enabled + output equivalence for Mealy
        t1, t2 = s1.transitions, s2.transitions
        for t in it.chain(t1.keys(), filter(lambda x: x not in t1.keys(), t2.keys())):
            if s1.output_fun[t] != s2.output_fun[t] and s1.output_fun[t] != 'error':
                return requirements[(s1, s2)] + [t] if return_cex else False

        for t in it.chain(t1.keys(), filter(lambda x: x not in t1.keys(), t2.keys())):
            c1, c2 = t1[t], t2[t]
            if (c1, c2) not in requirements and c1 != 'error':
                requirements[(c1, c2)] = requirements[(s1, s2)] + [t]
                to_check.put((c1, c2))

    return None if return_cex else True


class DelayedErrorAwareWpMethodEqOracleK(Oracle):
    """
    Implements the Wp-method equivalence oracle using delayed error-awareness. i.e., tests are truncated after they produce an error output according to the hypothesis.
    Tests are not made maximal and are not shuffled.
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
        first_phase = first_phase_it(
            self.alphabet, state_cover, depth, hypothesis.characterization_set)

        # second phase (Transition Cover - State Cover) * Middle * Characterization Set
        # of the state that the prefix leads to
        second_phase = second_phase_it(
            hypothesis, self.alphabet, difference, depth)
        test_suite = chain(first_phase, second_phase)

        for seq in test_suite:
            if len(seq) > 0:
                nseq = error_aware_filter(hypothesis, seq)
                sul_out = self.sul.query(nseq)
                hyp_out = hypothesis.execute_sequence(
                    hypothesis.initial_state, nseq)
                if cache:
                    self.cache.append((nseq, sul_out))
                if tuple(sul_out) != tuple(hyp_out):
                    return nseq

        return None


class DelayedErrorAwarePerfectKnowledgeEqOracle(Oracle):
    """
    Delayed error-aware variant of the perfect knowledge oracle.
    """

    def __init__(self, alphabet: list, sul: SUL, model_under_learning):
        super().__init__(alphabet, sul, )
        self.model_under_learning = model_under_learning

    def find_cex(self, hypothesis):
        return error_aware_bisimilarity(hypothesis, self.model_under_learning, return_cex=True)


class DelayedErrorAwareRandomWpMethodEqOracle(Oracle):
    """
    Implements the Random Wp-Method inspired by "Complementing Model
    Learning with Mutation-Based Fuzzing" by Rick Smetsers, Joshua Moerman,
    Mark Janssen, Sicco Verwer.
        1) sample uniformly from the states for a prefix
        2) sample a word of random length that that does not lead to an error according to the cache
        3) sample a word from the set of suffixes / state identifiers.
    Truncates test sequences based on errors according to the hypothesis as explained in 'Error-awareness Accelarates Active Automata Learning'.
    """

    def __init__(
            self, alphabet: list, sul: SUL, error_outputs, walks_per_state=12, walk_len=12):
        super().__init__(alphabet, sul)
        self.walks_per_state = walks_per_state
        self.random_walk_len = walk_len
        self.freq_dict = dict()
        self.cache = []
        self.error_outputs = error_outputs

    def find_cex(self, hypothesis, cache=False):
        # fix for non-minimal intermediate hypothesis that can occur in KV
        if not hypothesis.characterization_set:
            hypothesis.characterization_set = hypothesis.compute_characterization_set()
            # fix for non-minimal intermediate hypothesis that can occur in KV
            if not hypothesis.characterization_set:
                hypothesis.characterization_set = [
                    (a,) for a in hypothesis.get_input_alphabet()]

        states_to_cover = []
        for state in hypothesis.states:
            if state.prefix is None:
                state.prefix = hypothesis.get_shortest_path(
                    hypothesis.initial_state, state)
            if state.prefix not in self.freq_dict.keys():
                self.freq_dict[state.prefix] = 0
            states_to_cover.extend(
                [state] * (self.walks_per_state - self.freq_dict[state.prefix]))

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
            seq = error_aware_filter(hypothesis, seq)
            sul_out = self.sul.query(seq)
            hyp_out = hypothesis.execute_sequence(
                hypothesis.initial_state, seq)
            if cache:
                self.cache.append((seq, sul_out))
            if tuple(sul_out) != tuple(hyp_out):
                return seq

        return None


class DelayedErrorAwareRandomWordEqOracle(Oracle):
    """
    Implements the RandomWord oracle which does a fixed number of walks of uniform length in a predefined range.
    The next symbols is selected from the symbls that do not lead to an error according to the cache.
    Tests are truncated based on errors according to the hypothesis as explained in 'Error-awareness Accelarates Active Automata Learning'.
    """

    def __init__(self, alphabet: list, sul: SUL, num_walks=500, min_walk_len=10, max_walk_len=30,
                 reset_after_cex=True, error_outputs=[]):
        super().__init__(alphabet, sul)
        self.num_walks = num_walks
        self.min_walk_len = min_walk_len
        self.max_walk_len = max_walk_len
        self.reset_after_cex = reset_after_cex
        self.error_outputs = error_outputs
        self.num_walks_done = 0
        self.automata_type = None

        self.walk_lengths = [random.randint(
            min_walk_len, max_walk_len) for _ in range(num_walks)]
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
            prefix = error_aware_filter(hypothesis, prefix)
            sul_out = self.sul.query(prefix)
            hyp_out = hypothesis.execute_sequence(
                hypothesis.initial_state, prefix)
            if cache:
                self.cache.append((prefix, sul_out))
            if tuple(sul_out) != tuple(hyp_out):
                return prefix

        return None
