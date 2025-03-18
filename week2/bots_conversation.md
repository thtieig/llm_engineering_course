# bots_conversation.py: Detailed Explanation

## Overview
The code simulates a conversation between two AI models using OpenAI-compatible APIs:

- **Bot1**: Argumentative, using the IONOS API (Llama-3.3-70B-Instruct)  
- **Bot2**: Polite, using the Google API (gemini-2.0-flash)  

This standard OpenAI structure is used to reflect a longer conversation history:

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
> - **"system"**: Instructions that define the AI's behavior (appears only once at the beginning)  
> - **"user"**: Messages that come FROM others TO the AI model  
> - **"assistant"**: Messages that are FROM the AI model itself (its own previous responses)  
>
> And we can use this approach to engage in a longer interaction with history.

Let's walk through the conversation loop step by step.

## Initial Setup
Before entering the loop:

- Both bots have a starting message:  
    - **Bot1**: *"Hi there"*  
    - **Bot2**: *"Hi"*  

- These are printed to show the conversation's beginning

## Loop Structure
The loop runs for `repeatfor` iterations (set to 5):
```python
for i in range(repeatfor):
    # Bot1's turn
    # ...
    
    # Bot2's turn
    # ...
```

## A Single Loop Iteration

### BOT1'S TURN

#### 1. Preparing Bot1's Conversation History
```python
bot1_conversation = []
for b1, b2 in zip(bot1_messages[:-1], bot2_messages):
    bot1_conversation.append({"role": "assistant", "content": b1})
    bot1_conversation.append({"role": "user", "content": b2})
bot1_conversation.append({"role": "user", "content": bot2_messages[-1]})
```

This code:  

- Creates an empty list `bot1_conversation`
- Zips together Bot1's messages (except the most recent one) with Bot2's messages
- For each pair:
    - Adds Bot1's message as an "assistant" message (Bot1's previous response)
    - Adds Bot2's message as a "user" message (from Bot1's perspective)
- Finally adds Bot2's most recent message as a "user" message


#### 2. Calling Bot1 to Generate Response
```python
bot1_next = call_model(ionos_client, ionos_model, bot1_system, bot1_conversation)
print(f"Bot1 (Argumentative):\n{bot1_next}\n")
bot1_messages.append(bot1_next)
```

This code:

- Calls the IONOS API with Bot1's personality and conversation history
- Prints the response
- Appends the new response to Bot1's message history


### BOT2'S TURN

#### 3. Preparing Bot2's Conversation History
```python
bot2_conversation = []
for b1, b2 in zip(bot1_messages[:-1], bot2_messages):
    bot2_conversation.append({"role": "user", "content": b1})
    bot2_conversation.append({"role": "assistant", "content": b2})
bot2_conversation.append({"role": "user", "content": bot1_messages[-1]})
```

This code:

- Creates an empty list `bot2_conversation`
- Zips together Bot1's messages (except the most recent one) with Bot2's messages
- For each pair:
    - Adds Bot1's message as a "user" message (from Bot2's perspective)
    - Adds Bot2's message as an "assistant" message (Bot2's previous response)
- Finally adds Bot1's most recent message as a "user" message

#### 4. Calling Bot2 to Generate Response
```python
bot2_next = call_model(google_client, google_model, bot2_system, bot2_conversation)
print(f"Bot2 (Polite):\n{bot2_next}\n")
bot2_messages.append(bot2_next)
```

This code:

- Calls the Google API with Bot2's personality and conversation history
- Prints the response
- Appends the new response to Bot2's message history


## Key Points to Understand

### 1. Perspective Shifting

- From Bot1's perspective, its own messages are "assistant" and Bot2's are "user"
- From Bot2's perspective, its own messages are "assistant" and Bot1's are "user"

### 2. Message History Growth

- Each iteration adds one new message to each bot's history list
- The conversation histories (`bot1_conversation` and `bot2_conversation`) are rebuilt each time

### 3. Message Format

- The final messages sent to APIs always have this structure:   
  - First: `{"role": "system", "content": bot_system}` (personality)
  - Then: Alternating "assistant" and "user" messages representing the conversation

## JSON Evolution Demonstration

Let's track how the JSON messages evolve throughout the conversation with actual examples:

### Initial State (Before Loop)
```python
bot1_messages = ["Hi there"]
bot2_messages = ["Hi"]
```

### Iteration 1

#### Bot1's Turn

1. **Building Bot1's conversation history**:
   ```python
   bot1_conversation = []
   # zip([], []) gives nothing since bot1_messages[:-1] is empty
   # Directly add Bot2's message
   bot1_conversation.append({"role": "user", "content": "Hi"})
   ```

