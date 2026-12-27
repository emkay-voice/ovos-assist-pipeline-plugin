# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-assist-pipeline-plugin/main/icon.png' card_color='#18BCF2' width='50' height='50' style='vertical-align:bottom'/> ovos-assist-pipeline-plugin

An [OpenVoiceOS](https://openvoiceos.org) intent pipeline plugin: what
[Home Assistant](https://www.home-assistant.io)'s Assist recognizes goes to
Home Assistant.

"Turn on the light in the kitchen", "what's the temperature in the bedroom",
"close the blinds": Home Assistant already understands these, with its own
sentences, its areas and devices, in its users' languages. This plugin lets
OVOS hand them over, and keeps everything else for OVOS.

An ordinary OVOS plugin: it works on any OpenVoiceOS – ovos-installer,
raspOVOS, a Mark II, [Emkay](https://emkay.ai) …

## How it decides

It is a stage in OVOS' intent pipeline. Put it after OVOS' sure matches and
before common query, persona and fallback:

```json
{
  "intents": {
    "pipeline": ["converse", "stop", "ocp_high", "padatious_high", "adapt_high",
                 "ovos-assist-pipeline-plugin",
                 "common_qa", "ovos-persona-pipeline-plugin-high", "...", "fallback_low"]
  }
}
```

For each utterance it asks Home Assistant whether its own sentence matching
(the built-in conversation agent) **recognizes** it. That only recognizes and
does nothing. Only then does the plugin take the utterance, and Home
Assistant carries it out and gives the answer, which OVOS speaks. Anything
Home Assistant doesn't recognize goes on down the pipeline as before. So a
question to a solver never ends up switching lights, and "turn on the light"
never ends up with a chatbot.

Home Assistant knows which device asked, so "turn on the light" means the
light in the room the device is in.

## Home Assistant as the brain

The same package has a second stage, **`ovos-assist-pipeline-plugin-brain`**,
for an OVOS whose brain is Home Assistant: last in the pipeline, it gives
every sentence the stages before it didn't take to Home Assistant's Assist –
the assistant chosen there, an LLM too. When Assist asks back (*"which
light?"*), the device listens again and the answer goes on in the same
conversation.

```json
{
  "intents": {
    "pipeline": ["ovos-stop-pipeline-plugin-high", "ovos-converse-pipeline-plugin",
                 "ovos-padatious-pipeline-plugin-high", "ovos-adapt-pipeline-plugin-high",
                 "ovos-assist-pipeline-plugin-brain"]
  }
}
```

So a device keeps its own skills – a screensaver, the house's buttons, the
clock – and Home Assistant answers the rest. Emkay, for example, does this when a device is
a *Display* with Home Assistant as its brain.

## What it needs

The plugin only sends bus messages. The device's **link to Home Assistant**
does the talking:

- in [Emkay](https://emkay.ai), for example, its page when it is connected to Home Assistant
- [ovos-PHAL-plugin-esphome](https://github.com/emkay-voice/ovos-PHAL-plugin-esphome), when the device is an ESPHome device in Home Assistant that may perform actions
- on an ordinary OVOS, [ovos-phal-plugin-ha-link](https://github.com/emkay-voice/ovos-phal-plugin-ha-link)

So there is no address or token to set here. Without a link, the plugin
steps aside and the pipeline runs as if it wasn't there.

| Bus message | |
|---|---|
| `ovos.assist.available` | the link says it is there (`{"available": true}`), also as the answer to `ovos.assist.ping` |
| `ovos.assist.recognize` → `.response` | `{utterance, lang}` → `{match, intent}` |
| `ovos.assist.process` → `.response` | `{utterance, lang, agent?, conversation_id?}` → `{speech, response_type, conversation_id?, continue?}` |

Another link can answer the same messages.

## Install

```bash
pip install --pre ovos-assist-pipeline-plugin
```

and add `ovos-assist-pipeline-plugin` to `intents.pipeline` as above.

## Without the control panel

The settings are in `~/.config/mycroft/mycroft.conf`, under `intents` → `ovos-assist-pipeline-plugin`:

| Setting | Default | What it does |
|---|---|---|
| `recognize_timeout` | `2` | Seconds to wait for Home Assistant per utterance |
| `process_timeout` | `10` | Seconds to wait for its answer |

For example, a slow Home Assistant:

```json
{
  "intents": {
    "ovos-assist-pipeline-plugin": {
      "recognize_timeout": 4
    }
  }
}
```

If `mycroft.conf` already has a `intents` part, put the plugin's part inside it. Restart OpenVoiceOS
afterwards.

Home Assistant as the brain has its own part, under `intents` → `ovos-assist-pipeline-plugin-brain`: `agent`
(`""`), an assistant's agent (`conversation.home_assistant` …) instead of the one chosen in Home Assistant, and
`process_timeout` (`20`).

## Good to know

- Recognizing is Home Assistant's sentence matching only. It tells whether
  Home Assistant understands the sentence, not whether the thing exists:
  "what's the temperature in the kitchen" is taken even if the kitchen has
  no thermometer, and then Home Assistant says it couldn't do it.
- It uses Home Assistant's built-in agent (`conversation.home_assistant`), the
  one that recognized the sentence, even if your Assist pipeline has an LLM.

## Questions and ideas

Ask, share an idea or show what you made in [Emkay's discussions](https://github.com/orgs/emkay-voice/discussions) – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-assist-pipeline-plugin/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.

The icon is Home Assistant's Assist, from [Home Assistant's brands](https://github.com/home-assistant/brands);
Home Assistant is a project of the Open Home Foundation.
