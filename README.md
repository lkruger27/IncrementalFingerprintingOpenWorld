# Incremental Fingerprinting Experiments
This artifact details how the experiments of the paper ``Incremental Fingerprinting in an Open World'' for all presented results can be reproduced.
Additionally, the artifact contains learned models, results and details on how incremental fingerprinting can be used to learn a list of implementations.

The artifact is structured as follows:
1. Explanation of the benchmarks.
2. Explanation of the incremental fingerprinting code including: an explanation of the structure, details on how to install dependencies, an example run, how to generate the plots and runtime information.
3. Explanation of the incremental fingerprinting code for new experiments.

# Benchmarks

We use benchmark sets: TLS, SSH, MQTT, BLE and BLEDiff. We include .dot files for most of these models and how these models can be generated if they are not existing benchmarks.

## TLS
These are models from the Master's Thesis `Fingerprinting TLS implementations using model learning` by Erwin Janssen. The models are contained in directories `mbedtls` and `openssl`. The file `LearnTLSExperiment.py` runs L# for each model and stores the results in `L#_results.csv`.
The models can be found [here](https://github.com/tlsprint/models).

We set Oe to all outputs containing the substring 'ConnectionClosed'. 
More precisely Oe = [' ConnectionClosed', ' APPLICATION|ALERT_WARNING_CLOSE_NOTIFY|ConnectionClosed', ' ALERT_WARNING_NO_RENEGOTIATION|APPLICATION|ALERT_WARNING_CLOSE_NOTIFY|ConnectionClosed', ' ALERT_FATAL_DECODE_ERROR|ConnectionClosed', ' ALERT_FATAL_UNEXPECTED_MESSAGE|ConnectionClosed', ' ALERT_FATAL_BAD_RECORD_MAC|ConnectionClosed', ' APPLICATION|ConnectionClosed', ' ALERT_FATAL_DECRYPTION_FAILED_RESERVED|ConnectionClosed', ' ALERT_FATAL_DECRYPT_ERROR|ConnectionClosed']

## SSH
These are three models from `Model Learning and Model Checking of SSH Implementations` by Fiterau-Brostean et al. and an additional 17 models mutated from these 3 base models. The original models end in suffix `Orig`. The file `Mutator.py` contains code for mutating a model. 
The file `LearnSSHExperiment.py` runs L# for each model and stores the results in `L#_results.csv`. 
We set Oe to all outputs containing the substring DISCONNECT or NO_CONN. 
More precisely Oe = [" DISCONNECT|NO_CONN|NO_CONN ", " DISCONNECT ", "  KEXINIT+DISCONNECT  ", " NO_CONN ", " KEXINIT+DISCONNECT "] 

## OPC UA
These are models of Open Platform Communication Unified Architecture (OPC UA) from the paper "Mealy Verifier: An Automated, Exhaustive, and Explainable Methodology for Analyzing State Machines in Protocol Implementations" by Tran Van et al. 
The models can be found on their [linked github](https://github.com/artfire52/Mealy-Verifier/tree/main).
We processed the models such that they could be read by AALpy.
Specifically, we made the following adjustments:
    - We added '__start0 -> s0;' to all files
    - We added 's' prefix to state names and removed quotes
    - We removed fontsize and url information from labels
    - We removed transitions with input 'active_session_cert ' as not all models used this input.
We use error output set Oe = [" Eof, "].

## MQTT
These are models learned by interacting with various MQTT brokers using code from `Learning-Based Fuzzing of IoT Message Brokers` by Aichernig et al. The file `run.sh` can be used to generate models. 
Note that the MQTT broker still need to be installed. We refer to the installation guide of the respective broker, most can directly be installed with docker.
In the installation, please ensure that ports are forwarded as stated in `run.sh`. 
For better reliability, we recommend learning broker one-by-one.
The file `results.csv` contains the learning information using L#.
Er use error output set Oe = ["DISCONNECT__CONCLOSED", "CONCLOSED"]

## BLE 
The BLE models can be found in directory `BLELearning/out/`. Some of these models are copied from the paper `Fingerprinting Bluetooth Low Energy Devices via Active Automata Learning` and the thesis `Automata Learning for Security Testing and Analysis in Networked Environments` of Andrea Pferscher. The new models can be found in `BLELearning/results/` and generated using `BLESULConnectingStart.py`. The file `LearnBLEExperiment.py` runs L# for each model and stores the results in `L#_results.csv`. 
We use Oe = []

## BLEDiff
These 6 models were provided by the authors of `Blediff: Scalable and property-agnostic noncompliance checking for ble implementations` but we do not have permission to share them. Therefore, the `BLEDiff_Models` directory only provides the learning results and how we generated the results.
We use Oe = []

# Incremental Fingerprinting 
The directory `fingerprinting` contains the results, all the files for running the experiments and the generation of plots.

The files `FingerprintingIngredients` contains the IncrementalFingerprinting and IdentifyOrLearn algorithm while `FingerprintingExperiments` can be used to run experiments using these algorithms. The result csv is stored in the `results` directory. Plots can be generated per experiment, see directory `journal_plots`. 

## Available Experiments
- "motivational_experiment": Runs the experiments necessary for the motivation experiment mentioned in Section 2. This experiment is only available for TLS.
- "RQ1": Runs IF on a benchmark.
- "RQ2a": Runs RAL#_de and RL#_de on a benchmark with RandomWp100.
- "RQ2b": Runs RAL#_de and RL#_de on a benchmark and assumes a perfect teacher.
- "RQ3a": Runs IF without error-awareness on a benchmark (generates the same results for BLE and BLEDiff as for these benchmarks Oe = []).
- "RQ3b": Runs IF with SepSeq as fingerprinting algorithm instead of ADG.
- "RQ3c": Runs IF with L# as learning algorithm instead of AL#.
- "RQ3d": Runs IF with different CQ algorithm for the CQ AFTER fingerprinting.
- "RQ3e": Runs IF with different CQ algorithm for the CQ DURING learning.
- "RQ3f": Runs IF with the naive baseline as stated in Table 2.
-  "All": Runs all experiments needed in the experimental evaluation (not the motivational experiment).

The benchmark names are: 'TLS', 'opcua', 'SSH', 'MQTT', 'BLE' and 'BLEDiff'.

## Example
To run the experiments locally, set up a virtual environment (`python3 -m venv venv` and activate it `source ./venv/bin/activate`) and install all libraries by running 
```
    pip install -r requirements.txt
```

To run an experiment the following command can be used:
```
    PYTHONHASHSEED=0 python3 ./fingerprinting/FingerprintingExperiments.py `experimentname` `benchmarkname` -r 1 -p 2
```
Here `-r` indicates the number of runs, which is set to 30 for our experiments. Parameter `-p` indicates the number of processes and is set to 2 as default value. For example,
```
    PYTHONHASHSEED=0 python3 ./fingerprinting/FingerprintingExperiments.py "RQ3a" "TLS" -r 1 -p 2
```

Running this command will append results to file `./RQ3a_TLS.csv`. When running "All", the results will appear under their respective experiment names. 

Note that:
- RQ1 needs to be executed to obtain all plots in Section 6, e.g., RQ3e only runs the configuration without error-awareness and to generate the plot RQ1 also needs to be executed. 
- The motivational experiment is only available for TLS and is always run for 10 seeds, i.e., setting -r has no effect on this experiment.
- The experiments cannot be replicated for BLEDiff as the models are not publicly available. 

## Motivational experiment
Summarized tables for each experiment, including the motivational experiment can be made using
```
    python3 ./fingerprinting/journal_plots/table_maker.py
```

We've compiled the summarized result in a [pdf](fingerprinting/results/SummarizedResults.pdf).
## Plots
To generate a plot with new results, run:
```
    python3 ./fingerprinting/journal_plots/plot_RQ*.py
```

For example, to plot Figure 3, stored in `RQ1.png` run:
```
    python3 ./fingerprinting/journal_plots/plot_RQ1.py
```

All results are contained in the artifact ([see](fingerprinting/results/)), thus, each figure can be reproduced without running any experiments by changing the expected file locations.

## Runtime Info
The runtimes vary a lot per benchmark. For instance, running "All" for TLS for 1 seed and 6 processes, takes roughly 13 minutes.
However, `MQTT` and `SSH` may require several hours.

# Learning a list of Implementations
Besides running the experiments detailed in the paper, this artifact can be used to make new experiments using the following command:
```
PYTHONHASHSEED=0 python3 ./fingerprinting/FingerprintingInterface.py 'benchmark' 'algorithm' 'error_outputs' 
```
This will run the specified algorithm on a directory containing `.dot` models and provides a summary after executions. For example:

```
> PYTHONHASHSEED=0 python3 ./fingerprinting/FingerprintingInterface.py "./TLS/mbedtls/" "IF" "' ConnectionClosed', ' APPLICATION|ALERT_WARNING_CLOSE_NOTIFY|ConnectionClosed'" 
-----------------------------------
Learning Finished of ./TLS/mbedtls/ using IF with:
  - Error outputs: [' ConnectionClosed', ' APPLICATION|ALERT_WARNING_CLOSE_NOTIFY|ConnectionClosed'],
  - Error-aware enabled: True,
  - Fingerprint Algorithm: ADG,
  - Fingerprint Conformance Check: RandomWp100,
  - Learning Algorithm: AL#,
  - Learning Conformance Check: RandomWp100.
-----------------------------------
Accuracy
 # Number of Implementations          : 332
 # Found Specifications               : 6
 # Correctly Learned Implementations  : 100.0%
-----------------------------------
Fingerprinting
 # Queries  : 930
 # Steps    : 3767
Fingerprint Conformance Check
 # Queries  : 81821
 # Steps    : 385803
Learning
 # Queries  : 1253
 # Steps    : 5934
-----------------------------------
```

The following mandatory arguments should be provided:
- Path to the directory with the implementations.
- Algorithm to use ('IF', 'RL#', 'RAL#').

The following *optional* arguments are available:
- `specifications_directory`: Path to the directory with the specifications.
- `error_aware`: Disables delayed error-awareness.
- `fcq`: Conformance checking algorithm to use after fingerprinting ('PerfectKnowledge', 'RandomWord1000', 'RandomWp100'), only necessary with `IF`. Default='RandomWp100'.
- `lcq`: Conformance checking algorithm to use after learning ('PerfectKnowledge', 'RandomWord1000', 'RandomWp100'), default='RandomWp100'.
- `fingerprint`: Fingerprinting algorithm ('SepSeq', 'ADG'), only necessary with `IF`. Default='ADG'.
- `learning`: Learning algorithm ('AL#', 'L#'), only necessary with `IF`. Default="AL#".
- `print_mapping`: Boolean to indicate whether the mapping should be printed, default="False".
- `seed`: Seed used for randomization, default=0.