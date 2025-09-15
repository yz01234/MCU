{\rtf1\ansi\ansicpg1252\cocoartf2822
\cocoatextscaling0\cocoaplatform0{\fonttbl\f0\fswiss\fcharset0 Helvetica;}
{\colortbl;\red255\green255\blue255;}
{\*\expandedcolortbl;;}
\paperw11900\paperh16840\margl1440\margr1440\vieww11520\viewh8400\viewkind0
\pard\tx720\tx1440\tx2160\tx2880\tx3600\tx4320\tx5040\tx5760\tx6480\tx7200\tx7920\tx8640\pardirnatural\partightenfactor0

\f0\fs24 \cf0 import sys, json\
from kafka import KafkaProducer\
\
def produce_kafka(jsonl_file, topic, bootstrap_servers="localhost:9092"):\
    producer = KafkaProducer(\
        bootstrap_servers=bootstrap_servers,\
        value_serializer=lambda v: json.dumps(v).encode("utf-8"),\
    )\
    with open(jsonl_file) as f:\
        for line in f:\
            msg = json.loads(line)\
            producer.send(topic, msg)\
    producer.flush()\
    print("Messages sent to Kafka topic", topic)\
\
if __name__ == "__main__":\
    if len(sys.argv) < 4:\
        print("Usage: python producer_kafka.py messages.jsonl topic bootstrap_servers")\
        sys.exit(1)\
    produce_kafka(sys.argv[1], sys.argv[2], sys.argv[3])}