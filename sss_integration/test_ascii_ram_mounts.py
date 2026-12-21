import unittest

from .ascii_head_screen import ram_only


class RamMounts(unittest.TestCase):
    def test_aliases(self):
        root = "32 1 8:0 / / ro - ext4 /dev/sda rw\n"
        tmp = "33 32 0:33 / /tmp rw - tmpfs tmpfs rw\n"
        alias = "34 32 8:0 /home /home rw - ext4 /dev/sda rw\n"
        self.assertTrue(ram_only(root + tmp))
        self.assertFalse(ram_only(root + tmp + alias))
        self.assertFalse(ram_only(root))
        self.assertFalse(ram_only(root.replace("ro", "rw") + tmp))
        self.assertFalse(ram_only(tmp))
