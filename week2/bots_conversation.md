# bots_conversation.py - Let's explain a bit more

This Python script simulates a conversation between two AI models using OpenAI-compatible APIs.
One model is configured to be argumentative, while the other is polite and agreeable.  

This structure can be used to reflect a longer conversation history:  

```json
[
    {"role": "system", "content": "system message here"},
    {"role": "user", "content": "first user prompt here"},
    {"role": "assistant", "content": "the assistant's response"},
    {"role": "user", "content": "the new user prompt"},
]
```

> **NOTE:**  
> Highlights information that users should take into account, even when skimming.
>
> The OpenAI chat format uses a specific convention:  
> - **"system"** - Instructions that define the AI's behavior (appears only once at the beginning)  
> - **"user"** - Messages that come FROM others TO the AI model  
> - **"assistant"** - Messages that are FROM the AI model itself (its own previous responses)  
>
> And we can use this approach to engage in a longer interaction with history.


## Example Conversation Flow (with JSON Updates)

Let's see in details how the JSON message changes during the first iterations.  

### Initial JSON State (Before Any Messages Are Sent)
```json
[]
```
#### Step 1: Initial Messages

- Bot1-Argumentative: *"Hi there"*
- Bot2-Polite: *"Hi"*

JSON After Initial Messages:

```json
[
  {"role": "assistant", "content": "Hi there"},
  {"role": "user", "content": "Hi"}
]
```

#### Step 2: First Iteration

Script Calls the IONOS API for Bot1-Argumentative Response

Bot1-Argumentative: *"I bet you don't know anything about science."*

JSON After First API Call:

```json
[
  {"role": "assistant", "content": "Hi there"},
  {"role": "user", "content": "Hi"},
  {"role": "user", "content": "I bet you don't know anything about science."}
]
```

Script Calls the Google API for Bot2-Polite Response

Bot2-Polite: *"I'm sure we can find some common ground!"*

JSON After Second API Call:

```json
[
  {"role": "assistant", "content": "Hi there"},
  {"role": "user", "content": "Hi"},
  {"role": "user", "content": "I bet you don't know anything about science."},
  {"role": "assistant", "content": "I'm sure we can find some common ground!"}
]
```

#### Step 3: Second Iteration

Script Calls the IONOS API for Bot1-Argumentative Response

Bot1-Argumentative: *"Common ground? That's just avoiding the truth."*

JSON After Third API Call:

```json
[
  {"role": "assistant", "content": "Hi there"},
  {"role": "user", "content": "Hi"},
  {"role": "user", "content": "I bet you don't know anything about science."},
  {"role": "assistant", "content": "I'm sure we can find some common ground!"},
  {"role": "user", "content": "Common ground? That's just avoiding the truth."}
]
```

Script Calls the Google API for Bot2-Polite Response

Bot2-Polite: "I believe we can understand each other better if we stay calm."

JSON After Fourth API Call:

```json
[
  {"role": "assistant", "content": "Hi there"},
  {"role": "user", "content": "Hi"},
  {"role": "user", "content": "I bet you don't know anything about science."},
  {"role": "assistant", "content": "I'm sure we can find some common ground!"},
  {"role": "user", "content": "Common ground? That's just avoiding the truth."},
  {"role": "assistant", "content": "I believe we can understand each other better if we stay calm."}
]
```

This pattern continues for the remaining conversation rounds, progressively building the JSON message history with each bot's response. The chat iterates 5 times (as per `repeatfor` variable).  