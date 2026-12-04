# Troubleshooting

## Every node shows OFFLINE

- Run `ping -c 1 127.0.0.1` yourself. If it says `command not found`, install it with `sudo apt install iputils-ping`. The script also prints `Error: the ping command is not installed` to stderr in that case.
- In a container or a locked-down VM, ICMP may be blocked and `ping` may need extra permissions.

## Master is OFFLINE but the internet works

The default master is `1.1.1.1`. Some networks and firewalls block ICMP to public addresses. Point the master at a host you can ping, for example your gateway.

## `Error: Invalid IP address ...`

The address failed `canExist()`: it needs four numeric octets, the first and last must not be `0`, and each octet must be 0 to 254. Note that `.255` (broadcast) and `.0` (network) endings are rejected on purpose.

## `Permission denied` when running the script

```bash
chmod +x scripts/load_balancer_monitor.py
```

or run it with `python3 scripts/load_balancer_monitor.py`.

## `ModuleNotFoundError` when running the tests

Run the tests from the repository root so the `tests` folder is found:

```bash
cd Python-Load-Balancer-Monitor
python3 -m unittest discover -s tests -v
```

## The check is slow

Each unreachable node waits up to 2 seconds, one after another. Remove nodes you do not need, or lower the `-W` value in `isRunning()`.
