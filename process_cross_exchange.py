{\rtf1\ansi\ansicpg1252\cocoartf2822
\cocoatextscaling0\cocoaplatform0{\fonttbl\f0\fswiss\fcharset0 Helvetica;}
{\colortbl;\red255\green255\blue255;}
{\*\expandedcolortbl;;}
\paperw11900\paperh16840\margl1440\margr1440\vieww11520\viewh8400\viewkind0
\pard\tx720\tx1440\tx2160\tx2880\tx3600\tx4320\tx5040\tx5760\tx6480\tx7200\tx7920\tx8640\pardirnatural\partightenfactor0

\f0\fs24 \cf0 import sys\
import os\
import pandas as pd\
import json\
\
def process_transactions(input_file, output_dir):\
    os.makedirs(output_dir, exist_ok=True)\
\
    df = pd.read_csv(input_file, parse_dates=["timestamp"])\
    df.to_csv(os.path.join(output_dir, "transactions_clean.csv"), index=False)\
\
    # \uc0\u1042 \u1080 \u1079 \u1085 \u1072 \u1095 \u1077 \u1085 \u1085 \u1103  \u1087 \u1086 \u1079 \u1080 \u1094 \u1110 \u1081 \
    positions = df.groupby(["account", "symbol", "side"]).agg(\
        total_qty=("quantity", "sum"),\
        avg_price=("price", "mean")\
    ).reset_index()\
    positions.to_csv(os.path.join(output_dir, "positions.csv"), index=False)\
\
    # \uc0\u1042 \u1080 \u1103 \u1074 \u1083 \u1077 \u1085 \u1085 \u1103  \u1087 \u1088 \u1086 \u1089 \u1090 \u1080 \u1093  cross-exchange \u1087 \u1072 \u1088 \
    pairs = []\
    df_sorted = df.sort_values("timestamp")\
    for account, sym_df in df_sorted.groupby(["account", "symbol"]):\
        for i in range(len(sym_df) - 1):\
            row1, row2 = sym_df.iloc[i], sym_df.iloc[i+1]\
            if row1["side"] != row2["side"] and abs(row1["quantity"] - row2["quantity"]) < 1e-9:\
                pairs.append(\{\
                    "account": account[0],\
                    "symbol": account[1],\
                    "buy_exchange": row1["exchange"] if row1["side"]=="BUY" else row2["exchange"],\
                    "sell_exchange": row1["exchange"] if row1["side"]=="SELL" else row2["exchange"],\
                    "quantity": row1["quantity"],\
                    "buy_price": row1["price"] if row1["side"]=="BUY" else row2["price"],\
                    "sell_price": row1["price"] if row1["side"]=="SELL" else row2["price"],\
                    "profit": (row2["price"]-row1["price"])*row1["quantity"] if row1["side"]=="BUY" else (row1["price"]-row2["price"])*row1["quantity"],\
                \})\
    pairs_df = pd.DataFrame(pairs)\
    pairs_df.to_csv(os.path.join(output_dir, "pairs_detected.csv"), index=False)\
\
    # \uc0\u1060 \u1086 \u1088 \u1084 \u1091 \u1074 \u1072 \u1085 \u1085 \u1103  \u1087 \u1086 \u1074 \u1110 \u1076 \u1086 \u1084 \u1083 \u1077 \u1085 \u1100 \
    messages_path = os.path.join(output_dir, "messages.jsonl")\
    with open(messages_path, "w") as f:\
        for pair in pairs:\
            f.write(json.dumps(pair) + "\\n")\
\
    # \uc0\u1055 \u1110 \u1076 \u1089 \u1091 \u1084 \u1086 \u1082 \
    summary = \{\
        "total_transactions": len(df),\
        "total_positions": len(positions),\
        "pairs_detected": len(pairs),\
    \}\
    with open(os.path.join(output_dir, "summary_report.json"), "w") as f:\
        json.dump(summary, f, indent=2)\
\
    print("Exports written to", output_dir)\
\
if __name__ == "__main__":\
    if len(sys.argv) < 3:\
        print("Usage: python process_cross_exchange.py input.csv output_dir")\
        sys.exit(1)\
    process_transactions(sys.argv[1], sys.argv[2])}