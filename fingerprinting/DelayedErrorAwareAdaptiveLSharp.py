import time
from aalpy.base import Oracle, SUL
from aalpy.automata.MealyMachine import MealyMachine, MealyState
from aalpy.utils.HelperFunctions import print_learning_info
from ErrorAwareCacheSUL import ErrorAwareCacheSUL
from DelayedErrorAwareAdaptiveObservationTree import DelayedErrorAwareAdaptiveObservationTree


def run_Delayed_Error_Aware_Adaptive_Lsharp(alphabet: list, sul: SUL, references: list, eq_oracle: Oracle, error_outputs, 
                           extension_rule='SepSeq', separation_rule="ADS", 
                           rebuilding=True, state_matching="Approximate",
                           samples=None,
                           max_learning_rounds=None, return_data=False, print_level=2, budget=None):
    """
    Based on ''Error-awareness Accelerates Active Automata Learning'' and ''State Matching and Multiple References in Adaptive Active Automata Learning'' by Kruger et al.

     The algorithm learns a Mealy machine using a set of references. These references are used by two procedures 
    1) Rebuilding which kickstarts the learning process using the references and 
    2) State Matching which matches the basis states and references states to find new basis states faster.

    Args:

        TODO

    """
    assert extension_rule in {None, "SepSeq", "ADS"}
    assert separation_rule in {"SepSeq", "ADS"}
    assert state_matching in {None, "Total", "Approximate"}
    
    
    # if cache_and_non_det_check or samples is not None:
        # Wrap the sul in the CacheSUL, so that all steps/queries are cached
    # sul = ErrorAwareCacheSUL(sul)
    eq_oracle.sul = sul
    
    ob_tree = DelayedErrorAwareAdaptiveObservationTree(
        alphabet, sul, references, error_outputs, extension_rule, separation_rule, rebuilding, state_matching, print_level)

    if samples:
        for (input_seq, output_seq) in samples:
            sul.cache.add_to_cache(input_seq, output_seq)
            ob_tree.insert_observation(input_seq, output_seq)

    start_time = time.time()

    eq_query_time = 0
    learning_rounds = 0
    hypothesis = None

    while True:
        learning_rounds += 1
        if max_learning_rounds and learning_rounds == max_learning_rounds:
            break

        # Building the hypothesis
        hypothesis_new = ob_tree.build_hypothesis()
        if (budget is None) or (budget and sul.num_steps + sul.num_queries < budget):
            hypothesis = hypothesis_new
        elif (budget != None) and (sul.num_steps + sul.num_queries) >= budget:
            sul.num_steps -= ((sul.num_steps + sul.num_queries) - budget)
            if hypothesis is None:
                st = MealyState('s0')
                for i in alphabet:
                    st.transitions[i] = st
                    st.output_fun[i] = sul.query([i])
                hypothesis = MealyMachine(st, [st]) 
            sul.num_steps -= ((sul.num_steps + sul.num_queries) - budget)
            print('not enough budget, taking previous hyp')
            break

        if print_level > 1:
            print(f'Hypothesis {learning_rounds}: {hypothesis.size} states.')
        if print_level == 3:
            print(hypothesis)

        # Pose Equivalence Query
        eq_query_start = time.time()
        cex = eq_oracle.find_cex(hypothesis)
        eq_query_time += time.time() - eq_query_start

        if print_level > 2:
            print(f'Counterexample: {cex}')

        if cex is None:
            break

        # Process the counterexample and start a new learning round
        cex_outputs = sul.query(cex)
        ob_tree.process_counter_example(hypothesis, cex, cex_outputs)

    total_time = round(time.time() - start_time, 2)
    eq_query_time = round(eq_query_time, 2)
    learning_time = round(total_time - eq_query_time, 2)

    info = {
        'learning_rounds': learning_rounds,
        'automaton_size': hypothesis.size,
        'queries_learning': sul.num_queries,
        'steps_learning': sul.num_steps,
        'queries_eq_oracle': eq_oracle.num_queries,
        'steps_eq_oracle': eq_oracle.num_steps,
        'learning_time': learning_time,
        'eq_oracle_time': eq_query_time,
        'total_time': total_time,
        'cache_saved': sul.num_cached_queries,
    }
    if rebuilding:
        info['rebuild_states'] = ob_tree.rebuild_states
    if state_matching != "None":
        info['matching_type'] = state_matching
        info['matching_states'] = ob_tree.matching_states

    if print_level > 0:
        print_learning_info(info)

    if return_data:
        return hypothesis, info

    return hypothesis

