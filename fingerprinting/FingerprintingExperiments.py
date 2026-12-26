from aalpy.utils import load_automaton_from_file
from aalpy.utils.ModelChecking import bisimilar

from FingerprintingIngredients import algorithm, error_shallow_fingerprint_if, shallow_fingerprint, shallow_fingerprint_if
from multiprocessing import Process, Pool
import random
import os
import glob
import argparse


def get_TLS_models():
    # Reading in the models and figuring out which are specifications
    implementations = []
    specifications = []
    classification = dict()
    counter = 0
    folder_path = './TLS/'
    for filename in sorted(glob.iglob(folder_path + '**/*.dot', recursive=True)):
        with open(filename, 'r') as f:
            new_automaton = load_automaton_from_file(
                filename, automaton_type='mealy')

            # check if implementation is specifications or not
            similar = False
            for (c, x) in specifications:
                if bisimilar(x, new_automaton):
                    similar = True
                    classification[c].add(counter)
                    break
            if not similar:
                classification[counter] = {counter}
                specifications.append((counter, new_automaton))

            implementations.append((counter, new_automaton))
            counter += 1
    for (repr_id, impl_class) in classification.items():
        print(f"impl class {repr_id} {impl_class}")
    return implementations, specifications, classification


def get_opcua_models():
    # Reading in the models and figuring out which are specifications
    implementations = []
    specifications = []
    classification = dict()
    counter = 0
    folder_path = './opcua/'
    for filename in sorted(glob.iglob(folder_path + '/*.dot', recursive=True)):
        with open(filename, 'r') as f:
            new_automaton = load_automaton_from_file(
                filename, automaton_type='mealy')
            new_automaton.minimize()
            new_automaton.states = [
                s for s in new_automaton.states
                if s.prefix is not None
            ]

            # check if implementation is specifications or not
            similar = False
            for (c, x) in specifications:
                if bisimilar(x, new_automaton):
                    similar = True
                    classification[c].add(counter)
                    break
            if not similar:
                classification[counter] = {counter}
                specifications.append((counter, new_automaton))
                print(
                    f"c {counter} len {len(new_automaton.states)} alp {len(new_automaton.get_input_alphabet())} fil {filename}")

            implementations.append((counter, new_automaton))
            counter += 1
    for (repr_id, impl_class) in classification.items():
        print(f"impl class {repr_id} {impl_class}")
    return implementations, specifications, classification


def get_SSH_models(copies=4):
    # Reading in the models and figuring out which are specifications
    implementations = []
    specifications = []
    classification = dict()
    counter = 0
    folder_path = './SSH/'
    for filename in sorted(glob.iglob(folder_path + '/*.dot', recursive=True)):
        with open(filename, 'r') as f:
            new_automaton = load_automaton_from_file(
                filename, automaton_type='mealy')
            specifications.append((counter, new_automaton))
            implementations.append((counter, new_automaton))
            spec_count = counter
            classification[counter] = {counter}

            # This 4 indicates that we make 4 copies of each .dot file in the directory
            # We add them to the 'implementations' set but not the 'specifications' set
            for _ in range(copies):
                counter += 1
                classification[spec_count].add(counter)
                implementations.append((counter, new_automaton))
            counter += 1
    for (repr_id, impl_class) in classification.items():
        print(f"impl class {repr_id} {impl_class}")
    return implementations, specifications, classification


def get_MQTT_models(copies=4):
    # Reading in the models and figuring out which are specifications
    implementations = []
    specifications = []
    classification = dict()
    counter = 0
    folder_path = 'mqtt/out/'
    for filename in sorted(glob.iglob(folder_path + '/*.dot', recursive=True)):
        with open(filename, 'r') as f:
            new_automaton = load_automaton_from_file(
                filename, automaton_type='mealy')
            specifications.append((counter, new_automaton))
            implementations.append((counter, new_automaton))
            spec_count = counter
            classification[counter] = {counter}

            # This 4 indicates that we make 4 copies of each .dot file in the directory
            # We add them to the 'implementations' set but not the 'specifications' set
            for _ in range(copies):
                counter += 1
                classification[spec_count].add(counter)
                implementations.append((counter, new_automaton))
            counter += 1
    for (repr_id, impl_class) in classification.items():
        print(f"impl class {repr_id} {impl_class}")
    return implementations, specifications, classification


