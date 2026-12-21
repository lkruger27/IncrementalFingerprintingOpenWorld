import pandas as pd 
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import seaborn as sns

#### ORACLE EXPERIMENTS ####
plt.rcParams['figure.constrained_layout.use'] = True
plt.rcParams["figure.figsize"] = (6,4)

df_tls = pd.concat([
    pd.read_csv("./RQ3f_TLS.csv"),
    pd.read_csv("./RQ1_TLS.csv")
], ignore_index=True)
df_tls['implementations'] = 596
df_tls['benchmark'] = "TLS"

df_opcua = pd.concat([
    pd.read_csv("./RQ3f_opcua.csv"),
    pd.read_csv("./RQ1_opcua.csv")
], ignore_index=True)
df_opcua['implementations'] = 157
df_opcua['benchmark'] = "OPC UA"

df_mqtt = pd.concat([
    pd.read_csv("./RQ3f_MQTT.csv"),
    pd.read_csv("./RQ1_MQTT.csv")
], ignore_index=True)
df_mqtt['benchmark'] = "MQTT"
df_mqtt['implementations'] = 30

df_ssh = pd.concat([
    pd.read_csv("./RQ3f_SSH.csv"),
    pd.read_csv("./RQ1_SSH.csv")
], ignore_index=True)
df_ssh['benchmark'] = "SSH"
df_ssh['implementations'] = 100

df_ble = pd.concat([
    pd.read_csv("./RQ3f_BLE.csv"),
    pd.read_csv("./RQ1_BLE.csv")
], ignore_index=True)
df_ble['benchmark'] = "BLE"
df_ble['implementations'] = 40

df_blediff = pd.concat([
    pd.read_csv("./RQ3f_BLEDiff.csv"),
    pd.read_csv("./RQ1_BLEDiff.csv")
], ignore_index=True)
df_blediff['benchmark'] = "BLEDiff"
df_blediff['implementations'] = 30

df = pd.concat([df_tls, df_opcua, df_ssh, df_ble, df_blediff, df_mqtt], ignore_index=True)


df['misclassifications'] = 100 * (df['implementations'] - df['learned_models']) / df['implementations']
df['total_symbols'] = df['total_separating_queries'] + df['total_conformance_queries'] + df['total_learning_queries'] + df['total_separating_symbols'] + df['total_conformance_symbols'] + df['total_learning_symbols']

df_cq2 = df[(df['method']=='IF-AL#') & (df['oracle_type1']=='RandomWp100') & (df['fingerprint_type']=='adg') & (df['oracle_type2']=='WpK') & (df['error_aware']==True)]
df_cq1000 = df[(df['method']=='IF-AL#') & (df['oracle_type1']=='RandomWp100') & (df['fingerprint_type']=='adg') & (df['oracle_type2']=='RandomWord1000') & (df['error_aware']==True)]
df_cq50 = df[(df['method']=='IF-AL#') & (df['oracle_type1']=='RandomWp100') & (df['fingerprint_type']=='adg') & (df['oracle_type2']=='RandomWp50') & (df['error_aware']==True)]
df_cq200 = df[(df['method']=='IF-AL#') & (df['oracle_type1']=='RandomWp100') & (df['fingerprint_type']=='adg') & (df['oracle_type2']=='RandomWp200') & (df['error_aware']==True)]
df_if = df[(df['method']=='IF-AL#') & (df['oracle_type1']=='RandomWp100') & (df['fingerprint_type']=='adg') & (df['oracle_type2']=='RandomWp100') & (df['error_aware']==True)]

benchmarks = ['MQTT', 'BLE', 'BLEDiff', 'SSH', 'TLS', 'OPC UA']

def calculate_stats(data):
    stats = data.groupby('benchmark').agg(
        x_mean=('misclassifications', 'mean'),
        x_std=('misclassifications', 'std'),
        y_mean=('total_symbols', 'mean'),
        y_std=('total_symbols', 'std')
    )

    return stats.reindex(benchmarks).reset_index()

