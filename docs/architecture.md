# Architecture

![Monitor, node and status report](images/architecture.svg)

## Classes

### `Node`

Represents one server (the master or a slave).

| Member | Purpose |
|---|---|
| `ip` | the IPv4 address as a string |
| `canExist()` | `True` if the address has four numeric octets, the first and last are not `0`, and every octet is 0 to 254 |
| `isRunning()` | `True` if one `ping` (`-c 1`, `-W 2`) succeeds |

### `LoadBalancerMonitor`

Tracks the master and the slave list.

| Member | Purpose |
|---|---|
| `networkAddress`, `bitmask` | the network the balancer serves. They are stored but not used for checks |
| `master` | the master `Node` |
| `slaves` | list of valid slave `Node` objects |
| `addSlave(node)` | adds the node if `canExist()` passes, otherwise prints an error |
| `removeSlave(node)` | removes every slave with the same IP |
| `getStatus()` | pings the master and all slaves and prints the report |

## Design notes

- **Validation first.** Invalid slaves are rejected when added. An invalid master is reported OFFLINE and never pinged.
- **No shell.** `ping` runs from an argument list with `subprocess.run`, so the address is never parsed by a shell.
- **Bounded time.** Each check sends one packet and waits at most 2 seconds.
- **Missing `ping`.** If the command is not installed, `isRunning()` prints an error to stderr and returns `False`, so the cause is visible instead of silently reporting every node OFFLINE.
- **Loopback slaves.** `127.0.0.1` to `127.0.0.3` all answer on Linux, which makes the demo deterministic without any other host.
- **Not checked.** Slaves are not required to be inside `networkAddress/bitmask`, so the loopback demo works.

## Limits

- ICMP only: a host that blocks ping is reported OFFLINE even if its service is up.
- Checks run one after another, so many unreachable nodes add 2 seconds each.
- The node list is edited in code, not read from a file or command-line arguments.
