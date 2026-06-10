from scapy.all import sniff, conf, L3RawSocket
try:
    conf.use_pcap = False
    conf.L3socket = L3RawSocket
    print("Trying sniff with L3RawSocket")
    sniff(count=1, timeout=2)
    print("Success")
except Exception as e:
    print(f"Error: {e}")
