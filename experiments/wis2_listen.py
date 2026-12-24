"""WIS2 global broker dinle: cy-dom radar + synop bildirimlerini kaydet."""
import json, ssl, sys, time
import paho.mqtt.client as mqtt
OUT = "../data/logs/wis2_notifications.jsonl"
topics = ["cache/a/wis2/cy-dom/#", "origin/a/wis2/cy-dom/#"]
def on_connect(c, u, f, rc, props=None):
    print("connected", rc, flush=True)
    for t in topics: c.subscribe(t, qos=0)
def on_message(c, u, msg):
    with open(OUT, "a") as fh:
        fh.write(json.dumps({"topic": msg.topic, "payload": json.loads(msg.payload)}) + "\n")
    print(msg.topic, flush=True)
c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"cynowcast-{int(time.time())}")
c.username_pw_set("everyone", "everyone"); c.tls_set(cert_reqs=ssl.CERT_REQUIRED)
c.on_connect = on_connect; c.on_message = on_message
c.connect("globalbroker.meteo.fr", 8883, 60); c.loop_start(); time.sleep(float(sys.argv[1]) if len(sys.argv) > 1 else 720); c.loop_stop()
