import unittest
from unittest import mock

import update_sources


def named_source(name, domains):
    def source():
        return domains

    source.__name__ = name
    return source


def broken_source():
    raise OSError("offline")


class NewDomainsTest(unittest.TestCase):
    def test_normalizes_and_skips_known_domains(self):
        candidates = {"https://www.New-Casino.com/play", "known.com", "trailing.com."}
        self.assertEqual(
            update_sources.new_domains(candidates, {"known.com"}, set()),
            {"new-casino.com", "trailing.com"},
        )

    def test_rejects_ip_addresses_and_invalid_names(self):
        self.assertEqual(update_sources.new_domains({"1.2.3.4", "casinò.com", "name"}, set(), set()), set())

    def test_allowlist_protects_domain_and_its_parents(self):
        candidates = {"bbc.co.uk", "co.uk", "lotto.web.de", "web.de"}
        self.assertEqual(
            update_sources.new_domains(candidates, set(), {"bbc.co.uk", "web.de"}), {"lotto.web.de"}
        )


class CollectTest(unittest.TestCase):
    def collect(self, sources):
        with mock.patch.object(update_sources, "MINIMUM_DOMAINS", sources):
            return update_sources.collect(set(), set())

    def test_broken_source_does_not_stop_the_others(self):
        added, failures = self.collect({broken_source: 1, named_source("good", {"a.com"}): 1})
        self.assertEqual(added, {"a.com"})
        self.assertEqual(len(failures), 1)

    def test_skips_source_with_too_few_or_too_many_domains(self):
        flood = {f"casino{i}.com" for i in range(update_sources.MAX_NEW_PER_SOURCE + 1)}
        added, failures = self.collect({named_source("short", {"a.com"}): 2, named_source("flood", flood): 1})
        self.assertEqual(added, set())
        self.assertEqual(len(failures), 2)


if __name__ == "__main__":
    unittest.main()