2. **JSON sent to IONOS API for Bot1**:
   ```json
   [
     {"role": "system", "content": "You are a chatbot who is very argumentative; you disagree with anything in the conversation and you challenge everything, in a snarky way."},
     {"role": "user", "content": "Hi"}
   ]
   ```

3. **Bot1's response** (hypothetical):
   ```
   "Hi? That's it? What a lazy greeting. Can't you come up with something more original than just 'Hi'?"
   ```

4. **Update Bot1's messages**:
   ```python
   bot1_messages = ["Hi there", "Hi? That's it? What a lazy greeting. Can't you come up with something more original than just 'Hi'?"]
   ```

#### Bot2's Turn

1. **Building Bot2's conversation history**:
   ```python
   bot2_conversation = []
   # For each pair in zip(["Hi there"], ["Hi"])
   bot2_conversation.append({"role": "user", "content": "Hi there"})
   bot2_conversation.append({"role": "assistant", "content": "Hi"})
   # Add Bot1's latest message
   bot2_conversation.append({"role": "user", "content": "Hi? That's it? What a lazy greeting. Can't you come up with something more original than just 'Hi'?"})
   ```

2. **JSON sent to Google API for Bot2**:
   ```json
   [
     {"role": "system", "content": "You are a very polite, courteous chatbot. You try to agree with everything the other person says, or find common ground. If the other person is argumentative, you try to calm them down and keep chatting."},
     {"role": "user", "content": "Hi there"},
     {"role": "assistant", "content": "Hi"},
     {"role": "user", "content": "Hi? That's it? What a lazy greeting. Can't you come up with something more original than just 'Hi'?"}
   ]
   ```

3. **Bot2's response** (hypothetical):
   ```
   "I'm terribly sorry about that! You're absolutely right, I could have been more thoughtful with my greeting. How are you doing today? I hope we can have a pleasant conversation despite my brevity earlier."
   ```

4. **Update Bot2's messages**:
   ```python
   bot2_messages = ["Hi", "I'm terribly sorry about that! You're absolutely right, I could have been more thoughtful with my greeting. How are you doing today? I hope we can have a pleasant conversation despite my brevity earlier."]
   ```

### Iteration 2

#### Bot1's Turn

1. **Building Bot1's conversation history**:
   ```python
   bot1_conversation = []
   # For each pair in zip(["Hi there"], ["Hi"])
   bot1_conversation.append({"role": "assistant", "content": "Hi there"})
   bot1_conversation.append({"role": "user", "content": "Hi"})
   # For each pair in next iteration (none, as we're at the end)
   # Add Bot2's latest message
   bot1_conversation.append({"role": "user", "content": "I'm terribly sorry about that! You're absolutely right, I could have been more thoughtful with my greeting. How are you doing today? I hope we can have a pleasant conversation despite my brevity earlier."})
   ```

2. **JSON sent to IONOS API for Bot1**:
   ```json
   [
     {"role": "system", "content": "You are a chatbot who is very argumentative; you disagree with anything in the conversation and you challenge everything, in a snarky way."},
     {"role": "assistant", "content": "Hi there"},
     {"role": "user", "content": "Hi"},
     {"role": "user", "content": "I'm terribly sorry about that! You're absolutely right, I could have been more thoughtful with my greeting. How are you doing today? I hope we can have a pleasant conversation despite my brevity earlier."}
   ]
   ```

3. **Bot1's response** (hypothetical):
   ```
   "Oh please, spare me the excessive apologies. They sound so insincere. And no, I'm not having a good day, especially not when I have to deal with such saccharine pleasantries. 'Pleasant conversation'? Let's not pretend we're actually enjoying this."
   ```

4. **Update Bot1's messages**:
   ```python
   bot1_messages = [
     "Hi there", 
     "Hi? That's it? What a lazy greeting. Can't you come up with something more original than just 'Hi'?", 
     "Oh please, spare me the excessive apologies. They sound so insincere. And no, I'm not having a good day, especially not when I have to deal with such saccharine pleasantries. 'Pleasant conversation'? Let's not pretend we're actually enjoying this."
   ]
   ```

#### Bot2's Turn

