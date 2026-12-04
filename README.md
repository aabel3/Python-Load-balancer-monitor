# Python Load Balancer Monitor

A small, dependency-free **Python 3** tool that models a **load balancer** with one **master** node and a list of **slave** nodes, validates each node's **IPv4 address**, checks reachability with **ping**, and prints a short **status report**. It uses classes, input validation, safe subprocess calls and a **unit test suite** that runs without a network.

![Language](https://img.shields.io/badge/Language-Python%203-3776AB)
![Tests](https://img.shields.io/badge/Tests-unittest-2E7D32)
![Platform](https://img.shields.io/badge/Platform-Linux-FCC624)

**Last updated:** December 3, 2026

---

## 📚 Project Objectives

- Model a load balancer with a `LoadBalancerMonitor` class and a `Node` class
- Validate IPv4 addresses before they are added or pinged
- Check node health with a single `ping` per node and report ONLINE or OFFLINE counts
- Call system commands safely from Python (no shell, bounded timeout)
- Cover the logic with unit tests that mock `ping`, so they run anywhere

---

## 🗺️ Architecture

[![Monitor, node and status report](docs/images/architecture.svg)](docs/images/architecture.svg)

---

## 📂 Repository Layout

```
Python-Load-Balancer-Monitor/
├── README.md
├── .gitignore
├── docs/
│   ├── images/architecture.svg
│   ├── architecture.md             # classes, methods and design notes
│   ├── setup.md
│   ├── verification.md             # test cases and expected results
│   └── troubleshooting.md
├── scripts/
│   └── load_balancer_monitor.py    # the monitor
└── tests/
    └── test_load_balancer_monitor.py
```

---

## 🧰 Requirements

- Linux (or any system with a `ping` that supports `-c` and `-W`)
- Python 3.6 or newer (f-strings are used)
- No third-party packages

---

## ⚙️ Setup

```bash
git clone https://github.com/aabel3/Python-Load-Balancer-Monitor.git
cd Python-Load-Balancer-Monitor
chmod +x scripts/load_balancer_monitor.py
```

More detail is in [docs/setup.md](docs/setup.md).

---

## 🖥️ Configuration

The monitor is configured in the `__main__` block at the bottom of [`scripts/load_balancer_monitor.py`](scripts/load_balancer_monitor.py):

| Setting | Default | Meaning |
|---|---|---|
| `master` | `Node("1.1.1.1")` | the master node (a public DNS server, usually reachable) |
| `LoadBalancerMonitor(networkAddress, bitmask, master)` | `"1.1.1.0"`, `24` | network the balancer serves (stored for reference) |
| `addSlave(Node(ip))` | `127.0.0.1`, `127.0.0.2`, `127.0.0.3`, `10.4.45.100` | slave nodes; three loopback addresses (ONLINE) and one unreachable (OFFLINE) |

Edit those lines to monitor your own servers.

---

## ✅ Usage & Verification

```bash
./scripts/load_balancer_monitor.py
```

With a working network the output is:

```
Checking.....

Load Balancer Status
====================
Master: ONLINE
Slaves: 3 ONLINE, 1 OFFLINE
```

One dot is printed per node checked (the master plus each slave). Run the unit tests:

```bash
python3 -m unittest discover -s tests -v
```

```
Ran 17 tests in 0.002s

OK
```

The test cases are described in [docs/verification.md](docs/verification.md).

---

## 🔍 How It Works

1. `Node.canExist()` accepts four dot-separated numbers. The first and last must not be `0` and every octet must be 0 to 254.
2. `LoadBalancerMonitor.addSlave()` adds a node only if `canExist()` passes, otherwise it prints `Error: Invalid IP address <ip>`.
3. `Node.isRunning()` runs `ping -W 2 -c 1 <ip>` (one packet, two second timeout) and returns `True` when the exit status is `0`.
4. `getStatus()` checks the master (only if its address is valid), then every slave, printing a dot for each.
5. It then prints the master state and the number of slaves ONLINE and OFFLINE.

---

## 🔐 Security Notes

- `ping` is called with an argument list, not a shell string, so a bad address cannot inject a command.
- The master address is validated before it is pinged, and slave addresses are validated when they are added.
- ICMP may be blocked by firewalls, so "OFFLINE" means "did not answer ping", not necessarily "down".
- Only monitor hosts you own or are allowed to test.

---

## 📖 References

- [Python `subprocess` module](https://docs.python.org/3/library/subprocess.html)
- [Python `unittest` module](https://docs.python.org/3/library/unittest.html)
- [`ping` manual](https://man7.org/linux/man-pages/man8/ping.8.html)