def get_BLE_models(copies=4):
    # Reading in the models and figuring out which are specifications
    implementations = []
    specifications = []
    classification = dict()
    counter = 0
    folder_path = 'BLELearning/out/'
    for filename in sorted(glob.iglob(folder_path + '/*.dot', recursive=True)):
        with open(filename, 'r') as f:
            new_automaton = load_automaton_from_file(
                filename, automaton_type='mealy')
            specifications.append((counter, new_automaton))
            implementations.append((counter, new_automaton))
            spec_count = counter
            classification[counter] = {counter}
            print(
                f'file {filename} new automaton {len(new_automaton.states)} inp {len(new_automaton.get_input_alphabet())}')

            # This 4 indicates that we make 4 copies of each .dot file in the directory
            # We add them to the 'implementations' set but not the 'specifications' set
            for _ in range(copies):
                counter += 1
                classification[spec_count].add(counter)
                implementations.append((counter, new_automaton))
            counter += 1
    for (repr_id, impl_class) in classification.items():
        print(f"impl class {repr_id} {impl_class}")
    return implementations, specifications, classification


def get_BLEDiff_models(copies=4):
    # Reading in the models and figuring out which are specifications
    implementations = []
    specifications = []
    classification = dict()
    counter = 0
    folder_path = 'BLEDiff_Models/'
    for filename in sorted(glob.iglob(folder_path + '/*.dot', recursive=True)):
        with open(filename, 'r') as f:
            new_automaton = load_automaton_from_file(
                filename, automaton_type='mealy')
            new_automaton.make_input_complete()
            specifications.append((counter, new_automaton))
            implementations.append((counter, new_automaton))
            spec_count = counter
            classification[counter] = {counter}
            print(
                f'file {filename} new automaton {len(new_automaton.states)} inp {len(new_automaton.get_input_alphabet())}')

            # This 4 indicates that we make 4 copies of each .dot file in the directory
            # We add them to the 'implementations' set but not the 'specifications' set
            for _ in range(copies):
                counter += 1
                classification[spec_count].add(counter)
                implementations.append((counter, new_automaton))
            counter += 1
    for (repr_id, impl_class) in classification.items():
        print(f"impl class {repr_id} {impl_class}")
    if len(implementations) == 0:
        raise Exception("BLEDiff models are not publicly available")
    return implementations, specifications, classification

###########################################################################################################


def run_standard_config(implementations, error_outputs, runs, processes, result_file):
    """ 
    Runs the standard configuration of IF for RQ1
    """
    make_result_file(result_file)
    pool = Pool(processes=processes)
    results = []
    for x in range(runs):
        results.append(pool.apply_async(algorithm, args=(implementations, [
        ], 'IF-AL#', 'adg', 'RandomWp100', 'RandomWp100', None, error_outputs, True, x)))
    pool.close()
    pool.join()
    with open(result_file, 'a') as file:
        for p in results:
            file.write(p.get())


def run_naive_config(implementations, error_outputs, runs, processes, result_file):
    """ 
    Runs the naive configuration of IF for RQ3f
    """
    make_result_file(result_file)
    pool = Pool(processes=processes)
    results = []
    for x in range(runs):
        results.append(pool.apply_async(algorithm, args=(implementations, [
        ], 'IF-L#', 'sep_seq', 'RandomWp50', 'RandomWp50', None, error_outputs, False, x)))
    pool.close()
    pool.join()
    with open(result_file, 'a') as file:
        for p in results:
            file.write(p.get())


def run_baselines(implementations, error_outputs, runs, processes, result_file):
    """ 
    Runs the baselines RAL# and RL# for RQ2a
    """
    make_result_file(result_file)
    pool = Pool(processes=processes)
    results = []
    for x in range(runs):
        for method in ['L#', 'AL#']:
            results.append(pool.apply_async(algorithm, args=(implementations, [
            ], method, None, 'RandomWp100', 'RandomWp100', None, error_outputs, True, x)))
    pool.close()
    pool.join()
    with open(result_file, 'a') as file:
        for p in results:
            file.write(p.get())


