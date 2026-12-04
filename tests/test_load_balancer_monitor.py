#!/usr/bin/env python3
# test_load_balancer_monitor.py
# Unit tests for load_balancer_monitor.py. ping is mocked, so no network is needed.
#
# Usage: python3 -m unittest discover -s tests -v
#
# Written by: Avraham Abel

import io
import os
import sys
import unittest
from contextlib import redirect_stdout, redirect_stderr
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from load_balancer_monitor import Node, LoadBalancerMonitor  # noqa: E402


class TestCanExist(unittest.TestCase):
    def test_valid_addresses(self):
        for ip in ["1.1.1.1", "127.0.0.1", "10.4.45.100", "192.168.1.254"]:
            self.assertTrue(Node(ip).canExist(), ip)

    def test_wrong_number_of_octets(self):
        for ip in ["1.1.1", "1.1.1.1.1", "", "1"]:
            self.assertFalse(Node(ip).canExist(), ip)

    def test_non_numeric(self):
        for ip in ["a.b.c.d", "1.1.1.x", "1..1.1"]:
            self.assertFalse(Node(ip).canExist(), ip)

    def test_first_or_last_octet_zero(self):
        self.assertFalse(Node("0.1.1.1").canExist())
        self.assertFalse(Node("1.1.1.0").canExist())

    def test_octet_out_of_range(self):
        for ip in ["1.1.1.255", "256.1.1.1", "1.-1.1.1"]:
            self.assertFalse(Node(ip).canExist(), ip)


class TestIsRunning(unittest.TestCase):
    @mock.patch("load_balancer_monitor.subprocess.run")
    def test_reachable(self, run):
        run.return_value.returncode = 0
        self.assertTrue(Node("127.0.0.1").isRunning())
        self.assertEqual(run.call_args[0][0],
                         ["ping", "-W", "2", "-c", "1", "127.0.0.1"])

    @mock.patch("load_balancer_monitor.subprocess.run")
    def test_unreachable(self, run):
        run.return_value.returncode = 1
        self.assertFalse(Node("10.4.45.100").isRunning())

    @mock.patch("load_balancer_monitor.subprocess.run", side_effect=FileNotFoundError)
    def test_ping_missing(self, run):
        err = io.StringIO()
        with redirect_stderr(err):
            self.assertFalse(Node("127.0.0.1").isRunning())
        self.assertIn("ping", err.getvalue())


class TestSlaves(unittest.TestCase):
    def setUp(self):
        self.monitor = LoadBalancerMonitor("1.1.1.0", 24, Node("1.1.1.1"))

    def test_add_valid_slave(self):
        self.monitor.addSlave(Node("127.0.0.1"))
        self.assertEqual([s.ip for s in self.monitor.slaves], ["127.0.0.1"])

    def test_add_invalid_slave_prints_error(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.monitor.addSlave(Node("999.1.1.1"))
        self.assertEqual(self.monitor.slaves, [])
        self.assertIn("Error: Invalid IP address 999.1.1.1", out.getvalue())

    def test_remove_slave_by_ip(self):
        self.monitor.addSlave(Node("127.0.0.1"))
        self.monitor.addSlave(Node("127.0.0.2"))
        self.monitor.removeSlave(Node("127.0.0.1"))
        self.assertEqual([s.ip for s in self.monitor.slaves], ["127.0.0.2"])

    def test_remove_unknown_slave_changes_nothing(self):
        self.monitor.addSlave(Node("127.0.0.1"))
        self.monitor.removeSlave(Node("10.0.0.9"))
        self.assertEqual(len(self.monitor.slaves), 1)


class TestGetStatus(unittest.TestCase):
    def report(self, master_ip, slave_ips, online_ips):
        monitor = LoadBalancerMonitor("1.1.1.0", 24, Node(master_ip))
        for ip in slave_ips:
            monitor.addSlave(Node(ip))
        out = io.StringIO()
        with mock.patch.object(Node, "isRunning",
                               lambda self: self.ip in online_ips), redirect_stdout(out):
            monitor.getStatus()
        return out.getvalue()

    def test_all_online(self):
        text = self.report("1.1.1.1", ["127.0.0.1", "127.0.0.2"],
                           {"1.1.1.1", "127.0.0.1", "127.0.0.2"})
        self.assertIn("Master: ONLINE", text)
        self.assertIn("Slaves: 2 ONLINE, 0 OFFLINE", text)

    def test_mixed(self):
        text = self.report("1.1.1.1", ["127.0.0.1", "10.4.45.100"],
                           {"1.1.1.1", "127.0.0.1"})
        self.assertIn("Master: ONLINE", text)
        self.assertIn("Slaves: 1 ONLINE, 1 OFFLINE", text)

    def test_master_down(self):
        text = self.report("1.1.1.1", ["127.0.0.1"], {"127.0.0.1"})
        self.assertIn("Master: OFFLINE", text)

    def test_invalid_master_is_offline_and_never_pinged(self):
        text = self.report("300.1.1.1", [], {"300.1.1.1"})
        self.assertIn("Master: OFFLINE", text)

    def test_progress_dots(self):
        text = self.report("1.1.1.1", ["127.0.0.1", "127.0.0.2"], set())
        # One dot for the master plus one per slave
        self.assertEqual(text.split("\n")[0], "Checking...")


if __name__ == "__main__":
    unittest.main()
