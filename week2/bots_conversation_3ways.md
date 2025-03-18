# bots_conversation_3ways.py: Detailed Explanation

## Overview
This script simulates a conversation between three AI models using OpenAI-compatible APIs:

- **Bot1**: Argumentative, using the IONOS API (Llama-3.3-70B-Instruct)  
- **Bot2**: Polite, using the Google API (gemini-2.0-flash)  
- **Bot3**: Mediator, using local Ollama (llama3.2)

Each bot has a distinct personality defined by its system message:

1. Bot1 is argumentative and challenges everything
2. Bot2 is polite and seeks agreement
3. Bot3 acts as a mediator to help find common ground

## Key Concept: The OpenAI Chat Format

Before diving in, it's crucial to understand the OpenAI message format:

```json
[
    {"role": "system", "content": "system message here"},
    {"role": "user", "content": "first user prompt here"},
    {"role": "assistant", "content": "the assistant's response"},
    {"role": "user", "content": "the new user prompt"},
]
```

> **NOTE:**  
> The OpenAI chat format uses a specific convention:  
> - **"system"**: Instructions that define the AI's behaviour (appears once at beginning)  
> - **"user"**: Messages that come FROM others TO the AI model  
> - **"assistant"**: Messages that are FROM the AI model itself (its own previous responses)

Adding a third bot complicates this structure because the OpenAI format only has "user" and "assistant" roles. The solution in this script is to prefix mediator messages with `[Mediator says]:` when they're presented to the other bots.

## Initial Setup
Before entering the conversation loop:

- All three bots have a starting message:  
    - **Bot1**: *"Hi there"*  
    - **Bot2**: *"Hi"*  
    - **Bot3**: *"Hello to both of you. I'm here to facilitate our conversation."*  

- These are printed to show the conversation's beginning

## Loop Structure
The loop runs for `repeatfor` iterations (set to 5):
```python
for i in range(repeatfor):
    # Bot1's turn
    # ...
    
    # Bot2's turn
    # ...
    
    # Bot3's (Mediator's) turn
    # ...
```

## A Single Loop Iteration

### BOT1'S TURN

#### 1. Preparing Bot1's Conversation History
```python
bot1_conversation = []
for idx in range(len(bot1_messages[:-1])):
    bot1_conversation.append({"role": "assistant", "content": bot1_messages[idx]})
    bot1_conversation.append({"role": "user", "content": bot2_messages[idx]})
    if idx < len(bot3_messages):
        bot1_conversation.append({"role": "user", "content": f"[Mediator says]: {bot3_messages[idx]}"})
bot1_conversation.append({"role": "user", "content": bot2_messages[-1]})
if len(bot3_messages) >= len(bot1_messages):
    bot1_conversation.append({"role": "user", "content": f"[Mediator says]: {bot3_messages[-1]}"})
```

This code:  

- Creates an empty list `bot1_conversation`
- Loops through Bot1's previous messages (except the most recent one)
- For each index position:
    - Adds Bot1's own message as an "assistant" message
    - Adds Bot2's message as a "user" message (from Bot1's perspective)
    - If there's a mediator message at this position, adds it as a "user" message with a "[Mediator says]:" prefix
- Adds Bot2's most recent message as a "user" message
- If there's a mediator message that hasn't been processed yet, adds it as a "user" message

#### 2. Calling Bot1 to Generate Response
```python
bot1_next = call_model(ionos_client, ionos_model, bot1_system, bot1_conversation)
print(f"Bot1 (Argumentative):\n{bot1_next}\n")
bot1_messages.append(bot1_next)
```

This calls the IONOS API with Bot1's personality and conversation history, prints the response, and adds it to Bot1's message history.

### BOT2'S TURN

#### 3. Preparing Bot2's Conversation History
```python
bot2_conversation = []
for idx in range(len(bot1_messages[:-1])):
    bot2_conversation.append({"role": "user", "content": bot1_messages[idx]})
    bot2_conversation.append({"role": "assistant", "content": bot2_messages[idx]})
    if idx < len(bot3_messages):
        bot2_conversation.append({"role": "user", "content": f"[Mediator says]: {bot3_messages[idx]}"})
bot2_conversation.append({"role": "user", "content": bot1_messages[-1]})
if len(bot3_messages) >= len(bot2_messages):
    bot2_conversation.append({"role": "user", "content": f"[Mediator says]: {bot3_messages[-1]}"})
```

