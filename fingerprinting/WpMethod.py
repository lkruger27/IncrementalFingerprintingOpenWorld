import random
from aalpy.base import Oracle, SUL
from itertools import chain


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
        seq = hypothesis.find_distinguishing_seq(
            state, hypothesis.states[i], alphabet)
        if seq:
            result.append(tuple(seq))
    return result


class WpMethodEqOracle(Oracle):
    """
    Implements the Wp-method equivalence oracle.
    """

    def __init__(self, alphabet: list, sul: SUL, max_number_of_states=4, total_states=None, budget=None):
        super().__init__(alphabet, sul)
        self.m = max_number_of_states
        self.total_states = total_states
        self.cache = set()
        self.budget = budget

    def first_phase_it(self, hyp, alphabet, state_cover, depth, char_set):
        """
        Return an iterator that generates all possible sequences for the first phase of the Wp-method.
        Args:
            alphabet: input alphabet
            state_cover: list of states to cover
            depth: maximum length of middle part
            char_set: characterization set
        """
        char_set = char_set or [()]
        for s in state_cover:
            yield from self.recursive_first_phase(hyp, s, depth, char_set, [])

    def recursive_first_phase(self, hyp, prefix, depth, char_set, sequences):
        if depth > 0:
            for inp in self.alphabet:
                new_pref = prefix + tuple([inp],)
                yield from self.recursive_first_phase(hyp, new_pref, depth - 1, char_set, sequences)

        for c in char_set:
            yield prefix + c

    def second_phase_it(self, hyp, alphabet, difference, depth):
        """
        Return an iterator that generates all possible sequences for the second phase of the Wp-method.
        Args:
            hyp: hypothesis automaton
            alphabet: input alphabet
            difference: set of sequences that are in the transition cover but not in the state cover
            depth: maximum length of middle part
        """
        char_map = {}
        for state in hyp.states:
            char_map[state] = state_characterization_set(hyp, alphabet, state)
        for t in difference:
            yield from self.recursive_second_phase(hyp, t, depth, char_map, [])

    def recursive_second_phase(self, hyp, prefix, depth, char_map, sequences):
        if depth > 0:
            for inp in self.alphabet:
                new_pref = prefix + tuple([inp],)
                yield from self.recursive_second_phase(hyp, new_pref, depth - 1, char_map, sequences)

        _ = hyp.execute_sequence(hyp.initial_state, prefix)
        state = hyp.current_state
        for c in char_map[state]:
            new_pref = prefix + c
            yield new_pref

    def find_cex(self, hypothesis):
        if self.total_states and len(hypothesis.states) == self.total_states:
            print("Complete")
            return None

        if len(hypothesis.states) == 1:
            hypothesis.characterization_set = [
                (a,) for a in hypothesis.get_input_alphabet()]

        if not hypothesis.characterization_set:
            hypothesis.characterization_set = hypothesis.compute_characterization_set()

        transition_cover = [state.prefix + (letter,)
                            for state in hypothesis.states
                            for letter in self.alphabet
                            ]
        random.shuffle(transition_cover)

        state_cover = [state.prefix for state in hypothesis.states]
        random.shuffle(state_cover)

        difference = set(transition_cover).difference(set(state_cover))

        depth = self.m
        # first phase State Cover * Middle * Characterization Set
        first_phase = self.first_phase_it(
            hypothesis, self.alphabet, state_cover, depth, hypothesis.characterization_set)

        # second phase (Transition Cover - State Cover) * Middle * Characterization Set
        # of the state that the prefix leads to
        second_phase = self.second_phase_it(
            hypothesis, self.alphabet, difference, depth)
        test_suite = chain(first_phase, second_phase)

        for seq in test_suite:
            hypothesis.reset_to_initial()
            out_hyp = hypothesis.compute_output_seq(
                hypothesis.initial_state, seq)
            out_sul = self.sul.query(seq)
            if tuple(out_hyp) != tuple(out_sul):
                return seq
            if self.budget is not None and self.sul.num_queries + self.sul.num_steps + self.num_queries + self.num_steps > self.budget:
                return None
        return None


class RandomWpMethodEqOracle(Oracle):
    """
    Implements the Random Wp-Method as described in "Complementing Model
    Learning with Mutation-Based Fuzzing" by Rick Smetsers, Joshua Moerman,
    Mark Janssen, Sicco Verwer.
        1) sample uniformly from the states for a prefix
        2) sample geometrically a random word
        3) sample a word from the set of suffixes / state identifiers
    """

    def __init__(
            self, alphabet: list, sul: SUL, target, min_length=1, expected_length=5, budget=None):
        super().__init__(alphabet, sul)
        self.min_length = min_length
        self.expected_length = expected_length
        self.target = target
        self.budget = budget

    def find_cex(self, hypothesis):
        # fix for non-minimal intermediate hypothesis that can occur in KV
        if hypothesis == self.target:
            print("Complete")
            return None

        hypothesis.characterization_set = hypothesis.compute_characterization_set()
        if not hypothesis.characterization_set:
            hypothesis.characterization_set = [
                (a,) for a in hypothesis.get_input_alphabet()]

        state_mapping = {s: state_characterization_set(
            hypothesis, self.alphabet, s) for s in hypothesis.states}

        while self.budget is None or (self.budget is not None and self.sul.num_queries + self.sul.num_steps + self.num_queries + self.num_steps < self.budget):
            state = random.choice(hypothesis.states)
            input = state.prefix
            limit = self.min_length
            while limit > 0 or random.random() > 1 / (self.expected_length + 1):
                letter = random.choice(self.alphabet)
                input += (letter,)
                limit -= 1
            if random.random() > 0.5:
                # global suffix with characterization_set
                input += random.choice(hypothesis.characterization_set)
            else:
                # local suffix
                _ = hypothesis.execute_sequence(
                    hypothesis.initial_state, input)
                if state_mapping[hypothesis.current_state]:
                    input += random.choice(
                        state_mapping[hypothesis.current_state])
                else:
                    continue

            seq = input
            out_hyp = hypothesis.compute_output_seq(
                hypothesis.initial_state, seq)
            out_sul = self.sul.query(seq)
            if tuple(out_hyp) != tuple(out_sul):
                return seq

        return None
