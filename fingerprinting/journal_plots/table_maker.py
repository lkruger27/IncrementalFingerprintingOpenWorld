import pandas as pd 

def motivational():
    df_tls = pd.read_csv("./motivational_TLS.csv")
    df_tls['implementations'] = 596
    df_tls['total_symbols'] = df_tls['total_separating_queries'] + df_tls['total_conformance_queries'] + df_tls['total_learning_queries'] + df_tls['total_separating_symbols'] + df_tls['total_conformance_symbols'] + df_tls['total_learning_symbols']
    df_tls['misclassifications'] = 100 * (df_tls['implementations'] - df_tls['learned_models']) / df_tls['implementations']
    df_tls['no_match'] = 100 * (df_tls['not_found']) / df_tls['implementations']

    df_tls = df_tls.drop(columns=["error_aware","total_separating_queries","total_separating_symbols","total_conformance_queries","total_conformance_symbols","total_learning_queries","total_learning_symbols","learned_models","len(specifications)","not_found","budget","implementations"])
        
    print(df_tls.groupby(['start_specs','method','oracle_type1']).mean(numeric_only=True).reset_index())


def RQ2a():
    df_tls = pd.concat([
        pd.read_csv("./RQ2a_TLS.csv"),
        pd.read_csv("./RQ1_TLS.csv")
    ], ignore_index=True)
    df_tls['implementations'] = 596
    df_tls['Benchmark'] = "TLS"
    
    df_opcua = pd.concat([
        pd.read_csv("./RQ2a_opcua.csv"),
        pd.read_csv("./RQ1_opcua.csv")
    ], ignore_index=True)
    df_opcua['implementations'] = 157
    df_opcua['Benchmark'] = "OPC UA"

    df_mqtt = pd.concat([
        pd.read_csv("./RQ2a_MQTT.csv"),
        pd.read_csv("./RQ1_MQTT.csv")
    ], ignore_index=True)
    df_mqtt['Benchmark'] = "MQTT"
    df_mqtt['implementations'] = 30

    df_ssh = pd.concat([
            pd.read_csv("./RQ2a_SSH.csv"),
            pd.read_csv("./RQ1_SSH.csv")
        ], ignore_index=True)
    df_ssh['Benchmark'] = "SSH"
    df_ssh['implementations'] = 100

    df_ble = pd.concat([
            pd.read_csv("./RQ2a_BLE.csv"),
            pd.read_csv("./RQ1_BLE.csv")
        ], ignore_index=True)
    df_ble['Benchmark'] = "BLE"
    df_ble['implementations'] = 40

    df_blediff = pd.concat([
        pd.read_csv("./RQ2a_BLEDiff.csv"),
        pd.read_csv("./RQ1_BLEDiff.csv")
    ], ignore_index=True)
    df_blediff['Benchmark'] = "BLEDiff"
    df_blediff['implementations'] = 30

    df = pd.concat([df_tls, df_opcua, df_ssh, df_mqtt, df_ble, df_blediff], ignore_index=True)

    df['Total Interactions'] = df['total_separating_queries'] + df['total_conformance_queries'] + df['total_learning_queries'] + df['total_separating_symbols'] + df['total_conformance_symbols'] + df['total_learning_symbols']

    df['Fingerprint Interactions'] = df['total_separating_queries'] + df['total_separating_symbols'] 
    df['FCQ Interactions'] = df['total_conformance_queries'] + df['total_conformance_symbols']
    df['Learn Interactions'] = df['total_learning_queries'] + df['total_learning_symbols']

    df = df.groupby(['Benchmark','method']).mean(numeric_only=True).reset_index()

    df['Misclassifications'] = df.apply(lambda x: str(round(100*(x['implementations']- x['learned_models'])/x['implementations'],1)) + "\%", axis=1)


    df_reordered = df[['Benchmark','method','Misclassifications','Fingerprint Interactions','FCQ Interactions','Learn Interactions','Total Interactions']]
    df_reordered = df_reordered.sort_values(by=['Benchmark','method'])
    print(df_reordered.to_latex(columns=['Benchmark','method','Misclassifications','Fingerprint Interactions','FCQ Interactions','Learn Interactions','Total Interactions'],float_format="%.0f",index=False,column_format='llrrrrr'))
    