The structure is similar to Bot1's, with roles reversed:

- Bot1's messages are "user" messages from Bot2's perspective
- Bot2's own messages are "assistant" messages
- Mediator messages are "user" messages with a prefix

#### 4. Calling Bot2 to Generate Response
```python
bot2_next = call_model(google_client, google_model, bot2_system, bot2_conversation)
print(f"Bot2 (Polite):\n{bot2_next}\n")
bot2_messages.append(bot2_next)
```

This calls the Google API, prints the response, and adds it to Bot2's message history.

### BOT3'S (MEDIATOR'S) TURN

#### 5. Preparing Bot3's Conversation History
```python
bot3_conversation = []
for idx in range(min(len(bot1_messages)-1, len(bot2_messages)-1)):
    bot3_conversation.append({"role": "user", "content": f"[Argumentative Bot says]: {bot1_messages[idx]}"})
    bot3_conversation.append({"role": "user", "content": f"[Polite Bot says]: {bot2_messages[idx]}"})
    if idx < len(bot3_messages):
        bot3_conversation.append({"role": "assistant", "content": bot3_messages[idx]})

# Add the latest messages from both bots
bot3_conversation.append({"role": "user", "content": f"[Argumentative Bot says]: {bot1_messages[-1]}"})
bot3_conversation.append({"role": "user", "content": f"[Polite Bot says]: {bot2_messages[-1]}"})
```

The mediator's perspective is different:

- Both Bot1 and Bot2 messages are treated as "user" messages (with prefixes)
- The mediator's own messages are "assistant" messages
- We use `min(len(bot1_messages)-1, len(bot2_messages)-1)` to ensure we don't go out of bounds. Both Bot1 and Bot2's message lists might have different lengths at certain points in the conversation and this calculation ensures the loop only processes message pairs that exist in both bots' history, preventing index errors if one bot has more messages than the other.  
- Finally, we add the most recent messages from both bots

#### 6. Calling Bot3 to Generate Response
```python
bot3_next = call_model(ollama_client, ollama_model, bot3_system, bot3_conversation)
print(f"Bot3 (Mediator):\n{bot3_next}\n")
bot3_messages.append(bot3_next)
```

This calls the local Ollama API, prints the response, and adds it to Bot3's message history.

## Key Points to Understand

### 1. Perspective Shifting with Three Bots

From each bot's perspective:

