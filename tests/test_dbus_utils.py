import asyncio
import os
import unittest

from dbus_fast.aio import MessageBus
from dbus_fast.constants import BusType

import dbus_utils
from fakes import wait_until

NAME = f"com.mkmorse.pyble.Test{os.getpid()}"


@unittest.skipUnless(
    os.environ.get("DBUS_SESSION_BUS_ADDRESS"), "needs a D-Bus session bus"
)
class TestWatchNameOwner(unittest.IsolatedAsyncioTestCase):
    async def test_reports_the_name_starting_and_stopping(self):
        changes = []
        watch = await dbus_utils.watch_name_owner(
            NAME, lambda old, new: changes.append((old, new)), BusType.SESSION
        )
        self.addCleanup(watch.disconnect)

        owner = await MessageBus(bus_type=BusType.SESSION).connect()
        await owner.request_name(NAME)
        await wait_until(lambda: changes == [("", owner.unique_name)])
        owner.disconnect()
        await owner.wait_for_disconnect()
        await wait_until(lambda: len(changes) == 2)
        self.assertEqual(changes[1], (owner.unique_name, ""))

    async def test_ignores_other_names(self):
        changes = []
        watch = await dbus_utils.watch_name_owner(
            NAME, lambda old, new: changes.append((old, new)), BusType.SESSION
        )
        self.addCleanup(watch.disconnect)

        other = await MessageBus(bus_type=BusType.SESSION).connect()
        self.addCleanup(other.disconnect)
        await other.request_name(NAME + ".Other")
        await asyncio.sleep(0.1)
        self.assertEqual(changes, [])


if __name__ == "__main__":
    unittest.main()