def RQ2b():
    df_tls = pd.read_csv("./RQ2b_TLS.csv")
    df_tls['implementations'] = 596
    df_tls['Benchmark'] = "TLS"
    
    df_opcua = pd.read_csv("./RQ2b_opcua.csv")
    df_opcua['implementations'] = 157
    df_opcua['Benchmark'] = "OPC UA"

    df_mqtt = pd.read_csv("./RQ2b_MQTT.csv")
    df_mqtt['Benchmark'] = "MQTT"
    df_mqtt['implementations'] = 30

    df_ssh = pd.read_csv("./RQ2b_SSH.csv")
    df_ssh['Benchmark'] = "SSH"
    df_ssh['implementations'] = 100

    df_ble = pd.read_csv("./RQ2b_BLE.csv")
    df_ble['Benchmark'] = "BLE"
    df_ble['implementations'] = 40

    df_blediff = pd.read_csv("./RQ2b_BLEDiff.csv")
    df_blediff['Benchmark'] = "BLEDiff"
    df_blediff['implementations'] = 30

    df = pd.concat([df_tls, df_opcua, df_ssh, df_mqtt, df_ble, df_blediff], ignore_index=True)

    df['Total Interactions'] = df['total_separating_queries'] + df['total_conformance_queries'] + df['total_learning_queries'] + df['total_separating_symbols'] + df['total_conformance_symbols'] + df['total_learning_symbols']

    df['Fingerprint Interactions'] = df['total_separating_queries'] + df['total_separating_symbols'] 
    df['FCQ Interactions'] = df['total_conformance_queries'] + df['total_conformance_symbols']
    df['Learn Interactions'] = df['total_learning_queries'] + df['total_learning_symbols']

    df = df.groupby(['Benchmark','method']).mean(numeric_only=True).reset_index()

    df['Misclassifications'] = df.apply(lambda x: str(round(100*(x['implementations']- x['learned_models'])/x['implementations'],1)) + "\%", axis=1)


    df_reordered = df[['Benchmark','method','Misclassifications','Fingerprint Interactions','FCQ Interactions','Learn Interactions','Total Interactions']]
    df_reordered = df_reordered.sort_values(by=['Benchmark','method'])
    print(df_reordered.to_latex(columns=['Benchmark','method','Misclassifications','Fingerprint Interactions','FCQ Interactions','Learn Interactions','Total Interactions'],float_format="%.0f",index=False,column_format='llrrrrr'))
    
    
