import asyncio

from aiogram.fsm.storage.base import StorageKey

from sqlite_fsm_storage import SQLiteStorage


def test_fsm_state_and_data_survive_storage_recreation(tmp_path):
    async def scenario():
        database = tmp_path / "bot.sqlite3"
        key = StorageKey(bot_id=10, chat_id=20, user_id=30)

        first = SQLiteStorage(str(database))
        await first.set_state(key, "ReportForm:waiting_description")
        await first.set_data(
            key,
            {
                "category": "گزارش شهری",
                "latitude": 34.30,
                "photo_file_ids": ["photo-1", "photo-2"],
                "anonymous": False,
            },
        )
        await first.close()

        # A fresh storage instance simulates a process restart.
        second = SQLiteStorage(str(database))
        assert await second.get_state(key) == "ReportForm:waiting_description"
        assert await second.get_data(key) == {
            "category": "گزارش شهری",
            "latitude": 34.30,
            "photo_file_ids": ["photo-1", "photo-2"],
            "anonymous": False,
        }
        await second.close()

    asyncio.run(scenario())


def test_fsm_keys_are_isolated(tmp_path):
    async def scenario():
        storage = SQLiteStorage(str(tmp_path / "bot.sqlite3"))
        first = StorageKey(bot_id=10, chat_id=20, user_id=30)
        second = StorageKey(bot_id=10, chat_id=20, user_id=31)

        await storage.set_state(first, "ReportForm:waiting_description")
        await storage.set_data(first, {"category": "گزارش شهری"})

        assert await storage.get_state(second) is None
        assert await storage.get_data(second) == {}
        await storage.close()

    asyncio.run(scenario())