def run_error(implementations, error_outputs, runs, processes, result_file):
    """ 
    Runs IF without error-awareness for RQ3a
    """
    make_result_file(result_file)
    pool = Pool(processes=processes)
    results = []
    for x in range(runs):
        results.append(pool.apply_async(algorithm, args=(implementations, [
        ], 'IF-AL#', 'adg', 'RandomWp100', 'RandomWp100', None, error_outputs, False, x)))
    pool.close()
    pool.join()
    with open(result_file, 'a') as file:
        for p in results:
            file.write(p.get())


def run_fingerprinting(implementations, error_outputs, runs, processes, result_file):
    """ 
    Runs IF with SepSeq instead of ADG for RQ3b
    """
    make_result_file(result_file)
    pool = Pool(processes=processes)
    results = []
    for x in range(runs):
        results.append(pool.apply_async(algorithm, args=(implementations, [], 'IF-AL#',
                       'sep_seq', 'RandomWp100', 'RandomWp100', None, error_outputs, True, x)))
    pool.close()
    pool.join()
    with open(result_file, 'a') as file:
        for p in results:
            file.write(p.get())


def run_learning(implementations, error_outputs, runs, processes, result_file):
    """ 
    Runs IF with L# instead of AL# for RQ3c
    """
    make_result_file(result_file)
    pool = Pool(processes=processes)
    results = []
    for x in range(runs):
        results.append(pool.apply_async(algorithm, args=(implementations, [
        ], 'IF-L#', 'adg', 'RandomWp100', 'RandomWp100', None, error_outputs, True, x)))
    pool.close()
    pool.join()
    with open(result_file, 'a') as file:
        for p in results:
            file.write(p.get())


def run_testing(implementations, error_outputs, runs, processes, result_file):
    """ 
    Runs IF with different fingerprinting CQ implementations for RQ3d
    """
    make_result_file(result_file)
    pool = Pool(processes=processes)
    results = []
    for x in range(runs):
        for oracle_type in ['RandomWord1000', 'RandomWp50', 'RandomWp100', 'RandomWp200', 'WpK']:
            results.append(pool.apply_async(algorithm, args=(implementations, [
            ], 'IF-AL#', 'adg', oracle_type, 'RandomWp100', None, error_outputs, True, x)))
    pool.close()
    pool.join()
    with open(result_file, 'a') as file:
        for p in results:
            file.write(p.get())


def run_learning_cq(implementations, error_outputs, runs, processes, result_file):
    """ 
    Runs IF with different learning CQ implementations for RQ3e
    """
    make_result_file(result_file)
    pool = Pool(processes=processes)
    results = []
    for x in range(runs):
        for oracle_type in ['RandomWord1000', 'RandomWp50', 'RandomWp100', 'RandomWp200', 'WpK']:
            results.append(pool.apply_async(algorithm, args=(implementations, [
            ], 'IF-AL#', 'adg', 'RandomWp100', oracle_type, None, error_outputs, True, x)))
    pool.close()
    pool.join()
    with open(result_file, 'a') as file:
        for p in results:
            file.write(p.get())


def experiment_perfect_knowledge(implementations, classification, error_outputs, runs, processes, result_file):
    """ 
    Runs RAL# and RL# for RQ2b
    """
    make_result_file(result_file)
    pool = Pool(processes=processes)
    results = []
    for x in range(runs):
        for method in ['IF-AL#', 'AL#', 'L#']:
            if 'IF' in method:
                results.append(pool.apply_async(algorithm, args=(implementations, [
                ], method, 'adg', 'PerfectKnowledge', 'PerfectKnowledge', None, error_outputs, True, x)))
            else:
                results.append(pool.apply_async(algorithm, args=(implementations, [
                ], method, None, 'PerfectKnowledge', 'PerfectKnowledge', None, error_outputs, True, x)))
    pool.close()
    pool.join()
    with open(result_file, 'a') as file:
        for p in results:
            file.write(p.get())


def motivational_experiment(implementations, specifications, classification, result_file, error_outputs):
    experiment_RQ0_closed_world_fingerprint(
        implementations, specifications, classification, result_file)
    experiment_RQ0_IF(implementations, specifications,
                      classification, result_file, error_outputs)
    experiment_RQ0_LSharp(implementations, specifications,
                          classification, result_file)


