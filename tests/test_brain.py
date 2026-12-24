"""Home Assistant as the brain: the last stage, with a link that answers like Home Assistant."""
import time

from ovos_bus_client.message import Message
from ovos_utils.fakebus import FakeBus

from ovos_assist_pipeline import BRAIN, AssistBrainPipeline, AssistPipeline


def link(bus, answers):
    """A make-believe link: answers ovos.assist.process as Home Assistant would."""
    asked = []

    def process(m):
        asked.append(dict(m.data))
        bus.emit(m.response(answers.pop(0)))
    bus.on("ovos.assist.process", process)
    bus.on("ovos.assist.ping", lambda m: bus.emit(Message("ovos.assist.available", {"available": True})))
    return asked


def heard(bus, name):
    got = []
    bus.on(name, lambda m: got.append(m.data))
    return got


def wait(cond, seconds=2):
    end = time.monotonic() + seconds
    while time.monotonic() < end and not cond():
        time.sleep(0.02)
    return cond()


def test_takes_everything_and_keeps_the_conversation():
    bus = FakeBus()
    asked = link(bus, [{"speech": "Which light?", "conversation_id": "c1", "continue": True},
                       {"speech": "Done", "conversation_id": "c1", "continue": False}])
    said = heard(bus, "speak")
    brain = AssistBrainPipeline(bus=bus, config={})
    assert wait(lambda: brain.available)
    m = Message("recognizer_loop:utterance", {"utterances": ["turn on the light"]},
                {"session": {"session_id": "kitchen"}})
    match = brain.match(["turn on the light"], "en-us", m)
    assert match and match.match_type == BRAIN
    brain.handle(m.forward(BRAIN, match.match_data))
    assert wait(lambda: len(said) == 1)
    assert said[0]["utterance"] == "Which light?" and said[0]["expect_response"] is True
    brain.handle(m.forward(BRAIN, {"utterance": "the kitchen", "lang": "en-us"}))
    assert wait(lambda: len(said) == 2)
    assert asked[1]["conversation_id"] == "c1" and said[1]["expect_response"] is False


def test_steps_aside_without_home_assistant():
    bus = FakeBus()
    brain = AssistBrainPipeline(bus=bus, config={})
    assert brain.match(["hello"], "en-us", Message("x")) is None


def test_an_agent_of_its_own():
    bus = FakeBus()
    asked = link(bus, [{"speech": "Hi"}])
    brain = AssistBrainPipeline(bus=bus, config={"agent": "conversation.home_assistant"})
    wait(lambda: brain.available)
    brain.handle(Message(BRAIN, {"utterance": "hello", "lang": "en-us"}))
    assert asked[0]["agent"] == "conversation.home_assistant"


def test_the_recognizer_stage_is_still_there():
    assert AssistPipeline(bus=FakeBus(), config={}).available is False