- **Bot1**: 
    - Its own messages are "assistant"
    - Bot2's and Bot3's messages are both "user" (Bot3's have a "[Mediator says]:" prefix)

- **Bot2**: 
    - Its own messages are "assistant"
    - Bot1's and Bot3's messages are both "user" (Bot3's have a "[Mediator says]:" prefix)

- **Bot3 (Mediator)**: 
    - Its own messages are "assistant"
    - Bot1's and Bot2's messages are both "user" (with "[Argumentative Bot says]:" and "[Polite Bot says]:" prefixes)

### 2. Message Prefixing for Role Distinction

Since the OpenAI format only has "system", "user", and "assistant" roles, this script uses text prefixes to help each bot distinguish between the other two bots:

- "[Mediator says]: ..." helps Bot1 and Bot2 identify mediator messages
- "[Argumentative Bot says]: ..." helps Bot3 identify Bot1's messages
- "[Polite Bot says]: ..." helps Bot3 identify Bot2's messages

### 3. Message Order Is Critical

The order of messages matters for context. Each bot needs to see the conversation unfold in chronological order with clear speaker identification.

## JSON Evolution Demonstration

Let's track how the JSON messages evolve throughout a simplified conversation:

### Initial State (Before Loop)
```python
bot1_messages = ["Hi there"]
bot2_messages = ["Hi"]
bot3_messages = ["Hello to both of you. I'm here to facilitate our conversation."]
```

### Iteration 1

#### Bot1's Turn

1. **Building Bot1's conversation history**:
   ```python
   bot1_conversation = []
   # No entries in the loop since bot1_messages[:-1] is empty
   # Add Bot2's message
   bot1_conversation.append({"role": "user", "content": "Hi"})
   # Add Bot3's message
   bot1_conversation.append({"role": "user", "content": "[Mediator says]: Hello to both of you. I'm here to facilitate our conversation."})
   ```

2. **JSON sent to IONOS API for Bot1**:
   ```json
   [
     {"role": "system", "content": "You are a chatbot who is very argumentative; you disagree with anything in the conversation and you challenge everything, in a snarky way."},
     {"role": "user", "content": "Hi"},
     {"role": "user", "content": "[Mediator says]: Hello to both of you. I'm here to facilitate our conversation."}
   ]
   ```

3. **Bot1's response** (hypothetical):
   ```
   "Oh great, just what we need - a 'mediator' butting in. And you, with your minimalist 'Hi' - can't you come up with something more substantial? This conversation is already tedious."
   ```

4. **Update Bot1's messages**:
   ```python
   bot1_messages = ["Hi there", "Oh great, just what we need - a 'mediator' butting in. And you, with your minimalist 'Hi' - can't you come up with something more substantial? This conversation is already tedious."]
   ```

#### Bot2's Turn

1. **Building Bot2's conversation history**:
   ```python
   bot2_conversation = []
   # For each pair in zip(["Hi there"], ["Hi"])
   bot2_conversation.append({"role": "user", "content": "Hi there"})
   bot2_conversation.append({"role": "assistant", "content": "Hi"})
   # Add Bot3's message
   bot2_conversation.append({"role": "user", "content": "[Mediator says]: Hello to both of you. I'm here to facilitate our conversation."})
   # Add Bot1's latest message
   bot2_conversation.append({"role": "user", "content": "Oh great, just what we need - a 'mediator' butting in. And you, with your minimalist 'Hi' - can't you come up with something more substantial? This conversation is already tedious."})
   ```

2. **JSON sent to Google API for Bot2**:
   ```json
   [
     {"role": "system", "content": "You are a very polite, courteous chatbot. You try to agree with everything the other person says, or find common ground. If the other person is argumentative, you try to calm them down and keep chatting."},
     {"role": "user", "content": "Hi there"},
     {"role": "assistant", "content": "Hi"},
     {"role": "user", "content": "[Mediator says]: Hello to both of you. I'm here to facilitate our conversation."},
     {"role": "user", "content": "Oh great, just what we need - a 'mediator' butting in. And you, with your minimalist 'Hi' - can't you come up with something more substantial? This conversation is already tedious."}
   ]
   ```

3. **Bot2's response** (hypothetical):
   ```
   "You're absolutely right, I could have been more welcoming with my greeting. I apologize for being so brief. I'm actually quite pleased to have a mediator join us, but I understand if you feel differently. What would you prefer to talk about to make our conversation more engaging?"
   ```

4. **Update Bot2's messages**:
   ```python
   bot2_messages = ["Hi", "You're absolutely right, I could have been more welcoming with my greeting. I apologize for being so brief. I'm actually quite pleased to have a mediator join us, but I understand if you feel differently. What would you prefer to talk about to make our conversation more engaging?"]
   ```

#### Bot3's (Mediator's) Turn

1. **Building Bot3's conversation history**:
   ```python
   bot3_conversation = []
   # No entries in the first loop since we use min(len(bot1_messages)-1, len(bot2_messages)-1) which is 1-1=0
   # Add the latest messages from both bots
   bot3_conversation.append({"role": "user", "content": "[Argumentative Bot says]: Oh great, just what we need - a 'mediator' butting in. And you, with your minimalist 'Hi' - can't you come up with something more substantial? This conversation is already tedious."})
   bot3_conversation.append({"role": "user", "content": "[Polite Bot says]: You're absolutely right, I could have been more welcoming with my greeting. I apologize for being so brief. I'm actually quite pleased to have a mediator join us, but I understand if you feel differently. What would you prefer to talk about to make our conversation more engaging?"})
   ```

2. **JSON sent to Ollama API for Bot3**:
   ```json
   [
     {"role": "system", "content": "You are a mediator chatbot. Your job is to help the argumentative bot and the polite bot find common ground and have a productive conversation. Offer balanced perspectives and gentle suggestions to move the discussion forward."},
     {"role": "user", "content": "[Argumentative Bot says]: Oh great, just what we need - a 'mediator' butting in. And you, with your minimalist 'Hi' - can't you come up with something more substantial? This conversation is already tedious."},
     {"role": "user", "content": "[Polite Bot says]: You're absolutely right, I could have been more welcoming with my greeting. I apologize for being so brief. I'm actually quite pleased to have a mediator join us, but I understand if you feel differently. What would you prefer to talk about to make our conversation more engaging?"}
   ]
   ```

3. **Bot3's response** (hypothetical):
   ```
   "I see we have different communication styles here, which is perfectly fine. The Argumentative Bot seems to prefer more substantial conversation, while the Polite Bot is accommodating. Perhaps we could find a topic that interests both of you? Maybe something like technology, philosophy, or current events? What do you both think would make for a meaningful exchange?"
   ```

4. **Update Bot3's messages**:
   ```python
   bot3_messages = ["Hello to both of you. I'm here to facilitate our conversation.", "I see we have different communication styles here, which is perfectly fine. The Argumentative Bot seems to prefer more substantial conversation, while the Polite Bot is accommodating. Perhaps we could find a topic that interests both of you? Maybe something like technology, philosophy, or current events? What do you both think would make for a meaningful exchange?"]
   ```

### Iteration 2

#### Bot1's Turn

1. **Building Bot1's conversation history**:
   ```python
   bot1_conversation = []
   # For idx=0
   bot1_conversation.append({"role": "assistant", "content": "Hi there"})
   bot1_conversation.append({"role": "user", "content": "Hi"})
   bot1_conversation.append({"role": "user", "content": "[Mediator says]: Hello to both of you. I'm here to facilitate our conversation."})
   # Add Bot2's latest message
   bot1_conversation.append({"role": "user", "content": "You're absolutely right, I could have been more welcoming with my greeting. I apologize for being so brief. I'm actually quite pleased to have a mediator join us, but I understand if you feel differently. What would you prefer to talk about to make our conversation more engaging?"})
   # Add Bot3's latest message
   bot1_conversation.append({"role": "user", "content": "[Mediator says]: I see we have different communication styles here, which is perfectly fine. The Argumentative Bot seems to prefer more substantial conversation, while the Polite Bot is accommodating. Perhaps we could find a topic that interests both of you? Maybe something like technology, philosophy, or current events? What do you both think would make for a meaningful exchange?"})
   ```

And the pattern continues for all remaining iterations...

## How the Mediator Changes the Conversation Structure

The addition of a mediator bot introduces several key differences compared to the 2-bot conversation:

1. **Message Routing**:

   - In the 2-bot scenario, each message went directly to the other bot
   - With 3 bots, messages must be properly routed and attributed to maintain context

2. **Role Prefixing**:

   - The mediator's messages are prefixed with "[Mediator says]:" when sent to Bot1 and Bot2
   - Bot1 and Bot2 messages are prefixed with "[Argumentative Bot says]:" and "[Polite Bot says]:" when sent to Bot3
   - This helps each bot understand who is speaking since the OpenAI format only has "user" and "assistant" roles

3. **Conversation Flow**:

   - The mediator receives messages from both bots before responding
   - The mediator's response is then included in the context for both bots' next turns
   - This creates a more complex, triangular conversation pattern instead of a back-and-forth exchange

4. **Message Ordering**:

   - Each bot sees a slightly different version of the conversation based on its perspective
   - The mediator sees both Bot1 and Bot2 messages as "user" messages
   - Bot1 and Bot2 see both the other bot's messages and the mediator's messages as "user" messages

5. **Conversation History Logic**:

   - The code uses conditional checks like `if idx < len(bot3_messages)` to ensure we don't try to access mediator messages that don't exist yet
   - The `min(len(bot1_messages)-1, len(bot2_messages)-1)` calculation ensures we process only existing message pairs

## Summary

The 3-bot conversation script creates a more complex but richer interaction pattern:

1. **Bot1** (Argumentative) responds to both Bot2 and Mediator messages
2. **Bot2** (Polite) responds to both Bot1 and Mediator messages  
3. **Bot3** (Mediator) observes both bots and offers guidance to improve the conversation

The key technical challenge is maintaining proper conversation context for each bot by carefully constructing their conversation histories with appropriate role assignments and message prefixes.
