"""An undated, household-wide preference with no access to the execution path."""
import asyncio
import re

from homeassistant.helpers.storage import Store

from .const import DOMAIN
from .engine.flexible import valid_finishes

STORE_KEY = DOMAIN + ".usual"
ROOM_ID = re.compile(r"room_[0-9a-f]{20}")
MAX_ROOMS = 40  # Same bound as enabled rooms in House setup.
MAX_REVISION = 2**53 - 1  # Round-trip exactly through the browser.
MEALS = ("family", "hosting", "away", "none")
DAYTIME = ("inherit", "all", "usual")
OVERNIGHT = ("inherit", "off", "early", "standard", "late")


def valid_record(value):
    """Allow only stable room IDs and choices. Resolve their availability on use."""
    if (type(value) is not dict or set(value) != {"revision", "pattern"}
            or type(value["revision"]) is not int or not 0 <= value["revision"] <= MAX_REVISION):
        return False
    pattern = value["pattern"]
    if pattern is None:
        return True
    if (type(pattern) is not dict or set(pattern) - {"dinner"} != {"schema_version", "home", "meals", "rooms"}
            or ("dinner" in pattern and not valid_finishes(pattern["dinner"]))
            or type(pattern["schema_version"]) is not int or pattern["schema_version"] != 1
            or pattern["home"] != "home"):
        return False
    meals, rooms = pattern["meals"], pattern["rooms"]
    if (type(meals) is not dict or set(meals) != {"evening", "daytime"}
            or any(choice not in MEALS for choice in meals.values())
            or type(rooms) is not dict or len(rooms) > MAX_ROOMS):
        return False
    return all(
        type(key) is str and ROOM_ID.fullmatch(key)
        and type(room) is dict and set(room) == {"overnight", "nap", "hvac", "fans"}
        and type(room["nap"]) is bool and room["overnight"] in OVERNIGHT
        and room["hvac"] in DAYTIME and room["fans"] in DAYTIME
        for key, room in rooms.items()
    )


class UsualShabbat:
    """Serialize revisions independently from house settings and dated schedules."""

    def __init__(self, hass):
        self.hass = hass
        self.lock = asyncio.Lock()
        self.store = Store(hass, 1, STORE_KEY, private=True, atomic_writes=True)

    async def _read(self):
        # A fresh Store ignores pending writes on the writer. HA can log a failed
        # write without raising it, so verify the committed data before replying.
        saved = await Store(self.hass, 1, STORE_KEY).async_load()
        if saved is None:
            return {"revision": 0, "pattern": None}
        if not valid_record(saved) or saved["revision"] == 0:
            raise ValueError("storage_failed")
        return saved

    async def read(self):
        async with self.lock:
            return await self._read()

    async def replace(self, value):
        """Return None on a conflict. Deletions retain the incremented revision."""
        async with self.lock:
            current = await self._read()
            if value["revision"] != current["revision"]:
                return None
            saved = {"revision": current["revision"] + 1, "pattern": value["pattern"]}
            await self.store.async_save(saved)
            if await self._read() != saved:
                raise ValueError("storage_failed")
            return saved