def RQ3():
    df_tls = pd.concat([
        pd.read_csv("./RQ3a_TLS.csv"),
        pd.read_csv("./RQ3b_TLS.csv"),
        pd.read_csv("./RQ3c_TLS.csv"),
        pd.read_csv("./RQ3d_TLS.csv"),
        pd.read_csv("./RQ3e_TLS.csv"),
        pd.read_csv("./RQ3f_TLS.csv"),
        pd.read_csv("./RQ1_TLS.csv")
    ], ignore_index=True)
    df_tls['implementations'] = 596
    df_tls['Benchmark'] = "TLS"
    
    df_opcua = pd.concat([
        pd.read_csv("./RQ3a_opcua.csv"),
        pd.read_csv("./RQ3b_opcua.csv"),
        pd.read_csv("./RQ3c_opcua.csv"),
        pd.read_csv("./RQ3d_opcua.csv"),
        pd.read_csv("./RQ3e_opcua.csv"),
        pd.read_csv("./RQ3f_opcua.csv"),
        pd.read_csv("./RQ1_opcua.csv")
    ], ignore_index=True)
    df_opcua['implementations'] = 157
    df_opcua['Benchmark'] = "OPC UA"

    df_mqtt = pd.concat([
        pd.read_csv("./RQ3a_MQTT.csv"),
        pd.read_csv("./RQ3b_MQTT.csv"),
        pd.read_csv("./RQ3c_MQTT.csv"),
        pd.read_csv("./RQ3d_MQTT.csv"),
        pd.read_csv("./RQ3e_MQTT.csv"),
        pd.read_csv("./RQ3f_MQTT.csv"),
        pd.read_csv("./RQ1_MQTT.csv")
    ], ignore_index=True)
    df_mqtt['Benchmark'] = "MQTT"
    df_mqtt['implementations'] = 30

    df_ssh = pd.concat([
            pd.read_csv("./RQ3a_SSH.csv"),
            pd.read_csv("./RQ3b_SSH.csv"),
            pd.read_csv("./RQ3c_SSH.csv"),
            pd.read_csv("./RQ3d_SSH.csv"),
            pd.read_csv("./RQ3e_SSH.csv"),
            pd.read_csv("./RQ3f_SSH.csv"),
            pd.read_csv("./RQ1_SSH.csv")
        ], ignore_index=True)
    df_ssh['Benchmark'] = "SSH"
    df_ssh['implementations'] = 100

    df_ble = pd.concat([
            pd.read_csv("./RQ3a_BLE.csv"),
            pd.read_csv("./RQ3b_BLE.csv"),
            pd.read_csv("./RQ3c_BLE.csv"),
            pd.read_csv("./RQ3d_BLE.csv"),
            pd.read_csv("./RQ3e_BLE.csv"),
            pd.read_csv("./RQ3f_BLE.csv"),
            pd.read_csv("./RQ1_BLE.csv")
        ], ignore_index=True)
    df_ble['Benchmark'] = "BLE"
    df_ble['implementations'] = 40

    df_blediff = pd.concat([
        pd.read_csv("./RQ3a_BLEDiff.csv"),
        pd.read_csv("./RQ3b_BLEDiff.csv"),
        pd.read_csv("./RQ3c_BLEDiff.csv"),
        pd.read_csv("./RQ3d_BLEDiff.csv"),
        pd.read_csv("./RQ3e_BLEDiff.csv"),
        pd.read_csv("./RQ3f_BLEDiff.csv"),
        pd.read_csv("./RQ1_BLEDiff.csv")
    ], ignore_index=True)
    df_blediff['Benchmark'] = "BLEDiff"
    df_blediff['implementations'] = 30

    df = pd.concat([df_tls, df_opcua, df_ssh, df_mqtt, df_ble, df_blediff], ignore_index=True)

    df = df[(df['method']=='IF-L#') | (df['method']=='IF-AL#')]
    df.replace('adg', 'ADG', inplace=True)
    df.replace('sep_seq', 'SepSeq', inplace=True)
    df.replace('IF-AL#', '\\adaptivelsharp', inplace=True)
    df.replace('IF-L#', '\\lsharp', inplace=True)
    # df['Matching - Learning'] = df['fingerprint_type'] + ' - ' + df['oracle_type1'] + ' - ' + df['method']

    df['Name'] = ""
    df['Fingerprint'] =  df['fingerprint_type']
    df['FCQ'] = df['oracle_type1']
    df['Learning'] = df['method']
    df['LCQ'] = df['oracle_type2']
    df['Error-aware'] = df['error_aware']
    df['Total Interactions'] = df['total_separating_queries'] + df['total_conformance_queries'] + df['total_learning_queries'] + df['total_separating_symbols'] + df['total_conformance_symbols'] + df['total_learning_symbols']

    df['Fingerprint Interactions'] = df['total_separating_queries'] + df['total_separating_symbols'] 
    df['FCQ Interactions'] = df['total_conformance_queries'] + df['total_conformance_symbols']
    df['Learn Interactions'] = df['total_learning_queries'] + df['total_learning_symbols']

    df = df.groupby(['Benchmark','Error-aware','Fingerprint','Learning','FCQ','LCQ','Name']).mean(numeric_only=True).reset_index()

    df['Misclassifications'] = df.apply(lambda x: str(round(100*(x['implementations']- x['learned_models'])/x['implementations'],1)) + "\%", axis=1)


    df_reordered = df[['Benchmark','Name','Fingerprint','FCQ','Learning','LCQ','Error-aware','Misclassifications','Fingerprint Interactions','FCQ Interactions','Learn Interactions','Total Interactions']]
    df_reordered = df_reordered.sort_values(by=['Benchmark','Error-aware','Fingerprint','Learning','FCQ','LCQ'])
    print(df_reordered.to_latex(columns=['Benchmark','Name','Fingerprint','FCQ','Learning','LCQ','Error-aware','Misclassifications','Fingerprint Interactions','FCQ Interactions','Learn Interactions','Total Interactions'],float_format="%.0f",index=False,column_format='llrrrrrrr'))



RQ3()
RQ2a()
RQ2b()
motivational()