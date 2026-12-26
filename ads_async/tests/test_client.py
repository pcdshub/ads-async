import asyncio

import pytest

from .. import exceptions
from ..asyncio.client import _BlockingRequest


class Owner:
    """Sends nothing, and answers when it is told to."""

    def __init__(self, answer=None):
        self.answer = answer

    async def send(self, request, *, response_handler):
        if self.answer is not None:
            await response_handler("header", self.answer)


async def blocking_request(owner, disconnected=False, timeout=2.0):
    error_event = asyncio.Event()
    if disconnected:
        error_event.set()
    async with _BlockingRequest(owner, "request", error_event) as request:
        response = await request.wait(timeout=timeout)
    await asyncio.sleep(0)
    assert asyncio.all_tasks() == {asyncio.current_task()}
    return response


def test_blocking_request_response():
    assert asyncio.run(blocking_request(Owner("response"))) == "response"


def test_blocking_request_timeout():
    with pytest.raises(TimeoutError):
        asyncio.run(blocking_request(Owner(), timeout=0.01))


def test_blocking_request_disconnected():
    with pytest.raises(exceptions.DisconnectedError):
        asyncio.run(blocking_request(Owner(), disconnected=True))