stats_if = calculate_stats(df_if)
stats_cq50 = calculate_stats(df_cq50)
stats_cq200 = calculate_stats(df_cq200)
stats_cq2 = calculate_stats(df_cq2)
stats_cq1000 = calculate_stats(df_cq1000)

benchmark_colors = {
    'SSH': 'tab:red',
    'TLS': 'tab:purple',
    'OPC UA': 'tab:pink',
    'MQTT': 'tab:green',
    'BLE': 'tab:blue',
    'BLEDiff': 'tab:orange'
}

# Error-aware (circles)
for _, row in stats_if.iterrows():
    plt.errorbar(
        x=row['x_mean'],
        y=row['y_mean'],
        xerr=row['x_std'],
        yerr=row['y_std'],
        fmt='o',
        color=benchmark_colors[row['benchmark']],
        ecolor='black',
        markeredgecolor='black',
        markersize=10,
        capsize=4
    )

# cq50 (*)
for _, row in stats_cq50.iterrows():
    plt.errorbar(
        x=row['x_mean'],
        y=row['y_mean'],
        xerr=row['x_std'],
        yerr=row['y_std'],
        fmt='s',
        color=benchmark_colors[row['benchmark']],
        ecolor='black',
        markeredgecolor='black',
        markersize=10,
        capsize=4
    )
    
# cq200 (diamond)
for _, row in stats_cq200.iterrows():
    plt.errorbar(
        x=row['x_mean'],
        y=row['y_mean'],
        xerr=row['x_std'],
        yerr=row['y_std'],
        fmt='d',
        color=benchmark_colors[row['benchmark']],
        ecolor='black',
        markeredgecolor='black',
        markersize=10,
        capsize=4
    )
    
# cq1000 (*)
for _, row in stats_cq1000.iterrows():
    plt.errorbar(
        x=row['x_mean'],
        y=row['y_mean'],
        xerr=row['x_std'],
        yerr=row['y_std'],
        fmt='*',
        color=benchmark_colors[row['benchmark']],
        ecolor='black',
        markeredgecolor='black',
        markersize=10,
        capsize=4
    )
    
# cq2 (diamond)
for _, row in stats_cq2.iterrows():
    plt.errorbar(
        x=row['x_mean'],
        y=row['y_mean'],
        xerr=row['x_std'],
        yerr=row['y_std'],
        fmt='^',
        color=benchmark_colors[row['benchmark']],
        ecolor='black',
        markeredgecolor='black',
        markersize=10,
        capsize=4
    )

plt.xlabel('Misclassifications (%)',fontsize=13)
plt.ylabel('Total Symbols (log scale)',fontsize=13)
plt.yticks(fontsize=12)
plt.xticks(fontsize=12)
plt.ylim(50000,200000000)
plt.xlim(-2,80)
plt.xlim(-2,80)
plt.yscale('log',base=10) 
legend_elements = [Line2D([0], [0], lw=0, color='tab:red', marker='o', label='SSH'),
                   Line2D([0], [0], lw=0, color='tab:purple', marker='o', label='TLS'),
                   Line2D([0], [0], lw=0, color='tab:pink', marker='o', label='OPC UA'),
                   Line2D([0], [0], lw=0, color='tab:green', marker='o', label='MQTT'),
                   Line2D([0], [0], lw=0, color='tab:blue', marker='o', label='BLE'),
                   Line2D([0], [0], lw=0, color='tab:orange', marker='o', label='BLEDiff'),
                   Line2D([0], [0], lw=0, color='k', marker='o', label='INFERNAL'),
                   Line2D([0], [0], lw=0, color='k', marker='^', label='LCQ=Wp2'),
                   Line2D([0], [0], lw=0, color='k', marker='d', label='LCQ=RandomWp200'),
                   Line2D([0], [0], lw=0, color='k', marker='s', label='LCQ=RandomWp50'),
                   Line2D([0], [0], lw=0, color='k', marker='*', label='LCQ=RandomWord1000'),]
plt.legend(handles=legend_elements, loc='lower right')
plt.tight_layout()
plt.savefig('./fingerprinting/journal_plots/RQ3f.png', bbox_inches='tight',dpi=500)

