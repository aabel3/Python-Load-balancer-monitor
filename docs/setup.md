# Setup

## 1. Check the requirements

```bash
python3 --version
which ping
```

Python should be 3.6 or newer. If `ping` is missing, install it:

```bash
# Debian / Ubuntu
sudo apt install iputils-ping -y
```

## 2. Get the code

```bash
git clone https://github.com/aabel3/Python-Load-Balancer-Monitor.git
cd Python-Load-Balancer-Monitor
chmod +x scripts/load_balancer_monitor.py
```

## 3. Choose the nodes to monitor

Open [`scripts/load_balancer_monitor.py`](../scripts/load_balancer_monitor.py) and edit the `__main__` block at the bottom:

```python
master = Node("1.1.1.1")
monitor = LoadBalancerMonitor("1.1.1.0", 24, master)

monitor.addSlave(Node("127.0.0.1"))
monitor.addSlave(Node("10.4.45.100"))
```

## 4. Run it

```bash
./scripts/load_balancer_monitor.py
```

## 5. Run the tests

```bash
python3 -m unittest discover -s tests -v
```