def experiment_RQ0_closed_world_fingerprint(implementations, specifications, classification, result_file):
    """ 
    Runs the motivation Experiment from Section 2 (Overview).
    It performs fingerprinting when starting with 11 or 21 specifications of the 22 of TLS.
    """
    runs = 10
    for start_spec in [11, 21]:
        for x in range(runs):
            random.seed(x)
            random.shuffle(specifications)
            specs = specifications[:start_spec]
            shallow_fingerprint(implementations, list(
                specs), classification, result_file, 'sep_seq', None, len(specs))


def experiment_RQ0_IF(implementations, specifications, classification, result_file, error_outputs):
    """ 
    Runs the motivation Experiment from Section 2 (Overview).
    It performs IF without learning but with conformance testing when starting with 11 or 21 specifications of the 22 of TLS.
    """
    runs = 10
    pool = Pool(processes=6)
    results = []
    for start_spec in [11, 21]:
        for x in range(runs):
            results.append(pool.apply_async(error_shallow_fingerprint_if, args=(
                implementations, specifications, classification, result_file, 'adg', start_spec, 'RandomWp100', error_outputs, x)))
    pool.close()
    pool.join()
    with open(result_file, 'a') as file:
        for p in results:
            file.write(p.get())


def experiment_RQ0_LSharp(implementations, specifications, classification, result_file):
    """ 
    Runs the motivation Experiment from Section 2 (Overview).
    It performs R-L# with more conformance testing.
    """
    runs = 10
    pool = Pool(processes=6)
    results = []
    for x in range(runs):
        results.append(pool.apply_async(algorithm, args=(implementations, [
        ], 'L#', 'adg', 'RandomWp100', 'RandomWp100', None, None, False, x)))
        results.append(pool.apply_async(algorithm, args=(implementations, [
        ], 'L#', 'adg', 'RandomWp500', 'RandomWp500', None, None, False, x)))
    pool.close()
    pool.join()
    with open(result_file, 'a') as file:
        for p in results:
            file.write(p.get())


def make_result_file(result_file):
    if not os.path.isfile(result_file):  # Create the file
        with open(result_file, mode="w", newline="", encoding="utf-8") as f:
            f.write("method,oracle_type1,oracle_type2,fingerprint_type,error_aware,total_separating_queries,total_separating_symbols,total_conformance_queries,total_conformance_symbols,total_learning_queries,total_learning_symbols,learned_models,learning_fp,matching_fp,len(specifications),start_specs,not_found,budget\n")


