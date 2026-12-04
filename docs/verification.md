# Verification

## Run the suite

```bash
python3 -m unittest discover -s tests -v
```

The 17 tests mock `ping`, so they need no network and run in milliseconds.

## Test cases

| Area | Case | Expected |
|---|---|---|
| `canExist` | `1.1.1.1`, `127.0.0.1`, `10.4.45.100`, `192.168.1.254` | valid |
| `canExist` | `1.1.1`, `1.1.1.1.1`, empty string, `1` | invalid (wrong octet count) |
| `canExist` | `a.b.c.d`, `1.1.1.x`, `1..1.1` | invalid (not numeric) |
| `canExist` | `0.1.1.1`, `1.1.1.0` | invalid (first or last octet is 0) |
| `canExist` | `1.1.1.255`, `256.1.1.1`, `1.-1.1.1` | invalid (out of range) |
| `isRunning` | `ping` exits 0 | `True`, called with `ping -W 2 -c 1 <ip>` |
| `isRunning` | `ping` exits 1 | `False` |
| `isRunning` | `ping` not installed | `False` and an error on stderr |
| `addSlave` | valid IP | added to `slaves` |
| `addSlave` | `999.1.1.1` | not added, prints `Error: Invalid IP address 999.1.1.1` |
| `removeSlave` | existing IP | removed |
| `removeSlave` | unknown IP | list unchanged |
| `getStatus` | all nodes answer | `Master: ONLINE`, `Slaves: 2 ONLINE, 0 OFFLINE` |
| `getStatus` | one slave does not answer | `Slaves: 1 ONLINE, 1 OFFLINE` |
| `getStatus` | master does not answer | `Master: OFFLINE` |
| `getStatus` | invalid master address | `Master: OFFLINE` |
| `getStatus` | master and two slaves | `Checking...` (one dot per node) |

## Manual run

```bash
./scripts/load_balancer_monitor.py
```

Expected with the default settings and a working network:

```
Checking.....

Load Balancer Status
====================
Master: ONLINE
Slaves: 3 ONLINE, 1 OFFLINE
```

- [ ] `Master` is ONLINE (needs internet access to `1.1.1.1`)
- [ ] The three loopback slaves are ONLINE
- [ ] `10.4.45.100` is OFFLINE
- [ ] Unplug the network and rerun: `Master` becomes OFFLINE
