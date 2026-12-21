import pandas as pd 
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import seaborn as sns


#### ORACLE EXPERIMENTS ####
plt.rcParams['figure.constrained_layout.use'] = True
plt.rcParams["figure.figsize"] = (6,4)

df_tls = pd.concat([
    pd.read_csv("./RQ2b_TLS.csv"),
    pd.read_csv("./RQ1_TLS.csv")
], ignore_index=True)
df_tls['implementations'] = 596
df_tls['benchmark'] = "TLS"

df_opcua = pd.concat([
    pd.read_csv("./RQ2b_opcua.csv"),
    pd.read_csv("./RQ1_opcua.csv")
], ignore_index=True)
df_opcua['implementations'] = 157
df_opcua['benchmark'] = "OPC UA"

df_mqtt = pd.concat([
    pd.read_csv("./RQ2b_MQTT.csv"),
    pd.read_csv("./RQ1_MQTT.csv")
], ignore_index=True)
df_mqtt['benchmark'] = "MQTT"
df_mqtt['implementations'] = 30

df_ssh = pd.concat([
    pd.read_csv("./RQ2b_SSH.csv"),
    pd.read_csv("./RQ1_SSH.csv")
], ignore_index=True)
df_ssh['benchmark'] = "SSH"
df_ssh['implementations'] = 100

df_ble = pd.concat([
    pd.read_csv("./RQ2b_BLE.csv"),
    pd.read_csv("./RQ1_BLE.csv")
], ignore_index=True)
df_ble['benchmark'] = "BLE"
df_ble['implementations'] = 40

df_blediff = pd.concat([
    pd.read_csv("./RQ2b_BLEDiff.csv"),
    pd.read_csv("./RQ1_BLEDiff.csv")
], ignore_index=True)
df_blediff['benchmark'] = "BLEDiff"
df_blediff['implementations'] = 30

df = pd.concat([df_tls, df_opcua, df_ble, df_blediff, df_ssh, df_mqtt], ignore_index=True)
df = df[(df['oracle_type1']=='PerfectKnowledge')]


df['misclassifications'] = 100 * (df['implementations'] - df['learned_models']) / df['implementations']
df['total_symbols'] = df['total_separating_queries'] + df['total_conformance_queries'] + df['total_learning_queries'] + df['total_separating_symbols'] + df['total_conformance_symbols'] + df['total_learning_symbols']

df = df[df["method"]!="IF-L#"]
df["method"] = df["method"].replace({"L#":r'R$L^\#_{\mathsf{e}}$', "AL#":r'R$AL^\#_{\mathsf{de}}$', "IF-AL#":r'IF(ADG,Perfect,$AL^\#_{\mathsf{e}}$,$O_{\mathsf{e}}$)'})
df["benchmark"] = df["benchmark"].replace({"TLS":"TLS", "OPC UA":"OPC UA", "SSH":"SSH", "MQTT":"MQTT", "BLE":"BLE", "BLEDiff":"BLEDiff"})
print(df["method"])

g = sns.barplot(df, x="benchmark", y="total_symbols", hue="method", errorbar=None)
g.set_yscale("log")
g.set_ylabel("Number of Symbols (log scale)",fontsize=13)
g.set_xlabel("Benchmark",fontsize=13)
plt.yticks(fontsize=12)
plt.xticks(fontsize=12)
plt.legend(loc='best')
plt.tight_layout()
plt.savefig('./fingerprinting/journal_plots/RQ2b.png', bbox_inches='tight',dpi=500)