if __name__ == "__main__":
    """ 
    Main function that parser the arguments, initializes the benchmark specific variables and runs an experiment.
    """
    parser = argparse.ArgumentParser("simple_example")
    parser.add_argument("experiment", help="Experiment to run ('RQ0_closed_world_fingerprint', 'RQ0_IF', 'RQ0_LSharp', 'RQ1_perfect_knowledge', 'RQ1_Budget', 'RQ1_RQ2', 'RQ1_additional', 'RQ2_additional', 'RQ3', 'duplicates').", type=str)
    parser.add_argument(
        "benchmark", help="Benchmark to use ('TLS', 'SSH', 'MQTT', 'BLE', 'BLEDiff).", type=str)
    parser.add_argument(
        "-r", "--runs", help="Runs to execute, default = 20.", type=int, default=20)
    parser.add_argument(
        "-p", "--processes", help="Processes to use, default = 2.", type=int, default=2)
    args = parser.parse_args()

    experiment = args.experiment
    benchmark = args.benchmark
    runs = args.runs
    processes = args.processes

    budget = None
    error_outputs = None
    if benchmark == "TLS":
        implementations, specifications, classification = get_TLS_models()
        func = get_TLS_models
        budget = 100000
        error_outputs = [' ConnectionClosed', ' APPLICATION|ALERT_WARNING_CLOSE_NOTIFY|ConnectionClosed', ' ALERT_WARNING_NO_RENEGOTIATION|APPLICATION|ALERT_WARNING_CLOSE_NOTIFY|ConnectionClosed', ' ALERT_FATAL_DECODE_ERROR|ConnectionClosed', ' ALERT_FATAL_UNEXPECTED_MESSAGE|ConnectionClosed',
                         ' ALERT_FATAL_BAD_RECORD_MAC|ConnectionClosed', ' APPLICATION|ConnectionClosed', ' ALERT_FATAL_DECRYPTION_FAILED_RESERVED|ConnectionClosed', ' ALERT_FATAL_DECRYPT_ERROR|ConnectionClosed', ' ALERT_FATAL_ILLEGAL_PARAMETER|ConnectionClosed']
    elif benchmark == "opcua":
        implementations, specifications, classification = get_opcua_models()
        func = get_opcua_models
        budget = 10000
        error_outputs = [" Eof,"]
    elif benchmark == "SSH":
        implementations, specifications, classification = get_SSH_models()
        func = get_SSH_models
        budget = 750000
        error_outputs = [" DISCONNECT|NO_CONN|NO_CONN ", " DISCONNECT ",
                         "  KEXINIT+DISCONNECT  ", " NO_CONN ", " KEXINIT+DISCONNECT "]
    elif benchmark == "MQTT":
        implementations, specifications, classification = get_MQTT_models()
        func = get_MQTT_models
        budget = 100000
        error_outputs = ["DISCONNECT__CONCLOSED", "CONCLOSED"]
    elif benchmark == "BLE":
        implementations, specifications, classification = get_BLE_models()
        func = get_BLE_models
        budget = 2500
        error_outputs = []
    elif benchmark == "BLEDiff":
        implementations, specifications, classification = get_BLEDiff_models()
        func = get_BLEDiff_models
        budget = 10000
        error_outputs = []

    result_file = f'./{experiment}_{benchmark}.csv'

    if experiment == "motivational":
        if benchmark != "TLS":
            raise Exception("This experiment is only defined for TLS")
        make_result_file(result_file)
        motivational_experiment(
            implementations, specifications, classification, result_file, error_outputs)
    elif experiment == "RQ1":
        run_standard_config(implementations, error_outputs,
                            runs, processes, result_file)
    elif experiment == "RQ2a":
        run_baselines(implementations, error_outputs,
                      runs, processes, result_file)
    elif experiment == "RQ2b":
        experiment_perfect_knowledge(
            implementations, classification, error_outputs, runs, processes, result_file)
    elif experiment == "RQ3a":
        run_naive_config(implementations, error_outputs,
                         runs, processes, result_file)
    elif experiment == "RQ3b":
        run_error(implementations, error_outputs, runs, processes, result_file)
    elif experiment == "RQ3c":
        run_fingerprinting(implementations, error_outputs,
                           runs, processes, result_file)
    elif experiment == "RQ3d":
        run_learning(implementations, error_outputs,
                     runs, processes, result_file)
    elif experiment == "RQ3e":
        run_testing(implementations, error_outputs,
                    runs, processes, result_file)
    elif experiment == "RQ3f":
        run_learning_cq(implementations, error_outputs,
                        runs, processes, result_file)
    elif experiment == "All":
        run_standard_config(implementations, error_outputs,
                            runs, processes, f'./RQ1_{benchmark}.csv')
        run_baselines(implementations, error_outputs, runs,
                      processes, f'./RQ2a_{benchmark}.csv')
        experiment_perfect_knowledge(
            implementations, classification, error_outputs, runs, processes, f'./RQ2b_{benchmark}.csv')
        run_error(implementations, error_outputs, runs,
                  processes, f'./RQ3b_{benchmark}.csv')
        run_fingerprinting(implementations, error_outputs,
                           runs, processes, f'./RQ3c_{benchmark}.csv')
        run_learning(implementations, error_outputs, runs,
                     processes, f'./RQ3d_{benchmark}.csv')
        run_testing(implementations, error_outputs, runs,
                    processes, f'./RQ3e_{benchmark}.csv')
        run_learning_cq(implementations, error_outputs, runs,
                        processes, f'./RQ3f_{benchmark}.csv')
        run_naive_config(implementations, error_outputs, runs,
                         processes, f'./RQ3a_{benchmark}.csv')