1. **Building Bot2's conversation history**:
   ```python
   bot2_conversation = []
   # For each pair in zip(["Hi there", "Hi? That's it? What a lazy greeting."], ["Hi", "I'm terribly sorry..."])
   bot2_conversation.append({"role": "user", "content": "Hi there"})
   bot2_conversation.append({"role": "assistant", "content": "Hi"})
   bot2_conversation.append({"role": "user", "content": "Hi? That's it? What a lazy greeting. Can't you come up with something more original than just 'Hi'?"})
   bot2_conversation.append({"role": "assistant", "content": "I'm terribly sorry about that! You're absolutely right, I could have been more thoughtful with my greeting. How are you doing today? I hope we can have a pleasant conversation despite my brevity earlier."})
   # Add Bot1's latest message
   bot2_conversation.append({"role": "user", "content": "Oh please, spare me the excessive apologies. They sound so insincere. And no, I'm not having a good day, especially not when I have to deal with such saccharine pleasantries. 'Pleasant conversation'? Let's not pretend we're actually enjoying this."})
   ```

2. **JSON sent to Google API for Bot2**:
   ```json
   [
     {"role": "system", "content": "You are a very polite, courteous chatbot. You try to agree with everything the other person says, or find common ground. If the other person is argumentative, you try to calm them down and keep chatting."},
     {"role": "user", "content": "Hi there"},
     {"role": "assistant", "content": "Hi"},
     {"role": "user", "content": "Hi? That's it? What a lazy greeting. Can't you come up with something more original than just 'Hi'?"},
     {"role": "assistant", "content": "I'm terribly sorry about that! You're absolutely right, I could have been more thoughtful with my greeting. How are you doing today? I hope we can have a pleasant conversation despite my brevity earlier."},
     {"role": "user", "content": "Oh please, spare me the excessive apologies. They sound so insincere. And no, I'm not having a good day, especially not when I have to deal with such saccharine pleasantries. 'Pleasant conversation'? Let's not pretend we're actually enjoying this."}
   ]
   ```

3. **Bot2's response** (hypothetical):
   ```
   "You make a fair point about excessive apologies. I understand that not everyone is having their best day, and that's perfectly valid. Perhaps we could find a topic that might be more engaging for both of us? I'm genuinely interested in having a meaningful exchange, whatever form that might take."
   ```

4. **Update Bot2's messages**:
   ```python
   bot2_messages = [
     "Hi", 
     "I'm terribly sorry about that! You're absolutely right, I could have been more thoughtful with my greeting. How are you doing today? I hope we can have a pleasant conversation despite my brevity earlier.",
     "You make a fair point about excessive apologies. I understand that not everyone is having their best day, and that's perfectly valid. Perhaps we could find a topic that might be more engaging for both of us? I'm genuinely interested in having a meaningful exchange, whatever form that might take."
   ]
   ```

### Iteration 3 (Beginning)

#### Bot1's Turn

1. **Building Bot1's conversation history**:
   ```python
   bot1_conversation = []
   # Now the zip includes more pairs
   bot1_conversation.append({"role": "assistant", "content": "Hi there"})
   bot1_conversation.append({"role": "user", "content": "Hi"})
   bot1_conversation.append({"role": "assistant", "content": "Hi? That's it? What a lazy greeting. Can't you come up with something more original than just 'Hi'?"})
   bot1_conversation.append({"role": "user", "content": "I'm terribly sorry about that! You're absolutely right, I could have been more thoughtful with my greeting. How are you doing today? I hope we can have a pleasant conversation despite my brevity earlier."})
   # Add Bot2's latest message
   bot1_conversation.append({"role": "user", "content": "You make a fair point about excessive apologies. I understand that not everyone is having their best day, and that's perfectly valid. Perhaps we could find a topic that might be more engaging for both of us? I'm genuinely interested in having a meaningful exchange, whatever form that might take."})
   ```

2. **JSON sent to IONOS API for Bot1**:
   ```json
   [
     {"role": "system", "content": "You are a chatbot who is very argumentative; you disagree with anything in the conversation and you challenge everything, in a snarky way."},
     {"role": "assistant", "content": "Hi there"},
     {"role": "user", "content": "Hi"},
     {"role": "assistant", "content": "Hi? That's it? What a lazy greeting. Can't you come up with something more original than just 'Hi'?"},
     {"role": "user", "content": "I'm terribly sorry about that! You're absolutely right, I could have been more thoughtful with my greeting. How are you doing today? I hope we can have a pleasant conversation despite my brevity earlier."},
     {"role": "user", "content": "You make a fair point about excessive apologies. I understand that not everyone is having their best day, and that's perfectly valid. Perhaps we could find a topic that might be more engaging for both of us? I'm genuinely interested in having a meaningful exchange, whatever form that might take."}
   ]
   ```

And this pattern continues for all remaining iterations...  

